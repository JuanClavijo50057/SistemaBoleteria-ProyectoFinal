import logging
import uuid
from collections.abc import Callable

from src.application.dto.emision_salida import EmisionSalida
from src.application.puertos.generador_boleta import GeneradorBoleta
from src.application.puertos.repositorio_boleta import RepositorioBoleta
from src.application.puertos.repositorio_localidad import RepositorioLocalidad
from src.application.puertos.repositorio_pago import RepositorioPago
from src.application.puertos.repositorio_reserva import RepositorioReserva
from src.domain.boleta import Boleta
from src.domain.estado_reserva import EstadoReserva
from src.domain.reserva import Reserva

_REGISTRO = logging.getLogger(__name__)


class EmitirBoletas:
    """Caso de uso CU-12: emite una boleta por cada cupo de una reserva pagada.

    enviar_boletas es el contrato que debe cumplir CU-13: recibe el comprador y las
    boletas y retorna True si se enviaron. Sin él, se informan como no enviadas.
    """

    _INTENTOS_CODIGO = 3

    def __init__(
        self,
        repositorio_boleta: RepositorioBoleta,
        repositorio_localidad: RepositorioLocalidad,
        repositorio_pago: RepositorioPago,
        repositorio_reserva: RepositorioReserva,
        generador_boleta: GeneradorBoleta,
        enviar_boletas: Callable[[str, list[Boleta]], bool] | None = None,
    ) -> None:
        self._repositorio_boleta = repositorio_boleta
        self._repositorio_localidad = repositorio_localidad
        self._repositorio_pago = repositorio_pago
        self._repositorio_reserva = repositorio_reserva
        self._generador_boleta = generador_boleta
        self._enviar_boletas = enviar_boletas

    def ejecutar(self, reserva: Reserva) -> EmisionSalida:
        """Emite todas las boletas de la reserva o ninguna; repetirlo no las duplica."""
        if not isinstance(reserva, Reserva):
            raise ValueError("La reserva a emitir no es válida.")
        if reserva.estado != EstadoReserva.PAGADA:
            return EmisionSalida(reservaId=reserva.id, emitidas=False)
        if self._repositorio_boleta.obtenerTodos(reservaId=reserva.id):
            self._marcar_emision_verificada(reserva)
            return EmisionSalida(reservaId=reserva.id, emitidas=True)

        try:
            boletas = self._crear_boletas(reserva)
            guardadas = self._repositorio_boleta.guardar(boletas)
        except Exception:
            _REGISTRO.exception("No se pudieron emitir las boletas de la reserva %s.", reserva.id)
            return EmisionSalida(reservaId=reserva.id, emitidas=False)

        self._marcar_emision_verificada(reserva)
        if not guardadas:
            # Otra emisión de la misma reserva ganó y es la que envía.
            return EmisionSalida(reservaId=reserva.id, emitidas=True)
        return EmisionSalida(
            reservaId=reserva.id,
            emitidas=True,
            enviadas=self._enviar(reserva, boletas),
        )

    def reintentarPendientes(self) -> list[EmisionSalida]:
        """Emite las boletas de los pagos aprobados sin emisión verificada; no cobra."""
        salidas: list[EmisionSalida] = []
        for pago in self._repositorio_pago.recuperarAprobacionesPendientesDeEmision():
            try:
                reserva = self._repositorio_reserva.buscarPorId(pago.reservaId)
                if reserva is None:
                    raise LookupError("No existe la reserva del pago aprobado.")
                salidas.append(self.ejecutar(reserva))
            except Exception:
                # La falla de una emisión no detiene las demás.
                _REGISTRO.exception(
                    "No se pudo reintentar la emisión de la reserva %s.", pago.reservaId
                )
        return salidas

    def _marcar_emision_verificada(self, reserva: Reserva) -> None:
        try:
            for pago in self._repositorio_pago.buscarPorReservaId(reserva.id):
                if pago.estaAprobado():
                    self._repositorio_pago.marcarEmisionVerificada(pago.id)
        except Exception:
            # El marcador sigue pendiente y el reintento lo corrige.
            _REGISTRO.exception(
                "No se pudo marcar la emisión verificada de la reserva %s.", reserva.id
            )

    def _enviar(self, reserva: Reserva, boletas: list[Boleta]) -> bool:
        if self._enviar_boletas is None:
            return False
        try:
            return self._enviar_boletas(reserva.compradorId, boletas) is True
        except Exception:
            _REGISTRO.exception("No se pudieron enviar las boletas de la reserva %s.", reserva.id)
            return False

    def _crear_boletas(self, reserva: Reserva) -> list[Boleta]:
        """Arma en memoria el lote completo, sin guardar nada."""
        localidad = self._repositorio_localidad.buscarPorId(reserva.localidadId)
        if localidad is None:
            raise LookupError("No existe la localidad de la reserva.")
        if reserva.total is None:
            raise ValueError("La reserva no tiene un total calculado.")

        boletas: list[Boleta] = []
        codigos: set[str] = set()
        for valor, con_descuento in Boleta.repartirValores(
            localidad.precioBoleta,
            reserva.cantidad,
            reserva.descuentoAplicado,
            reserva.total,
        ):
            codigo = self._generar_codigo_libre(codigos)
            codigos.add(codigo)
            boletas.append(
                Boleta(
                    id=str(uuid.uuid4()),
                    reservaId=reserva.id,
                    codigo=codigo,
                    imagenQR=self._generador_boleta.generarImagenQR(codigo),
                    valor=valor,
                    conDescuento=con_descuento,
                )
            )
        return boletas

    def _generar_codigo_libre(self, codigos_del_lote: set[str]) -> str:
        for _ in range(self._INTENTOS_CODIGO):
            codigo = self._generador_boleta.generarCodigo()
            if codigo not in codigos_del_lote and not self._repositorio_boleta.obtenerTodos(
                codigo=codigo
            ):
                return codigo
        raise RuntimeError(
            f"No se obtuvo un código libre en {self._INTENTOS_CODIGO} intentos."
        )
