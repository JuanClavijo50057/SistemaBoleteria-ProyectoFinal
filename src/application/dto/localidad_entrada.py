from dataclasses import dataclass


@dataclass(frozen=True)
class LocalidadEntrada:
    """DTO de entrada para agregar o modificar una localidad."""

    eventoId: str
    nombre: str
    aforo: int
    precio: int
    id: str | None = None
