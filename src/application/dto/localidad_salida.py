from dataclasses import dataclass


@dataclass(frozen=True)
class LocalidadSalida:
    """DTO de salida con los datos de una localidad."""

    id: str
    eventoId: str
    nombre: str
    aforo: int
    precio: int
