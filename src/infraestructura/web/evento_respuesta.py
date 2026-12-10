from datetime import date, time
from typing import Self

from pydantic import BaseModel, field_serializer

from src.application.dto.evento_salida import EventoSalida
from src.domain.estado_evento import EstadoEvento


class EventoRespuesta(BaseModel):
    """Esquema HTTP de salida con los datos y estado de un evento."""

    id: str
    tipo: str
    nombre: str
    fecha: date
    horaInicio: time
    lugar: str
    estado: EstadoEvento

    @field_serializer("horaInicio")
    def _serializar_hora(self, hora: time) -> str:
        return hora.strftime("%H:%M")

    @classmethod
    def desde_salida(cls, salida: EventoSalida) -> Self:
        """Traduce el DTO de salida del caso de uso a la respuesta HTTP."""
        return cls(
            id=salida.id,
            tipo=salida.tipo,
            nombre=salida.nombre,
            fecha=salida.fecha,
            horaInicio=salida.horaInicio,
            lugar=salida.lugar,
            estado=salida.estado,
        )
