import uuid
from collections.abc import Callable
from typing import Any

import psycopg

from src.application.puertos.repositorio_evento import RepositorioEvento
from src.domain.concierto import Concierto
from src.domain.conferencia import Conferencia
from src.domain.estado_evento import EstadoEvento
from src.domain.evento import Evento
from src.domain.obra_teatro import ObraTeatro


class RepositorioEventoSupabase(RepositorioEvento):
    """Adaptador de RepositorioEvento sobre PostgreSQL gestionado por Supabase."""

    _CLASES_POR_TIPO: dict[str, type[Evento]] = {
        "CONCIERTO": Concierto,
        "OBRA_TEATRO": ObraTeatro,
        "CONFERENCIA": Conferencia,
    }
    _TIPOS_POR_CLASE: dict[type[Evento], str] = {
        clase: tipo for tipo, clase in _CLASES_POR_TIPO.items()
    }
    _CONSULTA = "SELECT id, nombre, tipo, fecha, hora_inicio, lugar, estado FROM eventos"
    _MENSAJE_FALLO = "No fue posible acceder al almacenamiento de eventos."

    def __init__(self, proveedor_conexion: Callable[[], psycopg.Connection]) -> None:
        self._proveedor_conexion = proveedor_conexion

    def buscarPorId(self, id: str) -> Evento | None:
        evento_id = self._a_uuid(id)
        if evento_id is None:
            return None

        try:
            with self._proveedor_conexion() as conexion:
                fila = conexion.execute(
                    f"{self._CONSULTA} WHERE id = %s",
                    (evento_id,),
                ).fetchone()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error

        return None if fila is None else self._a_evento(fila)

    def obtenerTodos(self) -> list[Evento]:
        try:
            with self._proveedor_conexion() as conexion:
                filas = conexion.execute(
                    f"{self._CONSULTA} ORDER BY fecha, hora_inicio, id"
                ).fetchall()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error

        return [self._a_evento(fila) for fila in filas]

    def guardar(
        self,
        evento: Evento,
        *,
        estado_esperado: EstadoEvento | None = None,
    ) -> None:
        if estado_esperado is not None:
            raise NotImplementedError("La actualización de eventos aún no está implementada.")
        self._insertar(evento)

    def eliminar(self, id: str) -> None:
        raise NotImplementedError("La eliminación de eventos aún no está implementada.")

    def _insertar(self, evento: Evento) -> None:
        try:
            with self._proveedor_conexion() as conexion:
                conexion.execute(
                    "INSERT INTO eventos (id, nombre, tipo, fecha, hora_inicio, lugar, estado) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (
                        uuid.UUID(evento.id),
                        evento.nombre,
                        self._TIPOS_POR_CLASE[type(evento)],
                        evento.fecha,
                        evento.horaInicio,
                        evento.lugar,
                        evento.estado.value,
                    ),
                )
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error

    @staticmethod
    def _a_uuid(id: str) -> uuid.UUID | None:
        try:
            return uuid.UUID(id)
        except ValueError:
            return None

    @classmethod
    def _a_evento(cls, fila: tuple[Any, ...]) -> Evento:
        evento_id, nombre, tipo, fecha, hora_inicio, lugar, estado = fila
        return cls._CLASES_POR_TIPO[tipo].reconstruir(
            id=str(evento_id),
            nombre=nombre,
            fecha=fecha,
            horaInicio=hora_inicio,
            lugar=lugar,
            estado=EstadoEvento(estado),
        )
