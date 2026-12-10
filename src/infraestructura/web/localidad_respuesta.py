from typing import Self

from pydantic import BaseModel

from src.application.dto.localidad_salida import LocalidadSalida


class LocalidadRespuesta(BaseModel):
    """Esquema HTTP de salida con los datos de una localidad."""

    id: str
    eventoId: str
    nombre: str
    aforo: int
    precio: int

    @classmethod
    def desde_salida(cls, salida: LocalidadSalida) -> Self:
        """Traduce el DTO de salida del caso de uso a la respuesta HTTP."""
        return cls(
            id=salida.id,
            eventoId=salida.eventoId,
            nombre=salida.nombre,
            aforo=salida.aforo,
            precio=salida.precio,
        )
