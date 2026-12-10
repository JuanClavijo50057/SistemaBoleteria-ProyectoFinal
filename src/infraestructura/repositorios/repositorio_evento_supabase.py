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
        if estado_esperado is None:
            self._insertar(evento)
        elif estado_esperado == EstadoEvento.BORRADOR and evento.estaPublicado():
            self._publicar(evento)
        else:
            self._actualizar(evento, estado_esperado)

    def eliminar(self, id: str) -> None:
        """Descarta lógicamente un evento en BORRADOR dejándolo en estado ELIMINADO."""
        evento_id = self._a_uuid(id)
        if evento_id is None:
            raise LookupError(f"No existe un evento con identificador '{id}'.")

        self._modificar_una_fila(
            "UPDATE eventos SET estado = %s WHERE id = %s AND estado = %s",
            (EstadoEvento.ELIMINADO.value, evento_id, EstadoEvento.BORRADOR.value),
            evento_id,
            EstadoEvento.BORRADOR,
        )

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

    def _actualizar(self, evento: Evento, estado_esperado: EstadoEvento) -> None:
        evento_id = uuid.UUID(evento.id)
        self._modificar_una_fila(
            "UPDATE eventos SET nombre = %s, tipo = %s, fecha = %s, hora_inicio = %s, lugar = %s "
            "WHERE id = %s AND estado = %s",
            (
                evento.nombre,
                self._TIPOS_POR_CLASE[type(evento)],
                evento.fecha,
                evento.horaInicio,
                evento.lugar,
                evento_id,
                estado_esperado.value,
            ),
            evento_id,
            estado_esperado,
        )

    def _publicar(self, evento: Evento) -> None:
        """Cambia solo el estado, con la fila del evento bloqueada mientras se comprueba.

        El bloqueo FOR UPDATE se serializa con el FOR SHARE de las escrituras de
        localidades: no puede quedar publicado un evento sin ninguna.
        """
        evento_id = uuid.UUID(evento.id)
        try:
            with self._proveedor_conexion() as conexion:
                fila = conexion.execute(
                    "SELECT estado FROM eventos WHERE id = %s FOR UPDATE",
                    (evento_id,),
                ).fetchone()
                if fila is None:
                    raise LookupError(f"No existe un evento con identificador '{evento_id}'.")
                if fila[0] != EstadoEvento.BORRADOR.value:
                    raise ValueError(
                        f"El evento ya no está en estado {EstadoEvento.BORRADOR.value}."
                    )

                localidad = conexion.execute(
                    "SELECT 1 FROM localidades WHERE evento_id = %s LIMIT 1",
                    (evento_id,),
                ).fetchone()
                if localidad is None:
                    raise ValueError(
                        "El evento debe tener al menos una localidad para publicarse."
                    )

                conexion.execute(
                    "UPDATE eventos SET estado = %s WHERE id = %s",
                    (evento.estado.value, evento_id),
                )
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error

    def _modificar_una_fila(
        self,
        sentencia: str,
        parametros: tuple[Any, ...],
        evento_id: uuid.UUID,
        estado_esperado: EstadoEvento,
    ) -> None:
        """Ejecuta la sentencia en una transacción que se revierte si no modifica una sola fila."""
        try:
            with self._proveedor_conexion() as conexion:
                if conexion.execute(sentencia, parametros).rowcount == 1:
                    return
                existe = conexion.execute(
                    "SELECT 1 FROM eventos WHERE id = %s",
                    (evento_id,),
                ).fetchone()
                if existe is None:
                    raise LookupError(f"No existe un evento con identificador '{evento_id}'.")
                raise ValueError(f"El evento ya no está en estado {estado_esperado.value}.")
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
