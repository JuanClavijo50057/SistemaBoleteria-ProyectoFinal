from dataclasses import dataclass
from datetime import date, time


@dataclass(frozen=True)
class EventoEntrada:
    """DTO de entrada para registrar o editar un evento en borrador."""

    tipo: str
    nombre: str
    fecha: date
    horaInicio: time
    lugar: str
    id: str | None = None
