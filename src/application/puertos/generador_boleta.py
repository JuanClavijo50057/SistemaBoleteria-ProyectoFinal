from abc import ABC, abstractmethod


class GeneradorBoleta(ABC):
    """Puerto de generación del código de una boleta y de la imagen de su QR (ADR-010)."""

    @abstractmethod
    def generarCodigo(self) -> str:
        """Retorna un código aleatorio y no consecutivo; no garantiza que esté libre."""

    @abstractmethod
    def generarImagenQR(self, codigo: str) -> bytes:
        """Retorna la imagen PNG de un QR que codifica únicamente el código."""
