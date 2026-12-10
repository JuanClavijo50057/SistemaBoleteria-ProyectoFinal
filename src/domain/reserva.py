from datetime import datetime

from src.domain.estado_reserva import EstadoReserva


class Reserva:
    """Apartado temporal de boletas de una localidad hecho por un comprador."""

    MAX_BOLETAS = 4

    def __init__(
        self,
        id: str,
        compradorId: str,
        eventoId: str,
        localidadId: str,
        cantidad: int,
        total: int,
        descuentoAplicado: int,
        creadaEn: datetime,
        expiraEn: datetime,
        estado: EstadoReserva = EstadoReserva.VIGENTE,
    ) -> None:
        self._id = self._validar_texto_obligatorio(id, "id")
        self._comprador_id = self._validar_texto_obligatorio(compradorId, "compradorId")
        self._evento_id = self._validar_texto_obligatorio(eventoId, "eventoId")
        self._localidad_id = self._validar_texto_obligatorio(localidadId, "localidadId")
        self._cantidad = self._validar_cantidad(cantidad)
        self._total = self._validar_monto(total, "total")
        self._descuento_aplicado = self._validar_monto(descuentoAplicado, "descuentoAplicado")
        self._creada_en = self._validar_instante(creadaEn, "creadaEn")
        self._expira_en = self._validar_instante(expiraEn, "expiraEn")
        if self._expira_en <= self._creada_en:
            raise ValueError("El campo 'expiraEn' debe ser posterior a 'creadaEn'.")
        if not isinstance(estado, EstadoReserva):
            raise ValueError("El estado de la reserva no es válido.")
        self._estado = estado

    @property
    def id(self) -> str:
        return self._id

    @property
    def compradorId(self) -> str:
        return self._comprador_id

    @property
    def eventoId(self) -> str:
        return self._evento_id

    @property
    def localidadId(self) -> str:
        return self._localidad_id

    @property
    def cantidad(self) -> int:
        return self._cantidad

    @property
    def total(self) -> int:
        return self._total

    @property
    def descuentoAplicado(self) -> int:
        return self._descuento_aplicado

    @property
    def creadaEn(self) -> datetime:
        return self._creada_en

    @property
    def expiraEn(self) -> datetime:
        return self._expira_en

    @property
    def estado(self) -> EstadoReserva:
        return self._estado

    def estaVigente(self, ahora: datetime) -> bool:
        """Indica si la reserva está en estado VIGENTE y su plazo no se ha cumplido."""
        return self._estado == EstadoReserva.VIGENTE and not self.estaVencida(ahora)

    def estaVencida(self, ahora: datetime) -> bool:
        """Indica si el plazo ya se cumplió: expiraEn es menor o igual que ahora."""
        return self._expira_en <= self._validar_instante(ahora, "ahora")

    def vencer(self, ahora: datetime) -> None:
        """Pasa a VENCIDA una reserva VIGENTE cuyo plazo ya se cumplió."""
        if self._estado != EstadoReserva.VIGENTE:
            raise ValueError("Solo puede vencer una reserva en estado VIGENTE.")
        if not self.estaVencida(ahora):
            raise ValueError("La reserva todavía no ha cumplido su plazo.")
        self._estado = EstadoReserva.VENCIDA

    @staticmethod
    def _validar_texto_obligatorio(valor: str, campo: str) -> str:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"El campo '{campo}' es obligatorio y no puede estar vacío.")
        return valor.strip()

    @classmethod
    def _validar_cantidad(cls, valor: int) -> int:
        # bool es subclase de int y no representa una cantidad.
        if (
            isinstance(valor, bool)
            or not isinstance(valor, int)
            or not 1 <= valor <= cls.MAX_BOLETAS
        ):
            raise ValueError(
                f"El campo 'cantidad' debe ser un número entero entre 1 y {cls.MAX_BOLETAS}."
            )
        return valor

    @staticmethod
    def _validar_monto(valor: int, campo: str) -> int:
        if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
            raise ValueError(f"El campo '{campo}' debe ser un número entero mayor o igual que 0.")
        return valor

    @staticmethod
    def _validar_instante(valor: datetime, campo: str) -> datetime:
        if not isinstance(valor, datetime) or valor.utcoffset() is None:
            raise ValueError(f"El campo '{campo}' debe ser un instante con zona horaria.")
        return valor
