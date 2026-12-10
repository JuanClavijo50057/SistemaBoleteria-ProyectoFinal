import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any

import psycopg

from src.application.dto.resultado_pago import ResultadoPago
from src.application.puertos.repositorio_pago import (
    RepositorioPago,
    ResultadoAplicacionPago,
)
from src.domain.estado_pago import EstadoPago
from src.domain.estado_reserva import EstadoReserva
from src.domain.pago import Pago
from src.domain.reserva import Reserva


class RepositorioPagoSupabase(RepositorioPago):
    """Adaptador PostgreSQL con cambios atómicos de Pago y Reserva."""

    _CONSULTA_PAGOS = (
        "SELECT id, reserva_id, monto, pasarela, referencia_externa, estado, "
        "creado_en, clave_idempotencia FROM public.pagos"
    )
    _CONSULTA_RESERVA = (
        "SELECT id, comprador_id, evento_id, localidad_id, cantidad, total, "
        "descuento_aplicado, creada_en, expira_en, estado FROM public.reservas"
    )
    _MENSAJE_FALLO = "No fue posible acceder al almacenamiento de pagos."

    def __init__(self, proveedor_conexion: Callable[[], psycopg.Connection]) -> None:
        self._proveedor_conexion = proveedor_conexion

    def buscarPorId(self, id: str) -> Pago | None:
        pago_id = self._a_uuid(id)
        if pago_id is None:
            return None
        try:
            with self._proveedor_conexion() as conexion:
                fila = conexion.execute(
                    f"{self._CONSULTA_PAGOS} WHERE id = %s", (pago_id,)
                ).fetchone()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error
        return None if fila is None else self._a_pago(fila)

    def buscarPorReservaId(self, reservaId: str) -> list[Pago]:
        reserva_id = self._a_uuid(reservaId)
        if reserva_id is None:
            return []
        try:
            with self._proveedor_conexion() as conexion:
                filas = conexion.execute(
                    f"{self._CONSULTA_PAGOS} WHERE reserva_id = %s ORDER BY creado_en, id",
                    (reserva_id,),
                ).fetchall()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error
        return [self._a_pago(fila) for fila in filas]

    def buscarPorReferenciaExterna(self, referenciaExterna: str) -> Pago | None:
        if not isinstance(referenciaExterna, str) or not referenciaExterna.strip():
            return None
        try:
            with self._proveedor_conexion() as conexion:
                fila = conexion.execute(
                    f"{self._CONSULTA_PAGOS} WHERE referencia_externa = %s",
                    (referenciaExterna.strip(),),
                ).fetchone()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error
        return None if fila is None else self._a_pago(fila)

    def obtenerTodos(
        self,
        *,
        estado: EstadoPago | None = None,
        reservaId: str | None = None,
    ) -> list[Pago]:
        condiciones: list[str] = []
        parametros: list[Any] = []
        if estado is not None:
            condiciones.append("estado = %s")
            parametros.append(estado.value)
        if reservaId is not None:
            reserva_id = self._a_uuid(reservaId)
            if reserva_id is None:
                return []
            condiciones.append("reserva_id = %s")
            parametros.append(reserva_id)
        sentencia = self._CONSULTA_PAGOS
        if condiciones:
            sentencia += " WHERE " + " AND ".join(condiciones)
        try:
            with self._proveedor_conexion() as conexion:
                filas = conexion.execute(
                    f"{sentencia} ORDER BY creado_en, id", parametros
                ).fetchall()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error
        return [self._a_pago(fila) for fila in filas]

    def guardar(self, pago: Pago) -> None:
        """Inserta un pago nuevo; las transiciones pasan por métodos atómicos."""
        if pago.estado != EstadoPago.PENDIENTE:
            raise ValueError("Los pagos aprobados o gratuitos deben iniciarse transaccionalmente.")
        with self._transaccion() as conexion:
            existente = conexion.execute(
                f"{self._CONSULTA_PAGOS} WHERE id = %s FOR UPDATE",
                (uuid.UUID(pago.id),),
            ).fetchone()
            if existente is not None:
                pago_existente = self._a_pago(existente)
                if all(
                    getattr(pago_existente, atributo) == getattr(pago, atributo)
                    for atributo in (
                        "id",
                        "reservaId",
                        "monto",
                        "pasarela",
                        "referenciaExterna",
                        "estado",
                        "creadoEn",
                        "claveIdempotencia",
                    )
                ):
                    return
                raise ValueError(
                    "Un pago existente solo puede cambiar mediante aplicarResultado()."
                )
            self._insertar(conexion, pago)

    def eliminar(self, id: str) -> bool:
        pago_id = self._a_uuid(id)
        if pago_id is None:
            return False
        with self._transaccion() as conexion:
            borradas = conexion.execute(
                "DELETE FROM public.pagos WHERE id = %s "
                "AND estado IN ('RECHAZADO', 'REEMBOLSADO')",
                (pago_id,),
            ).rowcount
        return borradas == 1

    def iniciarIntento(self, pago: Pago, ahora: datetime) -> Pago:
        instante = self._normalizar_instante(ahora)
        if pago.esGratuito():
            if pago.monto != 0 or pago.estado != EstadoPago.APROBADO:
                raise ValueError("La operación gratuita debe estar aprobada por 0 COP.")
        elif pago.monto <= 0 or pago.estado != EstadoPago.PENDIENTE:
            raise ValueError("Un intento externo debe iniciar PENDIENTE y con monto positivo.")

        with self._transaccion() as conexion:
            evento, reserva = self._bloquear_evento_localidad_reserva(
                conexion, pago.reservaId
            )
            self._exigir_pago_posible(evento, reserva, pago, instante)
            activo = conexion.execute(
                "SELECT 1 FROM public.pagos WHERE reserva_id = %s "
                "AND estado IN ('PENDIENTE', 'APROBADO') LIMIT 1",
                (uuid.UUID(pago.reservaId),),
            ).fetchone()
            if activo is not None:
                raise ValueError(
                    "La reserva ya tiene un pago pendiente o aprobado; no se inicia otro intento."
                )

            if pago.esGratuito():
                reserva.marcarPagada(instante)
                actualizadas = conexion.execute(
                    "UPDATE public.reservas SET estado = %s WHERE id = %s AND estado = %s",
                    (
                        EstadoReserva.PAGADA.value,
                        uuid.UUID(reserva.id),
                        EstadoReserva.VIGENTE.value,
                    ),
                ).rowcount
                if actualizadas != 1:
                    raise ValueError("La reserva cambió mientras se confirmaba la operación gratuita.")

            self._insertar(conexion, pago, emision_pendiente=pago.esGratuito())
        return pago

    def aplicarResultado(
        self,
        pagoId: str,
        resultado: ResultadoPago,
        ahora: datetime,
    ) -> tuple[Pago, ResultadoAplicacionPago]:
        pago_id = self._a_uuid(pagoId)
        if pago_id is None:
            raise LookupError("No existe un pago con ese identificador.")
        if not isinstance(resultado, ResultadoPago):
            raise ValueError("El resultado de pago no es válido.")
        instante = self._normalizar_instante(ahora)

        with self._transaccion() as conexion:
            referencia = conexion.execute(
                "SELECT reserva_id FROM public.pagos WHERE id = %s", (pago_id,)
            ).fetchone()
            if referencia is None:
                raise LookupError("No existe el pago solicitado.")
            evento, reserva = self._bloquear_evento_localidad_reserva(
                conexion, str(referencia[0])
            )
            fila = conexion.execute(
                f"{self._CONSULTA_PAGOS} WHERE id = %s FOR UPDATE", (pago_id,)
            ).fetchone()
            if fila is None:
                raise LookupError("No existe el pago solicitado.")
            pago = self._a_pago(fila)
            marca_pendiente = conexion.execute(
                "SELECT resultado_pendiente FROM public.pagos WHERE id = %s", (pago_id,)
            ).fetchone()[0]

            if pago.estado != EstadoPago.PENDIENTE:
                return pago, "ya_aplicado"
            if marca_pendiente == EstadoPago.APROBADO.value:
                return pago, "derivar_tardio"

            if resultado.estado == EstadoPago.PENDIENTE:
                pago.mantenerPendiente(resultado.referenciaExterna)
                self._actualizar_resultado(conexion, pago, None)
                return pago, "pendiente"

            if resultado.estado == EstadoPago.RECHAZADO:
                pago.rechazar(resultado.referenciaExterna)
                self._actualizar_resultado(conexion, pago, None)
                return pago, "rechazado"

            if resultado.estado == EstadoPago.APROBADO:
                if resultado.referenciaExterna is None:
                    pago.mantenerPendiente()
                    self._actualizar_resultado(
                        conexion, pago, EstadoPago.APROBADO.value
                    )
                    return pago, "derivar_tardio"

                if self._puede_confirmarse(evento, reserva, pago, instante):
                    pago.aprobar(resultado.referenciaExterna)
                    self._actualizar_resultado(conexion, pago, None, emision_pendiente=True)
                    reserva.marcarPagada(instante)
                    actualizadas = conexion.execute(
                        "UPDATE public.reservas SET estado = %s "
                        "WHERE id = %s AND estado = %s AND expira_en > %s",
                        (
                            EstadoReserva.PAGADA.value,
                            uuid.UUID(reserva.id),
                            EstadoReserva.VIGENTE.value,
                            instante,
                        ),
                    ).rowcount
                    if actualizadas != 1:
                        raise ValueError(
                            "La reserva cambió mientras se confirmaba el pago; la transacción se revirtió."
                        )
                    return pago, "confirmado"

                pago.mantenerPendiente(resultado.referenciaExterna)
                self._actualizar_resultado(
                    conexion, pago, EstadoPago.APROBADO.value
                )
                return pago, "derivar_tardio"

            raise ValueError("La pasarela devolvió un estado no procesable.")

    def recuperarAprobacionesPendientes(self) -> list[Pago]:
        try:
            with self._proveedor_conexion() as conexion:
                filas = conexion.execute(
                    f"{self._CONSULTA_PAGOS} WHERE resultado_pendiente = %s "
                    "ORDER BY creado_en, id",
                    (EstadoPago.APROBADO.value,),
                ).fetchall()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error
        return [self._a_pago(fila) for fila in filas]

    def recuperarAprobacionesPendientesDeEmision(self) -> list[Pago]:
        try:
            with self._proveedor_conexion() as conexion:
                filas = conexion.execute(
                    f"{self._CONSULTA_PAGOS} WHERE id IN ("
                    "SELECT id FROM public.pagos WHERE emision_pendiente = TRUE "
                    "AND estado = 'APROBADO') ORDER BY creado_en, id"
                ).fetchall()
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error
        return [self._a_pago(fila) for fila in filas]

    def marcarEmisionVerificada(self, pagoId: str) -> bool:
        pago_id = self._a_uuid(pagoId)
        if pago_id is None:
            return False
        with self._transaccion() as conexion:
            resultado = conexion.execute(
                "UPDATE public.pagos SET emision_pendiente = FALSE "
                "WHERE id = %s AND estado = 'APROBADO' AND emision_pendiente = TRUE",
                (pago_id,),
            )
            if resultado.rowcount == 1:
                return True
            fila = conexion.execute(
                "SELECT estado, emision_pendiente FROM public.pagos WHERE id = %s",
                (pago_id,),
            ).fetchone()
            return fila is not None and fila[0] == "APROBADO" and not fila[1]

    @staticmethod
    def _insertar(
        conexion: psycopg.Connection,
        pago: Pago,
        *,
        emision_pendiente: bool = False,
    ) -> None:
        conexion.execute(
            "INSERT INTO public.pagos "
            "(id, reserva_id, monto, pasarela, referencia_externa, estado, creado_en, "
            "clave_idempotencia, emision_pendiente) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                uuid.UUID(pago.id),
                uuid.UUID(pago.reservaId),
                pago.monto,
                pago.pasarela,
                pago.referenciaExterna,
                pago.estado.value,
                pago.creadoEn,
                uuid.UUID(pago.claveIdempotencia),
                emision_pendiente,
            ),
        )

    @staticmethod
    def _actualizar_resultado(
        conexion: psycopg.Connection,
        pago: Pago,
        resultado_pendiente: str | None,
        *,
        emision_pendiente: bool = False,
    ) -> None:
        actualizadas = conexion.execute(
            "UPDATE public.pagos SET referencia_externa = %s, estado = %s, "
            "resultado_pendiente = %s, emision_pendiente = %s "
            "WHERE id = %s AND estado = 'PENDIENTE'",
            (
                pago.referenciaExterna,
                pago.estado.value,
                resultado_pendiente,
                emision_pendiente,
                uuid.UUID(pago.id),
            ),
        ).rowcount
        if actualizadas != 1:
            raise ValueError("El pago cambió antes de guardar el resultado.")

    def _bloquear_evento_localidad_reserva(
        self,
        conexion: psycopg.Connection,
        reserva_id: str,
    ) -> tuple[tuple[Any, ...], Reserva]:
        reserva_uuid = uuid.UUID(reserva_id)
        relaciones = conexion.execute(
            "SELECT evento_id, localidad_id FROM public.reservas WHERE id = %s",
            (reserva_uuid,),
        ).fetchone()
        if relaciones is None:
            raise LookupError("No existe la reserva solicitada.")

        evento = conexion.execute(
            "SELECT estado, (fecha + hora_inicio) AT TIME ZONE 'America/Bogota' "
            "FROM public.eventos WHERE id = %s FOR SHARE",
            (relaciones[0],),
        ).fetchone()
        if evento is None:
            raise LookupError("No existe el evento de la reserva.")

        localidad = conexion.execute(
            "SELECT id FROM public.localidades WHERE id = %s FOR UPDATE",
            (relaciones[1],),
        ).fetchone()
        if localidad is None:
            raise LookupError("No existe la localidad de la reserva.")

        fila = conexion.execute(
            f"{self._CONSULTA_RESERVA} WHERE id = %s FOR UPDATE", (reserva_uuid,)
        ).fetchone()
        if fila is None:
            raise LookupError("No existe la reserva solicitada.")
        return evento, self._a_reserva(fila)

    @staticmethod
    def _exigir_pago_posible(
        evento: tuple[Any, ...], reserva: Reserva, pago: Pago, ahora: datetime
    ) -> None:
        estado_evento, inicio_evento = evento
        if estado_evento != "PUBLICADO":
            raise ValueError("El evento ya no está publicado y no acepta pagos.")
        if inicio_evento <= ahora:
            raise ValueError("La venta del evento está cerrada.")
        if reserva.estado != EstadoReserva.VIGENTE:
            raise ValueError("La reserva no está vigente.")
        if not reserva.estaVigente(ahora):
            raise ValueError("La reserva ya venció.")
        if reserva.total is None:
            raise ValueError("La tarifa de la reserva todavía no está calculada.")
        if reserva.total != pago.monto:
            raise ValueError("El monto del intento no coincide con el total de la reserva.")
        if pago.esGratuito() != (reserva.total == 0):
            raise ValueError("El tipo de operación no coincide con la tarifa de la reserva.")

    @staticmethod
    def _puede_confirmarse(
        evento: tuple[Any, ...], reserva: Reserva, pago: Pago, ahora: datetime
    ) -> bool:
        estado_evento, inicio_evento = evento
        return (
            estado_evento == "PUBLICADO"
            and inicio_evento > ahora
            and reserva.estado == EstadoReserva.VIGENTE
            and reserva.estaVigente(ahora)
            and reserva.total == pago.monto
        )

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

    @staticmethod
    def _a_pago(fila: tuple[Any, ...]) -> Pago:
        pago_id, reserva_id, monto, pasarela, referencia, estado, creado_en, clave = fila
        return Pago.reconstruir(
            id=str(pago_id),
            reservaId=str(reserva_id),
            monto=monto,
            pasarela=pasarela,
            referenciaExterna=referencia,
            estado=EstadoPago(estado),
            creadoEn=creado_en,
            claveIdempotencia=str(clave),
        )

    @contextmanager
    def _transaccion(self) -> Iterator[psycopg.Connection]:
        try:
            with self._proveedor_conexion() as conexion:
                yield conexion
        except psycopg.errors.UniqueViolation as error:
            raise ValueError(
                "Ya existe un intento activo o se reutilizó una clave/referencia de pago."
            ) from error
        except psycopg.errors.NumericValueOutOfRange as error:
            raise ValueError("El monto supera el máximo que se puede almacenar.") from error
        except psycopg.Error as error:
            raise RuntimeError(self._MENSAJE_FALLO) from error

    @staticmethod
    def _a_uuid(valor: str) -> uuid.UUID | None:
        try:
            return uuid.UUID(valor)
        except (ValueError, AttributeError, TypeError):
            return None

    @staticmethod
    def _normalizar_instante(instante: datetime) -> datetime:
        if (
            not isinstance(instante, datetime)
            or instante.tzinfo is None
            or instante.utcoffset() is None
        ):
            raise ValueError("El instante debe incluir zona horaria.")
        return instante.astimezone(timezone.utc)
