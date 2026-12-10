from datetime import datetime, timezone

from src.application.puertos.reloj import Reloj


class RelojSistema(Reloj):
    """Reloj de operación normal: entrega la hora del sistema en UTC."""

    def ahora(self) -> datetime:
        return datetime.now(timezone.utc)
