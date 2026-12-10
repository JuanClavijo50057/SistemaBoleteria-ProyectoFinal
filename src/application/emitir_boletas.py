import logging
import uuid

from src.application.dto.emision_salida import EmisionSalida
from src.application.puertos.generador_boleta import GeneradorBoleta
from src.application.puertos.repositorio_boleta import RepositorioBoleta
from src.application.puertos.repositorio_localidad import RepositorioLocalidad
from src.domain.boleta import Boleta
from src.domain.estado_reserva import EstadoReserva
from src.domain.reserva import Reserva

_REGISTRO = logging.getLogger(__name__)


class EmitirBoletas:
    """Caso de uso CU-12: emite una boleta por cada cupo de una reserva pagada."""

    _INTENTOS_CODIGO = 3

    def __init__(
        self,
        repositorio_boleta: RepositorioBoleta,
        repositorio_localidad: RepositorioLocalidad,
        generador_boleta: GeneradorBoleta,
    ) -> None:
        self._repositorio_boleta = repositorio_boleta
        self._repositorio_localidad = repositorio_localidad
        self._generador_boleta = generador_boleta

    def ejecutar(self, reserva: Reserva) -> EmisionSalida:
        """Emite todas las boletas de la reserva o ninguna; repetirlo no las duplica."""
        if not isinstance(reserva, Reserva):
            raise ValueError("La reserva a emitir no es válida.")
        if reserva.estado != EstadoReserva.PAGADA:
            return EmisionSalida(reservaId=reserva.id, emitidas=False)
        if self._repositorio_boleta.obtenerTodos(reservaId=reserva.id):
            return EmisionSalida(reservaId=reserva.id, emitidas=True)

        try:
            boletas = self._crear_boletas(reserva)
            guardadas = self._repositorio_boleta.guardar(boletas)
        except Exception:
            _REGISTRO.exception("No se pudieron emitir las boletas de la reserva %s.", reserva.id)
            return EmisionSalida(reservaId=reserva.id, emitidas=False)

        if not guardadas:
            # Otra emisión de la misma reserva ganó y es la que envía.
            return EmisionSalida(reservaId=reserva.id, emitidas=True)
        return EmisionSalida(reservaId=reserva.id, emitidas=True)

    def _crear_boletas(self, reserva: Reserva) -> list[Boleta]:
        """Arma en memoria el lote completo, sin guardar nada."""
        localidad = self._repositorio_localidad.buscarPorId(reserva.localidadId)
        if localidad is None:
            raise LookupError("No existe la localidad de la reserva.")
        if reserva.total is None:
            raise ValueError("La reserva no tiene un total calculado.")

        boletas: list[Boleta] = []
        codigos: set[str] = set()
        for valor, con_descuento in Boleta.repartirValores(
            localidad.precioBoleta,
            reserva.cantidad,
            reserva.descuentoAplicado,
            reserva.total,
        ):
            codigo = self._generar_codigo_libre(codigos)
            codigos.add(codigo)
            boletas.append(
                Boleta(
                    id=str(uuid.uuid4()),
                    reservaId=reserva.id,
                    codigo=codigo,
                    imagenQR=self._generador_boleta.generarImagenQR(codigo),
                    valor=valor,
                    conDescuento=con_descuento,
                )
            )
        return boletas

    def _generar_codigo_libre(self, codigos_del_lote: set[str]) -> str:
        for _ in range(self._INTENTOS_CODIGO):
            codigo = self._generador_boleta.generarCodigo()
            if codigo not in codigos_del_lote and not self._repositorio_boleta.obtenerTodos(
                codigo=codigo
            ):
                return codigo
        raise RuntimeError(
            f"No se obtuvo un código libre en {self._INTENTOS_CODIGO} intentos."
        )
