import uuid

from src.application.dto.localidad_entrada import LocalidadEntrada
from src.application.dto.localidad_salida import LocalidadSalida
from src.application.puertos.reloj import Reloj
from src.application.puertos.repositorio_evento import RepositorioEvento
from src.application.puertos.repositorio_localidad import RepositorioLocalidad
from src.domain.estado_evento import EstadoEvento
from src.domain.evento import Evento
from src.domain.localidad import Localidad


class GestionarLocalidades:
    """Caso de uso CU-03 para gestionar las localidades de un evento en borrador."""

    def __init__(
        self,
        repositorio_evento: RepositorioEvento,
        repositorio_localidad: RepositorioLocalidad,
        reloj: Reloj,
    ) -> None:
        self._repositorio_evento = repositorio_evento
        self._repositorio_localidad = repositorio_localidad
        self._reloj = reloj

    def consultar(self, eventoId: str) -> list[LocalidadSalida]:
        """Retorna las localidades de un evento existente, en cualquier estado."""
        evento = self._obtener_evento(eventoId)
        localidades = self._repositorio_localidad.obtenerTodos(eventoId=evento.id)
        return [self._a_salida(localidad) for localidad in localidades]

    def agregar(self, entrada: LocalidadEntrada) -> LocalidadSalida:
        """Valida los datos y agrega una localidad a un evento en borrador."""
        evento = self._obtener_evento_modificable(entrada.eventoId)
        localidad = Localidad(
            id=str(uuid.uuid4()),
            eventoId=evento.id,
            nombre=entrada.nombre,
            aforo=entrada.aforo,
            precioBoleta=entrada.precio,
        )
        self._exigir_nombre_disponible(evento.id, localidad.nombre)
        self._repositorio_localidad.guardar(
            localidad,
            estado_evento_esperado=EstadoEvento.BORRADOR,
            es_nueva=True,
        )
        return self._a_salida(localidad)

    def modificar(self, entrada: LocalidadEntrada) -> LocalidadSalida:
        """Actualiza una localidad de un evento en borrador conservando su identidad."""
        evento = self._obtener_evento_modificable(entrada.eventoId)
        localidad = self._obtener_localidad(evento.id, entrada.id)
        self._exigir_nombre_disponible(evento.id, entrada.nombre, excepto_id=localidad.id)
        localidad.editar(
            nombre=entrada.nombre,
            aforo=entrada.aforo,
            precioBoleta=entrada.precio,
        )
        self._repositorio_localidad.guardar(
            localidad,
            estado_evento_esperado=EstadoEvento.BORRADOR,
            es_nueva=False,
        )
        return self._a_salida(localidad)

    def eliminar(self, eventoId: str, id: str) -> None:
        """Elimina una localidad de un evento en borrador."""
        evento = self._obtener_evento_modificable(eventoId)
        localidad = self._obtener_localidad(evento.id, id)
        self._repositorio_localidad.eliminar(
            localidad.id,
            estado_evento_esperado=EstadoEvento.BORRADOR,
        )

    def _obtener_evento(self, evento_id: str) -> Evento:
        if not isinstance(evento_id, str) or not evento_id.strip():
            raise ValueError("El identificador del evento es obligatorio.")

        evento = self._repositorio_evento.buscarPorId(evento_id.strip())
        if evento is None:
            raise LookupError(f"No existe un evento con identificador '{evento_id.strip()}'.")
        return evento

    def _obtener_evento_modificable(self, evento_id: str) -> Evento:
        """Guarda común: evento existente, en BORRADOR y anterior a su hora de inicio."""
        evento = self._obtener_evento(evento_id)
        if not evento.estaEnBorrador():
            raise ValueError("Solo se pueden gestionar localidades de eventos en estado BORRADOR.")
        if evento.ventaCerrada(self._reloj.ahora()):
            raise ValueError("No se pueden gestionar localidades desde la hora de inicio del evento.")
        return evento

    def _obtener_localidad(self, evento_id: str, localidad_id: str | None) -> Localidad:
        """Recupera una localidad exigiendo que pertenezca al evento indicado."""
        if not isinstance(localidad_id, str) or not localidad_id.strip():
            raise ValueError("El identificador de la localidad es obligatorio.")

        localidad = self._repositorio_localidad.buscarPorId(localidad_id.strip())
        if localidad is None or localidad.eventoId != evento_id:
            raise LookupError(
                f"El evento no tiene una localidad con identificador '{localidad_id.strip()}'."
            )
        return localidad

    def _exigir_nombre_disponible(
        self,
        evento_id: str,
        nombre: str,
        *,
        excepto_id: str | None = None,
    ) -> None:
        for localidad in self._repositorio_localidad.obtenerTodos(eventoId=evento_id):
            if localidad.id != excepto_id and localidad.tieneNombreEquivalenteA(nombre):
                raise ValueError("Ya existe una localidad con ese nombre en el evento.")

    @staticmethod
    def _a_salida(localidad: Localidad) -> LocalidadSalida:
        return LocalidadSalida(
            id=localidad.id,
            eventoId=localidad.eventoId,
            nombre=localidad.nombre,
            aforo=localidad.aforo,
            precio=localidad.precioBoleta,
        )
