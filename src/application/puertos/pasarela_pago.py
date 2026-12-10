from abc import ABC, abstractmethod

from src.application.dto.resultado_pago import ResultadoPago


class PasarelaPago(ABC):
    """Puerto único para cobrar, consultar y reembolsar con proveedores de pago.

    Cada adaptador concreto representa un proveedor identificado en configuración
    (por ejemplo, Mercado Pago Colombia o Wompi) y normaliza las respuestas a los
    estados canónicos APROBADO, RECHAZADO o PENDIENTE mediante ResultadoPago.

    La clave de idempotencia identifica de forma única cada intento de pago (no
    se comparte entre reintentos de una misma reserva) y debe reutilizarse solo
    al repetir técnicamente el mismo intento. Ante fallos de red o respuestas
    inciertas, el adaptador nunca debe reportar RECHAZADO: debe mantener el
    resultado como PENDIENTE (con referenciaExterna=None si no se obtuvo) para
    permitir reconciliación posterior sin cobros duplicados.
    """

    @abstractmethod
    def cobrar(
        self,
        reservaId: str,
        monto: int,
        claveIdempotencia: str,
    ) -> ResultadoPago:
        """Inicia el cobro de un monto entero en COP usando la clave del intento."""

    @abstractmethod
    def consultar(self, referenciaExterna: str) -> ResultadoPago:
        """Consulta el estado actual de un cobro mediante su referencia externa."""

    @abstractmethod
    def reembolsar(self, referenciaExterna: str, monto: int) -> None:
        """Solicita el reembolso del monto en COP para una transacción aprobada."""
