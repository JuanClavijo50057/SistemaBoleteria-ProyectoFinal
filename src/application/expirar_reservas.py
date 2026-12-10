from src.application.dto.expiracion_salida import ExpiracionSalida
from src.application.puertos.reloj import Reloj
from src.application.puertos.repositorio_reserva import RepositorioReserva
from src.domain.estado_reserva import EstadoReserva


class ExpirarReservas:
    """Caso de uso CU-15 para vencer las reservas que cumplieron su plazo."""

    def __init__(self, repositorio_reserva: RepositorioReserva, reloj: Reloj) -> None:
        self._repositorio_reserva = repositorio_reserva
        self._reloj = reloj

    def ejecutar(self) -> ExpiracionSalida:
        """Vence las reservas VIGENTE ya cumplidas y cuenta las que quedaron guardadas."""
        ahora = self._reloj.ahora()
        reservas = self._repositorio_reserva.obtenerTodos(
            estado=EstadoReserva.VIGENTE,
            expiranHasta=ahora,
        )

        vencidas = 0
        for reserva in reservas:
            reserva.vencer(ahora)
            if self._repositorio_reserva.guardar(reserva, estado_esperado=EstadoReserva.VIGENTE):
                vencidas += 1

        return ExpiracionSalida(reservasVencidas=vencidas)
