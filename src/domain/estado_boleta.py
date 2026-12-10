from enum import Enum


class EstadoBoleta(str, Enum):
    """Estados de una boleta emitida; ANULADA es final."""

    EMITIDA = "EMITIDA"
    ANULADA = "ANULADA"
