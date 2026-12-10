from dataclasses import dataclass
from datetime import date, time
from typing import Self

from src.domain.concierto import Concierto
from src.domain.conferencia import Conferencia
from src.domain.estado_evento import EstadoEvento
from src.domain.evento import Evento
from src.domain.obra_teatro import ObraTeatro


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

    @classmethod
    def desde_evento(cls, evento: Evento) -> Self:
        """Construye el DTO a partir de la entidad, con el nombre visible de su tipo."""
        nombres_tipo: dict[type[Evento], str] = {
            Concierto: "Concierto",
            ObraTeatro: "Obra de teatro",
            Conferencia: "Conferencia",
        }
        return cls(
            id=evento.id,
            tipo=nombres_tipo[type(evento)],
            nombre=evento.nombre,
            fecha=evento.fecha,
            horaInicio=evento.horaInicio,
            lugar=evento.lugar,
            estado=evento.estado,
        )
