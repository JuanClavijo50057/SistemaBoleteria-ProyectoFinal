from typing import Self

from pydantic import BaseModel

from src.application.dto.pago_salida import PagoSalida
from src.domain.estado_pago import EstadoPago


class PagoRespuesta(BaseModel):
    """Esquema HTTP de salida para comunicar el resultado de un pago."""

    pagoId: str
    reservaId: str
    estado: EstadoPago
    monto: int
    mensaje: str
    boletasEmitidas: bool | None = None
    boletasEnviadas: bool | None = None

    @classmethod
    def desde_salida(cls, salida: PagoSalida) -> Self:
        """Traduce el DTO de aplicación al esquema de respuesta HTTP."""
        return cls(
            pagoId=salida.pagoId,
            reservaId=salida.reservaId,
            estado=salida.estado,
            monto=salida.monto,
            mensaje=salida.mensaje,
            boletasEmitidas=salida.boletasEmitidas,
            boletasEnviadas=salida.boletasEnviadas,
        )
