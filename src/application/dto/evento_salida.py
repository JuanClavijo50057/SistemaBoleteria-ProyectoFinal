from dataclasses import dataclass
from datetime import date, time

from src.domain.estado_evento import EstadoEvento


@dataclass(frozen=True)
class EventoSalida:
    """DTO de salida con los datos y estado actual de un evento."""

    id: str
    tipo: str
    nombre: str
    fecha: date
    horaInicio: time
    lugar: str
    estado: EstadoEvento
