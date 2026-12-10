from dataclasses import dataclass

from src.domain.estado_pago import EstadoPago


@dataclass(frozen=True)
class ResultadoPago:
    """DTO inmutable con el estado canónico y referencia devueltos por una pasarela."""

    estado: EstadoPago
    referenciaExterna: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.estado, EstadoPago):
            raise ValueError("El estado del resultado de pago debe ser un EstadoPago válido.")
        if self.estado == EstadoPago.REEMBOLSADO:
            raise ValueError(
                "REEMBOLSADO es un estado interno y no un resultado válido de cobro o consulta."
            )
        if self.referenciaExterna is not None:
            if not isinstance(self.referenciaExterna, str) or not self.referenciaExterna.strip():
                raise ValueError("La referencia externa, si se informa, no puede estar vacía.")
