from dataclasses import dataclass

from src.domain.estado_pago import EstadoPago


@dataclass(frozen=True)
class PagoSalida:
    """Resultado del pago.

    boletasEmitidas es None si la emisión no se verificó; boletasEnviadas es None
    si no se intentó el envío.
    """

    pagoId: str
    reservaId: str
    estado: EstadoPago
    monto: int
    mensaje: str
    boletasEmitidas: bool | None = None
    boletasEnviadas: bool | None = None

    def __post_init__(self) -> None:
        for nombre, valor in (("pagoId", self.pagoId), ("reservaId", self.reservaId)):
            if not isinstance(valor, str) or not valor.strip():
                raise ValueError(f"El campo '{nombre}' es obligatorio.")
        if not isinstance(self.estado, EstadoPago):
            raise ValueError("El estado del pago no es válido.")
        if isinstance(self.monto, bool) or not isinstance(self.monto, int) or self.monto < 0:
            raise ValueError("El monto debe ser un entero en COP mayor o igual a 0.")
        if not isinstance(self.mensaje, str) or not self.mensaje.strip():
            raise ValueError("El mensaje del resultado es obligatorio.")
        if self.boletasEmitidas is not None and not isinstance(self.boletasEmitidas, bool):
            raise ValueError("boletasEmitidas debe ser True, False o None si no se verificó.")
        if self.boletasEnviadas is not None and not isinstance(self.boletasEnviadas, bool):
            raise ValueError("boletasEnviadas debe ser True, False o None si no se intentó.")
