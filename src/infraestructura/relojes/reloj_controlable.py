from datetime import datetime, timezone

from src.application.puertos.reloj import Reloj


class RelojControlable(Reloj):
    """Reloj en memoria que permite fijar el instante para validar escenarios."""

    def __init__(self, instante_inicial: datetime) -> None:
        self.fijar(instante_inicial)

    def fijar(self, instante: datetime) -> None:
        """Fija el instante que entregará el reloj, normalizado a UTC."""
        if not isinstance(instante, datetime) or instante.utcoffset() is None:
            raise ValueError("El instante del reloj controlable debe incluir zona horaria.")
        self._instante = instante.astimezone(timezone.utc)

    def ahora(self) -> datetime:
        return self._instante
