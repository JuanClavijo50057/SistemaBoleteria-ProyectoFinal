import uuid
from collections.abc import Callable
from datetime import datetime

from src.application.dto.emision_salida import EmisionSalida
from src.application.dto.pago_entrada import PagoEntrada
from src.application.dto.pago_salida import PagoSalida
from src.application.dto.resultado_pago import ResultadoPago
from src.application.puertos.pasarela_pago import PasarelaPago
from src.application.puertos.reloj import Reloj
from src.application.puertos.repositorio_evento import RepositorioEvento
from src.application.puertos.repositorio_pago import RepositorioPago
from src.application.puertos.repositorio_reserva import RepositorioReserva
from src.application.expirar_reservas import ExpirarReservas
from src.domain.estado_pago import EstadoPago
from src.domain.estado_reserva import EstadoReserva
from src.domain.evento import Evento
from src.domain.pago import Pago
from src.domain.reserva import Reserva


class PagarReserva:
    """Caso de uso CU-10: coordina el intento de pago sin acoplarse a proveedores."""

    def __init__(
        self,
        repositorio_reserva: RepositorioReserva,
        repositorio_evento: RepositorioEvento,
        repositorio_pago: RepositorioPago,
        pasarela_pago: PasarelaPago,
        reloj: Reloj,
        expirar_reservas: ExpirarReservas,
        proveedor_pasarela: str,
        emitir_boletas: Callable[[Reserva], EmisionSalida] | None = None,
    ) -> None:
        if not isinstance(proveedor_pasarela, str) or not proveedor_pasarela.strip():
            raise ValueError("El proveedor de pasarela es obligatorio.")
        if proveedor_pasarela.strip() == Pago.PROVEEDOR_SIN_COBRO:
            raise ValueError("sin_cobro no es una pasarela seleccionable.")
        self._repositorio_reserva = repositorio_reserva
        self._repositorio_evento = repositorio_evento
        self._repositorio_pago = repositorio_pago
        self._pasarela_pago = pasarela_pago
        self._reloj = reloj
        self._expirar_reservas = expirar_reservas
        self._proveedor_pasarela = proveedor_pasarela.strip()
        self._emitir_boletas = emitir_boletas

    def ejecutar(self, entrada: PagoEntrada) -> PagoSalida:
        """Valida, persiste e intenta pagar la reserva indicada."""
        if not isinstance(entrada, PagoEntrada):
            raise ValueError("La entrada del pago no es válida.")

        self._expirar_reservas.ejecutar()
        reserva = self._obtener_reserva(entrada.reservaId)
        evento = self._repositorio_evento.buscarPorId(reserva.eventoId)
        if evento is None:
            raise LookupError("No existe el evento asociado a la reserva.")

        ahora = self._reloj.ahora()
        self._validar_reserva_y_evento(reserva, evento, ahora)
        self._exigir_sin_pago_activo(reserva)

        ahora_inicio = self._reloj.ahora()
        self._validar_reserva_y_evento(reserva, evento, ahora_inicio)
        if reserva.total is None:
            raise ValueError("La tarifa todavía no está calculada; resuélvala mediante CU-09.")

        pago_id = str(uuid.uuid4())
        if reserva.total == 0:
            pago = Pago.crearGratuito(
                id=pago_id,
                reservaId=reserva.id,
                creadoEn=ahora_inicio,
                claveIdempotencia=pago_id,
            )
        else:
            pago = Pago.crearIntento(
                id=pago_id,
                reservaId=reserva.id,
                monto=reserva.total,
                pasarela=self._proveedor_pasarela,
                creadoEn=ahora_inicio,
                claveIdempotencia=pago_id,
            )

        pago_persistido = self._repositorio_pago.iniciarIntento(pago, ahora_inicio)
        if pago_persistido.esGratuito():
            return self._emitir_si_corresponde(
                pago_persistido,
                "La operación gratuita fue confirmada; la emisión se informará si queda verificada.",
            )

        try:
            resultado = self._pasarela_pago.cobrar(
                reserva.id,
                pago.monto,
                pago.claveIdempotencia,
            )
            if not isinstance(resultado, ResultadoPago):
                raise ValueError("La pasarela devolvió un resultado inválido.")
        except (TimeoutError, ConnectionError):
            resultado = ResultadoPago(EstadoPago.PENDIENTE)

        instante_resultado = self._reloj.ahora()
        pago_actualizado, transicion = self._repositorio_pago.aplicarResultado(
            pago.id,
            resultado,
            instante_resultado,
        )
        if transicion == "confirmado":
            return self._emitir_si_corresponde(
                pago_actualizado,
                "El pago fue aprobado.",
            )
        if transicion == "rechazado":
            return self._salida(
                pago_actualizado,
                "El pago fue rechazado. La reserva conserva su plazo vigente si aún no venció.",
            )
        if transicion == "derivar_tardio":
            return self._salida(
                pago_actualizado,
                "Se recibió una aprobación que requiere resolución; el pago permanece pendiente.",
            )
        if transicion == "ya_aplicado":
            return self._salida(
                pago_actualizado,
                "El resultado de este intento ya había sido aplicado.",
            )
        return self._salida(
            pago_actualizado,
            "El pago está pendiente de verificación. No se inició otro cobro.",
        )

    def _obtener_reserva(self, reserva_id: str) -> Reserva:
        if not isinstance(reserva_id, str) or not reserva_id.strip():
            raise ValueError("El identificador de la reserva es obligatorio.")
        reserva = self._repositorio_reserva.buscarPorId(reserva_id.strip())
        if reserva is None:
            raise LookupError("No existe la reserva solicitada.")
        return reserva

    @staticmethod
    def _validar_reserva_y_evento(
        reserva: Reserva, evento: Evento, ahora: datetime
    ) -> None:
        if reserva.estado != EstadoReserva.VIGENTE or not reserva.estaVigente(ahora):
            raise ValueError("La reserva no está vigente o su plazo ya venció.")
        if reserva.total is None:
            raise ValueError("La tarifa todavía no está calculada; resuélvala mediante CU-09.")
        if not evento.estaPublicado():
            raise ValueError("El evento no está publicado y no acepta pagos.")
        if evento.ventaCerrada(ahora):
            raise ValueError("La venta del evento está cerrada.")

    def _exigir_sin_pago_activo(self, reserva: Reserva) -> None:
        for pago in self._repositorio_pago.buscarPorReservaId(reserva.id):
            if pago.estado == EstadoPago.PENDIENTE:
                raise ValueError("La reserva ya tiene un pago pendiente de respuesta.")
            if pago.estado == EstadoPago.APROBADO:
                raise ValueError("La reserva ya tiene un pago aprobado.")

    def _emitir_si_corresponde(self, pago: Pago, mensaje: str) -> PagoSalida:
        if self._emitir_boletas is None:
            return self._salida(pago, f"{mensaje} La emisión de boletas aún no está integrada.")
        try:
            reserva = self._repositorio_reserva.buscarPorId(pago.reservaId)
            if reserva is None:
                return self._salida(pago, f"{mensaje} La reserva no pudo recuperarse para verificar emisión.")
            resultado = self._emitir_boletas(reserva)
        except Exception:
            return self._salida(
                pago,
                f"{mensaje} La emisión no pudo verificarse; no se repetirá el cobro.",
            )
        if not isinstance(resultado, EmisionSalida):
            return self._salida(
                pago,
                f"{mensaje} La emisión no pudo verificarse; no se repetirá el cobro.",
            )
        return self._salida(
            pago,
            self._mensaje_emision(resultado),
            boletas_emitidas=resultado.emitidas,
            boletas_enviadas=resultado.enviadas,
        )

    @staticmethod
    def _mensaje_emision(emision: EmisionSalida) -> str:
        if not emision.emitidas:
            return (
                "Pago aprobado. Sus boletas todavía no se han emitido; "
                "el sistema lo reintentará."
            )
        if emision.enviadas is None:
            return "Pago aprobado. Sus boletas quedaron emitidas."
        if emision.enviadas:
            return "Pago aprobado. Sus boletas fueron enviadas."
        return (
            "Pago aprobado. Sus boletas quedaron emitidas, pero no se pudieron enviar. "
            "Reinténtelo en Reenviar boletas."
        )

    @staticmethod
    def _salida(
        pago: Pago,
        mensaje: str,
        *,
        boletas_emitidas: bool | None = None,
        boletas_enviadas: bool | None = None,
    ) -> PagoSalida:
        return PagoSalida(
            pagoId=pago.id,
            reservaId=pago.reservaId,
            estado=pago.estado,
            monto=pago.monto,
            mensaje=mensaje,
            boletasEmitidas=boletas_emitidas,
            boletasEnviadas=boletas_enviadas,
        )
