import uuid
from collections.abc import Callable
from typing import Any

import psycopg

from src.application.puertos.repositorio_localidad import RepositorioLocalidad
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
