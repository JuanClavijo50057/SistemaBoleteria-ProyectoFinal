import uuid
from collections.abc import Callable
from datetime import datetime
from typing import Any

import psycopg

from src.application.puertos.repositorio_reserva import RepositorioReserva
from src.domain.estado_reserva import EstadoReserva
from src.domain.reserva import Reserva


class RepositorioReservaSupabase(RepositorioReserva):
    """Adaptador de RepositorioReserva sobre PostgreSQL gestionado por Supabase."""

    _CONSULTA = (
        "SELECT id, comprador_id, evento_id, localidad_id, cantidad, total, "
        "descuento_aplicado, creada_en, expira_en, estado FROM reservas"
    )
    _MENSAJE_FALLO = "No fue posible acceder al almacenamiento de reservas."

    def __init__(self, proveedor_conexion: Callable[[], psycopg.Connection]) -> None:
        self._proveedor_conexion = proveedor_conexion

    def buscarPorId(self, id: str) -> Reserva | None:
        reserva_id = self._a_uuid(id)
        if reserva_id is None:
            return None
        try:
            with self._proveedor_conexion() as conexion:
                fila = conexion.execute(
                    f"{self._CONSULTA} WHERE id = %s",
                    (reserva_id,),
                ).fetchone()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error
        return None if fila is None else self._a_reserva(fila)

    def obtenerTodos(
        self,
        *,
        estado: EstadoReserva | None = None,
        expiranHasta: datetime | None = None,
    ) -> list[Reserva]:
        condiciones: list[str] = []
        parametros: list[Any] = []
        if estado is not None:
            condiciones.append("estado = %s")
            parametros.append(estado.value)
        if expiranHasta is not None:
            condiciones.append("expira_en <= %s")
            parametros.append(expiranHasta)

        sentencia = self._CONSULTA
        if condiciones:
            sentencia += " WHERE " + " AND ".join(condiciones)

        try:
            with self._proveedor_conexion() as conexion:
                filas = conexion.execute(
                    f"{sentencia} ORDER BY expira_en, id",
                    parametros,
                ).fetchall()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error

        return [self._a_reserva(fila) for fila in filas]

    def guardar(self, reserva: Reserva, *, estado_esperado: EstadoReserva) -> bool:
        """Cambia solo el estado, en una transacción con la fila de la localidad bloqueada.

        El bloqueo de la localidad serializa el cambio con las demás operaciones que
        mueven su cupo (ADR-005). El comprador no se bloquea (ADR-011).
        """
        try:
            with self._proveedor_conexion() as conexion:
                conexion.execute(
                    "SELECT id FROM localidades WHERE id = %s FOR UPDATE",
                    (uuid.UUID(reserva.localidadId),),
                )
                actualizadas = conexion.execute(
                    "UPDATE reservas SET estado = %s WHERE id = %s AND estado = %s",
                    (reserva.estado.value, uuid.UUID(reserva.id), estado_esperado.value),
                ).rowcount
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error

        return actualizadas == 1

    @staticmethod
    def _a_uuid(id: str) -> uuid.UUID | None:
        try:
            return uuid.UUID(id)
        except (ValueError, AttributeError, TypeError):
            return None

    @staticmethod
    def _a_reserva(fila: tuple[Any, ...]) -> Reserva:
        (
            reserva_id,
            comprador_id,
            evento_id,
            localidad_id,
            cantidad,
            total,
            descuento_aplicado,
            creada_en,
            expira_en,
            estado,
        ) = fila
        return Reserva(
            id=str(reserva_id),
            compradorId=str(comprador_id),
            eventoId=str(evento_id),
            localidadId=str(localidad_id),
            cantidad=cantidad,
            total=total,
            descuentoAplicado=descuento_aplicado,
            creadaEn=creada_en,
            expiraEn=expira_en,
            estado=EstadoReserva(estado),
        )
