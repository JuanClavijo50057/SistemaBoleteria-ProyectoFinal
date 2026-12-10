from enum import Enum


class EstadoEvento(str, Enum):
    """Estados del ciclo de vida de un evento cultural."""

    BORRADOR = "BORRADOR"
    PUBLICADO = "PUBLICADO"
    CANCELADO = "CANCELADO"
    FINALIZADO = "FINALIZADO"
    ELIMINADO = "ELIMINADO"
