from abc import ABC, abstractmethod

from src.domain.boleta import Boleta


class RepositorioBoleta(ABC):
    """Puerto de persistencia de boletas."""

    @abstractmethod
    def buscarPorId(self, id: str) -> Boleta | None:
        """Retorna la boleta por identificador, o None si no existe."""

    @abstractmethod
    def obtenerTodos(
        self,
        *,
        reservaId: str | None = None,
        codigo: str | None = None,
    ) -> list[Boleta]:
        """Retorna las boletas persistidas que cumplen los filtros indicados."""

    @abstractmethod
    def guardar(self, boletas: list[Boleta]) -> bool:
        """Inserta de forma atómica todas las boletas de una reserva pagada, o ninguna.

        Retorna False, sin modificar nada, si la reserva ya tenía boletas. Lanza
        ValueError si el lote no puede guardarse, por ejemplo por un código repetido.
        """

    @abstractmethod
    def eliminar(self, id: str) -> bool:
        """Elimina una boleta ANULADA; es de uso interno. Retorna False si no borró nada."""
