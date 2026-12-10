from datetime import datetime, timezone
from typing import Self
import uuid

from src.domain.estado_pago import EstadoPago


class Pago:
    """Entidad de dominio que representa un intento de pago o confirmación gratuita."""

    PROVEEDOR_SIN_COBRO = "sin_cobro"

    def __init__(
        self,
        id: str,
        reservaId: str,
        monto: int,
        pasarela: str,
        referenciaExterna: str | None,
        estado: EstadoPago,
        creadoEn: datetime,
        claveIdempotencia: str,
    ) -> None:
        self._id = self._validar_uuid(id, "id")
        self._reserva_id = self._validar_uuid(reservaId, "reservaId")
        self._monto = self._validar_monto(monto)
        self._pasarela = self._validar_texto_obligatorio(pasarela, "pasarela")
        self._referencia_externa = self._validar_referencia_opcional(referenciaExterna)
        self._estado = self._validar_estado(estado)
        self._creado_en = self._normalizar_creado_en(creadoEn)
        self._clave_idempotencia = self._validar_uuid(claveIdempotencia, "claveIdempotencia")

        if self._clave_idempotencia == self._reserva_id:
            raise ValueError(
                "La clave de idempotencia debe identificar al intento y no a la reserva."
            )

        self._validar_consistencia_proveedor_y_estado()

    @classmethod
    def crearIntento(
        cls,
        id: str,
        reservaId: str,
        monto: int,
        pasarela: str,
        creadoEn: datetime,
        claveIdempotencia: str | None = None,
    ) -> Self:
        """Crea un nuevo intento de pago monetario en estado PENDIENTE."""
        pasarela_valida = cls._validar_texto_obligatorio(pasarela, "pasarela")
        if pasarela_valida == cls.PROVEEDOR_SIN_COBRO:
            raise ValueError(
                "El identificador 'sin_cobro' solo aplica a operaciones gratuitas confirmadas."
            )
        monto_valido = cls._validar_monto(monto)
        if monto_valido <= 0:
            raise ValueError("Un intento de cobro en pasarela debe tener monto mayor a 0 COP.")

        clave = id if claveIdempotencia is None else claveIdempotencia
        return cls(
            id=id,
            reservaId=reservaId,
            monto=monto_valido,
            pasarela=pasarela_valida,
            referenciaExterna=None,
            estado=EstadoPago.PENDIENTE,
            creadoEn=creadoEn,
            claveIdempotencia=clave,
        )

    @classmethod
    def crearGratuito(
        cls,
        id: str,
        reservaId: str,
        creadoEn: datetime,
        claveIdempotencia: str | None = None,
    ) -> Self:
        """Crea una operación gratuita de 0 COP confirmada directamente como APROBADO."""
        clave = id if claveIdempotencia is None else claveIdempotencia
        return cls(
            id=id,
            reservaId=reservaId,
            monto=0,
            pasarela=cls.PROVEEDOR_SIN_COBRO,
            referenciaExterna=None,
            estado=EstadoPago.APROBADO,
            creadoEn=creadoEn,
            claveIdempotencia=clave,
        )

    @classmethod
    def reconstruir(
        cls,
        id: str,
        reservaId: str,
        monto: int,
        pasarela: str,
        referenciaExterna: str | None,
        estado: EstadoPago,
        creadoEn: datetime,
        claveIdempotencia: str,
    ) -> Self:
        """Reconstruye un pago persistido conservando proveedor, referencia y estado."""
        return cls(
            id=id,
            reservaId=reservaId,
            monto=monto,
            pasarela=pasarela,
            referenciaExterna=referenciaExterna,
            estado=estado,
            creadoEn=creadoEn,
            claveIdempotencia=claveIdempotencia,
        )

    @property
    def id(self) -> str:
        return self._id

    @property
    def reservaId(self) -> str:
        return self._reserva_id

    @property
    def monto(self) -> int:
        return self._monto

    @property
    def pasarela(self) -> str:
        return self._pasarela

    @property
    def referenciaExterna(self) -> str | None:
        return self._referencia_externa

    @property
    def estado(self) -> EstadoPago:
        return self._estado

    @property
    def creadoEn(self) -> datetime:
        return self._creado_en

    @property
    def claveIdempotencia(self) -> str:
        return self._clave_idempotencia

    def estaPendiente(self) -> bool:
        return self._estado == EstadoPago.PENDIENTE

    def estaAprobado(self) -> bool:
        return self._estado == EstadoPago.APROBADO

    def estaRechazado(self) -> bool:
        return self._estado == EstadoPago.RECHAZADO

    def estaReembolsado(self) -> bool:
        return self._estado == EstadoPago.REEMBOLSADO

    def esGratuito(self) -> bool:
        return self._pasarela == self.PROVEEDOR_SIN_COBRO

    def aprobar(self, referenciaExterna: str | None = None) -> None:
        """Transiciona de PENDIENTE a APROBADO; repetir la misma aprobación es idempotente."""
        if self.esGratuito():
            if referenciaExterna is not None:
                raise ValueError("Una operación gratuita no admite referencia externa.")
            if self._estado == EstadoPago.APROBADO:
                return
            raise ValueError(f"No se puede aprobar un pago en estado {self._estado.value}.")

        ref_valida = self._validar_referencia_requerida(referenciaExterna)
        if self._estado == EstadoPago.APROBADO:
            if self._referencia_externa == ref_valida:
                return
            raise ValueError("El pago ya fue aprobado con una referencia externa distinta.")
        if self._estado != EstadoPago.PENDIENTE:
            raise ValueError(f"No se puede aprobar un pago en estado {self._estado.value}.")
        if (
            self._referencia_externa is not None
            and self._referencia_externa != ref_valida
        ):
            raise ValueError("El pago pendiente ya tiene otra referencia externa asignada.")

        self._referencia_externa = ref_valida
        self._estado = EstadoPago.APROBADO

    def rechazar(self, referenciaExterna: str | None = None) -> None:
        """Transiciona de PENDIENTE a RECHAZADO; repetir el mismo rechazo es idempotente."""
        ref_valida = self._validar_referencia_opcional(referenciaExterna)
        if self._estado == EstadoPago.RECHAZADO:
            if ref_valida is not None:
                if self._referencia_externa is not None and self._referencia_externa != ref_valida:
                    raise ValueError("El pago ya fue rechazado con una referencia externa distinta.")
                self._referencia_externa = ref_valida
            return
        if self._estado != EstadoPago.PENDIENTE:
            raise ValueError(f"No se puede rechazar un pago en estado {self._estado.value}.")

        if ref_valida is not None:
            self._referencia_externa = ref_valida
        self._estado = EstadoPago.RECHAZADO

    def mantenerPendiente(self, referenciaExterna: str | None = None) -> None:
        """Mantiene el estado PENDIENTE registrando la referencia externa si fue informada."""
        ref_valida = self._validar_referencia_opcional(referenciaExterna)
        if self._estado != EstadoPago.PENDIENTE:
            raise ValueError(
                f"No se puede regresar un pago en estado {self._estado.value} a PENDIENTE."
            )
        if ref_valida is not None:
            if self._referencia_externa is not None and self._referencia_externa != ref_valida:
                raise ValueError("El pago pendiente ya tiene otra referencia externa asignada.")
            self._referencia_externa = ref_valida

    def reembolsar(self) -> None:
        """Transiciona de APROBADO a REEMBOLSADO conservando proveedor y referencia."""
        if self._estado == EstadoPago.REEMBOLSADO:
            return
        if self._estado != EstadoPago.APROBADO:
            raise ValueError(
                f"Solo se puede reembolsar un pago APROBADO, no en estado {self._estado.value}."
            )
        self._estado = EstadoPago.REEMBOLSADO

    def _validar_consistencia_proveedor_y_estado(self) -> None:
        if self._pasarela == self.PROVEEDOR_SIN_COBRO:
            if self._monto != 0:
                raise ValueError("Una operación 'sin_cobro' debe tener monto igual a 0 COP.")
            if self._referencia_externa is not None:
                raise ValueError("Una operación 'sin_cobro' debe tener referencia externa nula.")
            if self._estado not in (EstadoPago.APROBADO, EstadoPago.REEMBOLSADO):
                raise ValueError(
                    "Una operación 'sin_cobro' solo admite estado APROBADO o REEMBOLSADO."
                )
            return

        if self._monto <= 0:
            raise ValueError("Un pago con proveedor externo debe tener monto mayor a 0 COP.")
        if (
            self._estado in (EstadoPago.APROBADO, EstadoPago.REEMBOLSADO)
            and self._referencia_externa is None
        ):
            raise ValueError(
                "Un pago monetario APROBADO o REEMBOLSADO requiere referencia externa."
            )

    @staticmethod
    def _validar_uuid(valor: str, campo: str) -> str:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"El campo '{campo}' debe ser un UUID válido.")
        try:
            return str(uuid.UUID(valor.strip()))
        except ValueError as exc:
            raise ValueError(f"El campo '{campo}' debe ser un UUID válido.") from exc

    @staticmethod
    def _validar_monto(monto: int) -> int:
        # bool hereda de int en Python y no es un monto válido en COP.
        if isinstance(monto, bool) or not isinstance(monto, int) or monto < 0:
            raise ValueError("El monto debe ser un entero en COP mayor o igual a 0.")
        return monto

    @staticmethod
    def _validar_texto_obligatorio(valor: str, campo: str) -> str:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"El campo '{campo}' es obligatorio y no puede estar vacío.")
        return valor.strip()

    @staticmethod
    def _validar_referencia_opcional(referencia: str | None) -> str | None:
        if referencia is None:
            return None
        if not isinstance(referencia, str) or not referencia.strip():
            raise ValueError("La referencia externa, si se informa, no puede estar vacía.")
        return referencia.strip()

    @classmethod
    def _validar_referencia_requerida(cls, referencia: str | None) -> str:
        ref = cls._validar_referencia_opcional(referencia)
        if ref is None:
            raise ValueError("Una aprobación monetaria requiere referencia externa.")
        return ref

    @staticmethod
    def _validar_estado(estado: EstadoPago) -> EstadoPago:
        if not isinstance(estado, EstadoPago):
            raise ValueError("El estado del pago no es válido.")
        return estado

    @staticmethod
    def _normalizar_creado_en(creado_en: datetime) -> datetime:
        if (
            not isinstance(creado_en, datetime)
            or creado_en.tzinfo is None
            or creado_en.utcoffset() is None
        ):
            raise ValueError("El instante 'creadoEn' debe incluir zona horaria.")
        return creado_en.astimezone(timezone.utc)
