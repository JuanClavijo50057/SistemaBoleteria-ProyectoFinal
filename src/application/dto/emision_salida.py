from dataclasses import dataclass


@dataclass(frozen=True)
class EmisionSalida:
    """Resultado de CU-12: la emisión y el envío se informan por separado.

    enviadas es None cuando no se intentó enviar.
    """

    reservaId: str
    emitidas: bool
    enviadas: bool | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.reservaId, str) or not self.reservaId.strip():
            raise ValueError("El campo 'reservaId' es obligatorio.")
        if not isinstance(self.emitidas, bool):
            raise ValueError("El campo 'emitidas' debe ser True o False.")
        if self.enviadas is not None and not isinstance(self.enviadas, bool):
            raise ValueError("El campo 'enviadas' debe ser True, False o None.")
        if not self.emitidas and self.enviadas is not None:
            raise ValueError("No puede informarse un envío de boletas que no se emitieron.")
