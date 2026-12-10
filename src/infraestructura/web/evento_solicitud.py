import re
from datetime import date, time

from pydantic import BaseModel, ConfigDict, field_validator

from src.application.dto.evento_entrada import EventoEntrada


class EventoSolicitud(BaseModel):
    """Esquema HTTP de entrada para registrar o editar un evento."""

    model_config = ConfigDict(extra="forbid")

    tipo: str
    nombre: str
    fecha: date
    horaInicio: time
    lugar: str

    @field_validator("fecha", mode="before")
    @classmethod
    def _validar_formato_fecha(cls, valor: object) -> object:
        if not isinstance(valor, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", valor):
            raise ValueError("La fecha es obligatoria y debe tener el formato AAAA-MM-DD.")
        return valor

    @field_validator("horaInicio", mode="before")
    @classmethod
    def _validar_formato_hora(cls, valor: object) -> object:
        if not isinstance(valor, str) or not re.fullmatch(r"\d{2}:\d{2}", valor):
            raise ValueError("La hora de inicio es obligatoria y debe tener el formato HH:MM.")
        return valor

    def a_entrada(self, id: str | None = None) -> EventoEntrada:
        """Traduce la solicitud HTTP al DTO de entrada del caso de uso."""
        return EventoEntrada(
            tipo=self.tipo,
            nombre=self.nombre,
            fecha=self.fecha,
            horaInicio=self.horaInicio,
            lugar=self.lugar,
            id=id,
        )
