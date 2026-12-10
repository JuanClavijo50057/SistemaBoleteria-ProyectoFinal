from abc import ABC, abstractmethod

from src.domain.estado_evento import EstadoEvento
from src.domain.localidad import Localidad


class RepositorioLocalidad(ABC):
    """Puerto de persistencia para consultar, guardar y eliminar localidades."""

    @abstractmethod
    def buscarPorId(self, id: str) -> Localidad | None:
        """Retorna la localidad correspondiente al identificador o None si no existe."""

    @abstractmethod
    def obtenerTodos(self, *, eventoId: str | None = None) -> list[Localidad]:
        """Retorna las localidades persistidas, o solo las del evento indicado."""

    @abstractmethod
    def guardar(
        self,
        localidad: Localidad,
        *,
        estado_evento_esperado: EstadoEvento,
        es_nueva: bool,
    ) -> None:
        """Inserta o actualiza una localidad mientras su evento conserve el estado esperado.

        Si es_nueva es False actualiza únicamente el registro existente y nunca
        inserta un reemplazo.
        """

    @abstractmethod
    def eliminar(self, id: str, *, estado_evento_esperado: EstadoEvento) -> None:
        """Elimina la localidad mientras su evento conserve el estado esperado."""
