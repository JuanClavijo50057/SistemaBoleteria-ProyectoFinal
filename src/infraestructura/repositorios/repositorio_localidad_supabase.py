import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any

import psycopg

from src.application.puertos.repositorio_localidad import RepositorioLocalidad
from src.domain.estado_evento import EstadoEvento
from src.domain.localidad import Localidad


class RepositorioLocalidadSupabase(RepositorioLocalidad):
    """Adaptador de RepositorioLocalidad sobre PostgreSQL gestionado por Supabase."""

    _CONSULTA = "SELECT id, evento_id, nombre, aforo, precio FROM localidades"
    _MENSAJE_FALLO = "No fue posible acceder al almacenamiento de localidades."

    def __init__(self, proveedor_conexion: Callable[[], psycopg.Connection]) -> None:
        self._proveedor_conexion = proveedor_conexion

    def buscarPorId(self, id: str) -> Localidad | None:
        localidad_id = self._a_uuid(id)
        if localidad_id is None:
            return None

        try:
            with self._proveedor_conexion() as conexion:
                fila = conexion.execute(
                    f"{self._CONSULTA} WHERE id = %s",
                    (localidad_id,),
                ).fetchone()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error

        return None if fila is None else self._a_localidad(fila)

    def obtenerTodos(self, *, eventoId: str | None = None) -> list[Localidad]:
        sentencia = self._CONSULTA
        parametros: tuple[Any, ...] = ()
        if eventoId is not None:
            evento_id = self._a_uuid(eventoId)
            if evento_id is None:
                return []
            sentencia += " WHERE evento_id = %s"
            parametros = (evento_id,)

        try:
            with self._proveedor_conexion() as conexion:
                filas = conexion.execute(
                    f"{sentencia} ORDER BY lower(nombre), id",
                    parametros,
                ).fetchall()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error

        return [self._a_localidad(fila) for fila in filas]

    def guardar(
        self,
        localidad: Localidad,
        *,
        estado_evento_esperado: EstadoEvento,
        es_nueva: bool,
    ) -> None:
        localidad_id = uuid.UUID(localidad.id)
        evento_id = uuid.UUID(localidad.eventoId)

        with self._transaccion() as conexion:
            fila = conexion.execute(
                "SELECT estado FROM eventos WHERE id = %s FOR SHARE",
                (evento_id,),
            ).fetchone()
            if fila is None:
                raise LookupError(f"No existe un evento con identificador '{evento_id}'.")
            self._exigir_estado(fila[0], estado_evento_esperado)

            if es_nueva:
                conexion.execute(
                    "INSERT INTO localidades (id, evento_id, nombre, aforo, precio) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (
                        localidad_id,
                        evento_id,
                        localidad.nombre,
                        localidad.aforo,
                        localidad.precioBoleta,
                    ),
                )
                return

            actualizadas = conexion.execute(
                "UPDATE localidades SET nombre = %s, aforo = %s, precio = %s "
                "WHERE id = %s AND evento_id = %s",
                (
                    localidad.nombre,
                    localidad.aforo,
                    localidad.precioBoleta,
                    localidad_id,
                    evento_id,
                ),
            ).rowcount
            if actualizadas != 1:
                raise LookupError(f"No existe una localidad con identificador '{localidad_id}'.")

    def eliminar(self, id: str, *, estado_evento_esperado: EstadoEvento) -> None:
        localidad_id = self._a_uuid(id)
        if localidad_id is None:
            raise LookupError(f"No existe una localidad con identificador '{id}'.")

        with self._transaccion() as conexion:
            fila = conexion.execute(
                "SELECT e.estado FROM localidades l JOIN eventos e ON e.id = l.evento_id "
                "WHERE l.id = %s FOR SHARE OF e",
                (localidad_id,),
            ).fetchone()
            if fila is None:
                raise LookupError(f"No existe una localidad con identificador '{localidad_id}'.")
            self._exigir_estado(fila[0], estado_evento_esperado)

            eliminadas = conexion.execute(
                "DELETE FROM localidades WHERE id = %s",
                (localidad_id,),
            ).rowcount
            if eliminadas != 1:
                raise LookupError(f"No existe una localidad con identificador '{localidad_id}'.")

    @contextmanager
    def _transaccion(self) -> Iterator[psycopg.Connection]:
        """Abre una transacción que se revierte ante cualquier error y traduce los de la base."""
        try:
            with self._proveedor_conexion() as conexion:
                yield conexion
        except psycopg.errors.UniqueViolation as error:
            raise ValueError("Ya existe una localidad con ese nombre en el evento.") from error
        except psycopg.errors.NumericValueOutOfRange as error:
            raise ValueError(
                "El aforo o el precio superan el máximo que se puede almacenar."
            ) from error
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error

    @staticmethod
    def _exigir_estado(estado_actual: str, estado_esperado: EstadoEvento) -> None:
        if estado_actual != estado_esperado.value:
            raise ValueError(f"El evento ya no está en estado {estado_esperado.value}.")

    @staticmethod
    def _a_uuid(id: str) -> uuid.UUID | None:
        try:
            return uuid.UUID(id)
        except ValueError:
            return None

    @staticmethod
    def _a_localidad(fila: tuple[Any, ...]) -> Localidad:
        localidad_id, evento_id, nombre, aforo, precio = fila
        return Localidad(
            id=str(localidad_id),
            eventoId=str(evento_id),
            nombre=nombre,
            aforo=aforo,
            precioBoleta=precio,
        )
