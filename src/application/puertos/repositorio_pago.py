from abc import ABC, abstractmethod
from datetime import datetime
from typing import Literal

from src.application.dto.resultado_pago import ResultadoPago
from src.domain.estado_pago import EstadoPago
from src.domain.pago import Pago

ResultadoAplicacionPago = Literal[
    "confirmado",
    "rechazado",
    "pendiente",
    "derivar_tardio",
    "ya_aplicado",
]


class RepositorioPago(ABC):
    """Puerto de persistencia y coordinación transaccional de pagos y reservas."""

    @abstractmethod
    def buscarPorId(self, id: str) -> Pago | None:
        """Busca un pago por su identificador."""

    @abstractmethod
    def buscarPorReservaId(self, reservaId: str) -> list[Pago]:
        """Lista los intentos registrados para una reserva."""

    @abstractmethod
    def buscarPorReferenciaExterna(self, referenciaExterna: str) -> Pago | None:
        """Busca el intento asociado a una referencia externa."""

    @abstractmethod
    def obtenerTodos(
        self,
        *,
        estado: EstadoPago | None = None,
        reservaId: str | None = None,
    ) -> list[Pago]:
        """Lista pagos con filtros opcionales por estado y reserva."""

    @abstractmethod
    def guardar(self, pago: Pago) -> None:
        """Persiste un pago sin sustituir una transición terminal incompatible."""

    @abstractmethod
    def eliminar(self, id: str) -> bool:
        """Elimina un registro por identificador; no se expone a compradores."""

    @abstractmethod
    def iniciarIntento(self, pago: Pago, ahora: datetime) -> Pago:
        """Persiste un intento o confirma atómicamente la reserva si es gratuito.

        Comprueba nuevamente reserva, tarifa, vencimiento, evento y pagos activos
        dentro de una transacción. Lanza LookupError si falta la reserva o ValueError
        si ya no puede iniciarse el pago.
        """

    @abstractmethod
    def aplicarResultado(
        self,
        pagoId: str,
        resultado: ResultadoPago,
        ahora: datetime,
    ) -> tuple[Pago, ResultadoAplicacionPago]:
        """Aplica un resultado y coordina Pago/Reserva en una sola transacción.

        Una aprobación que no pueda confirmarse normalmente se guarda como
        resultado pendiente para su posterior recuperación por CU-11.
        """

    @abstractmethod
    def recuperarAprobacionesPendientes(self) -> list[Pago]:
        """Recupera pagos con aprobación durable pendiente de resolución."""

    @abstractmethod
    def recuperarAprobacionesPendientesDeEmision(self) -> list[Pago]:
        """Recupera pagos aprobados cuya emisión de boletas no quedó verificada."""

    @abstractmethod
    def marcarEmisionVerificada(self, pagoId: str) -> bool:
        """Limpia el marcador de emisión solo para un pago todavía APROBADO."""
