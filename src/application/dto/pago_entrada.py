from dataclasses import dataclass


@dataclass(frozen=True)
class PagoEntrada:
    """DTO de entrada: identifica la reserva que se solicita pagar."""

    reservaId: str
