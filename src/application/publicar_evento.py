from src.application.dto.evento_salida import EventoSalida
from src.application.puertos.reloj import Reloj
from src.application.puertos.repositorio_evento import RepositorioEvento
from src.application.puertos.repositorio_localidad import RepositorioLocalidad
from src.domain.estado_evento import EstadoEvento


class PublicarEvento:
    """Caso de uso CU-04 para publicar un evento que está en borrador."""

    def __init__(
        self,
        repositorio_evento: RepositorioEvento,
        repositorio_localidad: RepositorioLocalidad,
        reloj: Reloj,
    ) -> None:
        self._repositorio_evento = repositorio_evento
        self._repositorio_localidad = repositorio_localidad
        self._reloj = reloj

    def publicar(self, id: str) -> EventoSalida:
        """Publica el evento si está en borrador, aún no inicia y tiene localidades."""
        if not isinstance(id, str) or not id.strip():
            raise ValueError("El identificador del evento es obligatorio.")

        evento_id = id.strip()
        evento = self._repositorio_evento.buscarPorId(evento_id)
        if evento is None:
            raise LookupError(f"No existe un evento con identificador '{evento_id}'.")

        localidades = self._repositorio_localidad.obtenerTodos(eventoId=evento.id)
        evento.publicar(len(localidades), self._reloj.ahora())
        self._repositorio_evento.guardar(evento, estado_esperado=EstadoEvento.BORRADOR)
        return EventoSalida.desde_evento(evento)
