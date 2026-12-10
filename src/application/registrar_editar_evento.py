import uuid

from src.application.dto.evento_entrada import EventoEntrada
from src.application.dto.evento_salida import EventoSalida
from src.application.puertos.reloj import Reloj
from src.application.puertos.repositorio_evento import RepositorioEvento
from src.domain.concierto import Concierto
from src.domain.conferencia import Conferencia
from src.domain.estado_evento import EstadoEvento
from src.domain.evento import Evento
from src.domain.obra_teatro import ObraTeatro


class RegistrarEditarEvento:
    """Caso de uso CU-02 para registrar, consultar y editar eventos en borrador."""

    _TIPOS_EVENTO: dict[str, type[Evento]] = {
        "Concierto": Concierto,
        "Obra de teatro": ObraTeatro,
        "Conferencia": Conferencia,
    }
    _NOMBRES_TIPO: dict[type[Evento], str] = {
        clase: nombre for nombre, clase in _TIPOS_EVENTO.items()
    }

    def __init__(self, repositorio_evento: RepositorioEvento, reloj: Reloj) -> None:
        self._repositorio_evento = repositorio_evento
        self._reloj = reloj

    def registrar(self, entrada: EventoEntrada) -> EventoSalida:
        """Valida los datos y registra un nuevo evento en estado BORRADOR."""
        clase_evento = self._resolver_clase_evento(entrada.tipo)
        ahora = self._reloj.ahora()
        evento_id = str(uuid.uuid4())
        evento = clase_evento.crear(
            id=evento_id,
            nombre=entrada.nombre,
            fecha=entrada.fecha,
            horaInicio=entrada.horaInicio,
            lugar=entrada.lugar,
            ahora=ahora,
        )
        self._repositorio_evento.guardar(evento)
        return self._a_salida(evento)

    def obtenerPorId(self, id: str) -> EventoSalida:
        """Recupera un evento existente por su identificador."""
        if not isinstance(id, str) or not id.strip():
            raise ValueError("El identificador del evento es obligatorio.")

        evento_id = id.strip()
        evento = self._repositorio_evento.buscarPorId(evento_id)
        if evento is None:
            raise LookupError(f"No existe un evento con identificador '{evento_id}'.")
        return self._a_salida(evento)

    def editar(self, entrada: EventoEntrada) -> EventoSalida:
        """Valida y actualiza los datos de un evento existente en estado BORRADOR."""
        if not isinstance(entrada.id, str) or not entrada.id.strip():
            raise ValueError("El identificador del evento es obligatorio para editar.")

        evento_id = entrada.id.strip()
        evento_actual = self._repositorio_evento.buscarPorId(evento_id)
        if evento_actual is None:
            raise LookupError(f"No existe un evento con identificador '{evento_id}'.")
        if not evento_actual.estaEnBorrador():
            raise ValueError("Solo se pueden editar eventos en estado BORRADOR.")

        clase_destino = self._resolver_clase_evento(entrada.tipo)
        ahora = self._reloj.ahora()
        evento_actualizado = evento_actual.editarConTipo(
            clase_destino=clase_destino,
            nombre=entrada.nombre,
            fecha=entrada.fecha,
            horaInicio=entrada.horaInicio,
            lugar=entrada.lugar,
            ahora=ahora,
        )
        self._repositorio_evento.guardar(
            evento_actualizado,
            estado_esperado=EstadoEvento.BORRADOR,
        )
        return self._a_salida(evento_actualizado)

    @classmethod
    def _resolver_clase_evento(cls, tipo: str) -> type[Evento]:
        if not isinstance(tipo, str) or tipo.strip() not in cls._TIPOS_EVENTO:
            raise ValueError(
                "El tipo de evento debe ser 'Concierto', 'Obra de teatro' o 'Conferencia'."
            )
        return cls._TIPOS_EVENTO[tipo.strip()]

    @classmethod
    def _a_salida(cls, evento: Evento) -> EventoSalida:
        return EventoSalida(
            id=evento.id,
            tipo=cls._NOMBRES_TIPO[type(evento)],
            nombre=evento.nombre,
            fecha=evento.fecha,
            horaInicio=evento.horaInicio,
            lugar=evento.lugar,
            estado=evento.estado,
        )
