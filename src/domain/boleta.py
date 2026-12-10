import uuid

from src.domain.estado_boleta import EstadoBoleta


class Boleta:
    """Boleta de un cupo pagado, con su código único y la imagen de su QR."""

    def __init__(
        self,
        id: str,
        reservaId: str,
        codigo: str,
        imagenQR: bytes,
        valor: int,
        conDescuento: bool,
        estado: EstadoBoleta = EstadoBoleta.EMITIDA,
    ) -> None:
        self._id = self._validar_uuid(id, "id")
        self._reserva_id = self._validar_uuid(reservaId, "reservaId")
        if not isinstance(codigo, str) or not codigo or codigo != codigo.strip():
            raise ValueError("El código de la boleta es obligatorio y no admite espacios al borde.")
        self._codigo = codigo
        if not isinstance(imagenQR, bytes) or not imagenQR:
            raise ValueError("La imagen QR de la boleta es obligatoria.")
        self._imagen_qr = imagenQR
        self._valor = self._validar_monto(valor, "valor")
        if not isinstance(conDescuento, bool):
            raise ValueError("El campo 'conDescuento' debe ser True o False.")
        self._con_descuento = conDescuento
        if not isinstance(estado, EstadoBoleta):
            raise ValueError("El estado de la boleta no es válido.")
        self._estado = estado

    @property
    def id(self) -> str:
        return self._id

    @property
    def reservaId(self) -> str:
        return self._reserva_id

    @property
    def codigo(self) -> str:
        return self._codigo

    @property
    def imagenQR(self) -> bytes:
        return self._imagen_qr

    @property
    def valor(self) -> int:
        return self._valor

    @property
    def conDescuento(self) -> bool:
        return self._con_descuento

    @property
    def estado(self) -> EstadoBoleta:
        return self._estado

    def estaEmitida(self) -> bool:
        return self._estado == EstadoBoleta.EMITIDA

    @classmethod
    def repartirValores(
        cls,
        precio: int,
        cantidad: int,
        descuentoAplicado: int,
        total: int,
    ) -> list[tuple[int, bool]]:
        """Retorna (valor, conDescuento) por cupo; el descuento lo lleva una sola boleta.

        No recalcula la tarifa: lanza ValueError si el reparto no suma el total pagado.
        """
        cls._validar_monto(precio, "precio")
        cls._validar_monto(descuentoAplicado, "descuentoAplicado")
        cls._validar_monto(total, "total")
        if isinstance(cantidad, bool) or not isinstance(cantidad, int) or cantidad < 1:
            raise ValueError("La cantidad de boletas debe ser un entero mayor o igual que 1.")
        if descuentoAplicado > precio:
            raise ValueError("El descuento no puede superar el precio de una boleta.")

        valores = [(precio, False)] * cantidad
        if descuentoAplicado > 0:
            valores[0] = (precio - descuentoAplicado, True)
        if sum(valor for valor, _ in valores) != total:
            raise ValueError("Los valores de las boletas no suman el total de la reserva.")
        return valores

    @staticmethod
    def _validar_uuid(valor: str, campo: str) -> str:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"El campo '{campo}' debe ser un UUID válido.")
        try:
            return str(uuid.UUID(valor.strip()))
        except ValueError as error:
            raise ValueError(f"El campo '{campo}' debe ser un UUID válido.") from error

    @staticmethod
    def _validar_monto(valor: int, campo: str) -> int:
        # bool es subclase de int y no representa un monto en COP.
        if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
            raise ValueError(f"El campo '{campo}' debe ser un entero mayor o igual que 0.")
        return valor
