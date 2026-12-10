from abc import ABC, abstractmethod
from datetime import datetime


class Reloj(ABC):
    """Puerto que entrega el instante actual consciente de zona horaria en UTC."""

    @abstractmethod
    def ahora(self) -> datetime:
        """Retorna el instante actual en UTC con zona horaria explícita."""
