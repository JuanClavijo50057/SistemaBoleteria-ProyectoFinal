from abc import ABC, abstractmethod

from src.domain.estado_evento import EstadoEvento
from src.domain.evento import Evento


class RepositorioEvento(ABC):
    """Puerto de persistencia para consultar, guardar y eliminar eventos."""

    @abstractmethod
    def buscarPorId(self, id: str) -> Evento | None:
        """Retorna el evento correspondiente al identificador o None si no existe."""

    @abstractmethod
    def obtenerTodos(self) -> list[Evento]:
        """Retorna la lista completa de eventos persistidos."""

    @abstractmethod
    def guardar(
        self,
        evento: Evento,
        *,
        estado_esperado: EstadoEvento | None = None,
    ) -> None:
        """Persiste un evento nuevo o actualiza uno existente condicionado al estado esperado.

        Si estado_esperado es None, inserta un evento nuevo. Si se indica
        EstadoEvento.BORRADOR, actualiza únicamente el registro existente que
        conserve ese estado y falla si no se modifica exactamente una fila, sin
        insertar un reemplazo.

        Si además el evento llega PUBLICADO, es una publicación: cambia solo el
        estado, de forma atómica y solo si el registro sigue en BORRADOR y tiene
        alguna localidad. Lanza ValueError si no se cumple, LookupError si el
        evento no existe y RuntimeError si falla el almacenamiento.
        """

    @abstractmethod
    def eliminar(self, id: str) -> None:
        """Elimina lógicamente o descarta un evento según su identificador."""
