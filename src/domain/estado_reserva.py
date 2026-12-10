from enum import Enum


class EstadoReserva(str, Enum):
    """Estados del ciclo de vida de una reserva de boletas."""

    VIGENTE = "VIGENTE"
    PAGADA = "PAGADA"
    VENCIDA = "VENCIDA"
    ANULADA = "ANULADA"
    CANCELADA = "CANCELADA"
