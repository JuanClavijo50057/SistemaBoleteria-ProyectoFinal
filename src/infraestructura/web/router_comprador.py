from uuid import UUID

from fastapi import APIRouter, HTTPException, Response, status

from src.application.dto.pago_entrada import PagoEntrada
from src.application.pagar_reserva import PagarReserva
from src.domain.estado_pago import EstadoPago
from src.infraestructura.web.pago_respuesta import PagoRespuesta


class RouterComprador:
    """Adaptador HTTP del flujo de pago del comprador."""

    def __init__(self, pagar_reserva: PagarReserva) -> None:
        self.router = APIRouter()
        self._pagar_reserva = pagar_reserva
        self._registrar_rutas()

    def _registrar_rutas(self) -> None:
        @self.router.post(
            "/reservas/{id}/pagos",
            response_model=PagoRespuesta,
            status_code=status.HTTP_200_OK,
        )
        def pagar(id: UUID, response: Response) -> PagoRespuesta:
            try:
                salida = self._pagar_reserva.ejecutar(PagoEntrada(reservaId=str(id)))
            except LookupError as error:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=str(error),
                ) from error
            except ValueError as error:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=str(error),
                ) from error
            except RuntimeError as error:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="El servicio de pagos no está disponible temporalmente.",
                ) from error

            if salida.estado == EstadoPago.PENDIENTE:
                response.status_code = status.HTTP_202_ACCEPTED
            return PagoRespuesta.desde_salida(salida)
