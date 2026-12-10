from abc import ABC, abstractmethod
from datetime import datetime

from src.domain.estado_reserva import EstadoReserva
from src.domain.reserva import Reserva


class RepositorioReserva(ABC):
    """Puerto de persistencia para consultar y guardar reservas."""

    @abstractmethod
    def buscarPorId(self, id: str) -> Reserva | None:
        """Retorna la reserva por identificador, o None si no existe."""

    @abstractmethod
    def obtenerTodos(
        self,
        *,
        estado: EstadoReserva | None = None,
        expiranHasta: datetime | None = None,
    ) -> list[Reserva]:
        """Retorna las reservas persistidas que cumplen los filtros indicados.

        Con expiranHasta solo retorna las reservas cuyo expiraEn es menor o igual
        que ese instante.
        """

    @abstractmethod
    def guardar(self, reserva: Reserva, *, estado_esperado: EstadoReserva) -> bool:
        """Guarda el estado de la reserva solo si todavía está en el estado esperado.

        Retorna False, sin modificar nada, si ya no estaba en ese estado.
        """
