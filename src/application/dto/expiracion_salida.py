from dataclasses import dataclass


@dataclass(frozen=True)
class ExpiracionSalida:
    """DTO de salida con el resultado de una ejecución de la expiración."""

    reservasVencidas: int
