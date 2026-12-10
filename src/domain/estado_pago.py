from enum import Enum


class EstadoPago(str, Enum):
    """Estados canónicos del ciclo de vida de un intento de pago."""

    PENDIENTE = "PENDIENTE"
    APROBADO = "APROBADO"
    RECHAZADO = "RECHAZADO"
    REEMBOLSADO = "REEMBOLSADO"
