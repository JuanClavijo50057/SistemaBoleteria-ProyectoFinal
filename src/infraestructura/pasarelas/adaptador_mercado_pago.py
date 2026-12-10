"""Simulador local de Mercado Pago; no se conecta a servicios externos."""

from hashlib import sha256
from threading import RLock

from src.application.dto.resultado_pago import ResultadoPago
from src.application.puertos.pasarela_pago import PasarelaPago
from src.domain.estado_pago import EstadoPago


class AdaptadorMercadoPago(PasarelaPago):
    """Implementación simulada del puerto PasarelaPago para Mercado Pago."""

    MODO = "simulado"
    PREFIJO_REFERENCIA = "MP-SIM-"

    def __init__(
        self,
        resultado_simulado: EstadoPago = EstadoPago.APROBADO,
        respuesta_incierta: bool = False,
    ) -> None:
        if not isinstance(resultado_simulado, EstadoPago) or resultado_simulado not in (
            EstadoPago.APROBADO,
            EstadoPago.RECHAZADO,
            EstadoPago.PENDIENTE,
        ):
            raise ValueError("El resultado simulado debe ser APROBADO, RECHAZADO o PENDIENTE.")
        if not isinstance(respuesta_incierta, bool):
            raise ValueError("respuesta_incierta debe ser booleana.")
        self._resultado_simulado = resultado_simulado
        self._respuesta_incierta = respuesta_incierta
        self._intentos: dict[str, list[object]] = {}
        self._bloqueo = RLock()

    def cobrar(self, reservaId: str, monto: int, claveIdempotencia: str) -> ResultadoPago:
        self._validar_texto(reservaId, "reservaId")
        self._validar_monto(monto)
        self._validar_texto(claveIdempotencia, "claveIdempotencia")

        with self._bloqueo:
            intento = self._intentos.get(claveIdempotencia)
            if intento is not None:
                if intento[0] != reservaId or intento[1] != monto:
                    raise ValueError("La clave de idempotencia ya se usó con otros datos.")
                return intento[3]  # type: ignore[return-value]

            referencia = None if self._respuesta_incierta else self._crear_referencia(claveIdempotencia)
            resultado = (
                ResultadoPago(EstadoPago.PENDIENTE)
                if self._respuesta_incierta
                else ResultadoPago(self._resultado_simulado, referencia)
            )
            self._intentos[claveIdempotencia] = [reservaId, monto, referencia, resultado, False]
            return resultado

    def consultar(self, referenciaExterna: str) -> ResultadoPago:
        self._validar_texto(referenciaExterna, "referenciaExterna")
        with self._bloqueo:
            intento = self._buscar_por_referencia(referenciaExterna)
            return intento[3]  # type: ignore[return-value]

    def reembolsar(self, referenciaExterna: str, monto: int) -> None:
        self._validar_texto(referenciaExterna, "referenciaExterna")
        self._validar_monto(monto)
        with self._bloqueo:
            intento = self._buscar_por_referencia(referenciaExterna)
            resultado = intento[3]
            if resultado.estado != EstadoPago.APROBADO or intento[1] != monto:
                raise ValueError("Solo se reembolsan cobros simulados aprobados por el mismo monto.")
            if not intento[4]:
                intento[4] = True

    def _buscar_por_referencia(self, referencia: str) -> list[object]:
        for intento in self._intentos.values():
            if intento[2] == referencia:
                return intento
        raise ValueError("No existe un intento simulado con esa referencia externa.")

    @classmethod
    def _crear_referencia(cls, clave: str) -> str:
        return f"{cls.PREFIJO_REFERENCIA}{sha256(clave.encode('utf-8')).hexdigest()}"

    @staticmethod
    def _validar_texto(valor: str, campo: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"El campo '{campo}' es obligatorio.")

    @staticmethod
    def _validar_monto(monto: int) -> None:
        if isinstance(monto, bool) or not isinstance(monto, int) or monto <= 0:
            raise ValueError("El monto de una operación externa debe ser entero y mayor que 0 COP.")
