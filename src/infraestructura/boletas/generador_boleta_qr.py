import io
import secrets

import qrcode

from src.application.puertos.generador_boleta import GeneradorBoleta


class GeneradorBoletaQR(GeneradorBoleta):
    """Genera códigos aleatorios y su QR en PNG sin salir del proceso (ADR-010)."""

    _BYTES_CODIGO = 16

    def generarCodigo(self) -> str:
        return secrets.token_urlsafe(self._BYTES_CODIGO)

    def generarImagenQR(self, codigo: str) -> bytes:
        if not isinstance(codigo, str) or not codigo:
            raise ValueError("El código de la boleta es obligatorio.")
        salida = io.BytesIO()
        qrcode.make(codigo).save(salida, format="PNG")
        return salida.getvalue()
