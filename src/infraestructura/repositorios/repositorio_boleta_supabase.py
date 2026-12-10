import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any

import psycopg

from src.application.puertos.repositorio_boleta import RepositorioBoleta
from src.domain.boleta import Boleta
from src.domain.estado_boleta import EstadoBoleta
from src.domain.estado_reserva import EstadoReserva


class RepositorioBoletaSupabase(RepositorioBoleta):
    """Adaptador PostgreSQL de las boletas emitidas."""

    _CONSULTA_BOLETAS = (
        "SELECT id, reserva_id, codigo, imagen_qr, valor, con_descuento, estado "
        "FROM public.boletas"
    )
    _MENSAJE_FALLO = "No fue posible acceder al almacenamiento de boletas."

    def __init__(self, proveedor_conexion: Callable[[], psycopg.Connection]) -> None:
        self._proveedor_conexion = proveedor_conexion

    def buscarPorId(self, id: str) -> Boleta | None:
        boleta_id = self._a_uuid(id)
        if boleta_id is None:
            return None
        with self._transaccion() as conexion:
            fila = conexion.execute(
                f"{self._CONSULTA_BOLETAS} WHERE id = %s", (boleta_id,)
            ).fetchone()
        return None if fila is None else self._a_boleta(fila)

    def obtenerTodos(
        self,
        *,
        reservaId: str | None = None,
        codigo: str | None = None,
    ) -> list[Boleta]:
        condiciones: list[str] = []
        parametros: list[Any] = []
        if reservaId is not None:
            reserva_id = self._a_uuid(reservaId)
            if reserva_id is None:
                return []
            condiciones.append("reserva_id = %s")
            parametros.append(reserva_id)
        if codigo is not None:
            condiciones.append("codigo = %s")
            parametros.append(codigo)
        sentencia = self._CONSULTA_BOLETAS
        if condiciones:
            sentencia += " WHERE " + " AND ".join(condiciones)
        with self._transaccion() as conexion:
            filas = conexion.execute(f"{sentencia} ORDER BY reserva_id, id", parametros).fetchall()
        return [self._a_boleta(fila) for fila in filas]

    def guardar(self, boletas: list[Boleta]) -> bool:
        reservas = {boleta.reservaId for boleta in boletas}
        if len(reservas) != 1:
            raise ValueError("El lote debe contener boletas de una sola reserva.")
        reserva_id = uuid.UUID(reservas.pop())

        with self._transaccion() as conexion:
            # El bloqueo de la reserva serializa dos emisiones simultáneas. No se piden
            # otros bloqueos para no invertir el orden localidad → reserva.
            fila = conexion.execute(
                "SELECT estado FROM public.reservas WHERE id = %s FOR UPDATE", (reserva_id,)
            ).fetchone()
            if fila is None:
                raise LookupError("No existe la reserva de las boletas.")
            if fila[0] != EstadoReserva.PAGADA.value:
                raise ValueError("Solo se emiten boletas de una reserva PAGADA.")
            if conexion.execute(
                "SELECT 1 FROM public.boletas WHERE reserva_id = %s LIMIT 1", (reserva_id,)
            ).fetchone():
                return False
            for boleta in boletas:
                conexion.execute(
                    "INSERT INTO public.boletas "
                    "(id, reserva_id, codigo, imagen_qr, valor, con_descuento, estado) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (
                        uuid.UUID(boleta.id),
                        reserva_id,
                        boleta.codigo,
                        boleta.imagenQR,
                        boleta.valor,
                        boleta.conDescuento,
                        boleta.estado.value,
                    ),
                )
        return True

    def eliminar(self, id: str) -> bool:
        boleta_id = self._a_uuid(id)
        if boleta_id is None:
            return False
        with self._transaccion() as conexion:
            borradas = conexion.execute(
                "DELETE FROM public.boletas WHERE id = %s AND estado = %s",
                (boleta_id, EstadoBoleta.ANULADA.value),
            ).rowcount
        return borradas == 1

    @staticmethod
    def _a_boleta(fila: tuple[Any, ...]) -> Boleta:
        boleta_id, reserva_id, codigo, imagen_qr, valor, con_descuento, estado = fila
        return Boleta(
            id=str(boleta_id),
            reservaId=str(reserva_id),
            codigo=codigo,
            imagenQR=bytes(imagen_qr),
            valor=valor,
            conDescuento=con_descuento,
            estado=EstadoBoleta(estado),
        )

    @contextmanager
    def _transaccion(self) -> Iterator[psycopg.Connection]:
        try:
            with self._proveedor_conexion() as conexion:
                yield conexion
        except psycopg.errors.UniqueViolation as error:
            raise ValueError("Ya existe una boleta con ese identificador o código.") from error
        except psycopg.errors.NumericValueOutOfRange as error:
            raise ValueError("El valor supera el máximo que se puede almacenar.") from error
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error

    @staticmethod
    def _a_uuid(valor: str) -> uuid.UUID | None:
        try:
            return uuid.UUID(valor)
        except (ValueError, AttributeError, TypeError):
            return None
