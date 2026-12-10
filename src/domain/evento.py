from abc import ABC
from datetime import date, datetime, time, timezone
from typing import Self
from zoneinfo import ZoneInfo

from src.domain.estado_evento import EstadoEvento


class Evento(ABC):
    """Entidad abstracta que concentra las reglas comunes de un evento cultural."""

    _ZONA_HORARIA = ZoneInfo("America/Bogota")

    def __init__(
        self,
        id: str,
        nombre: str,
        fecha: date,
        horaInicio: time,
        lugar: str,
        estado: EstadoEvento = EstadoEvento.BORRADOR,
    ) -> None:
        if type(self) is Evento:
            raise TypeError("Evento es una clase abstracta y no puede instanciarse directamente.")

        self._id = self._validar_texto_obligatorio(id, "id")
        self._nombre = self._validar_texto_obligatorio(nombre, "nombre")
        self._fecha = self._validar_fecha(fecha)
        self._hora_inicio = self._validar_hora(horaInicio)
        self._lugar = self._validar_texto_obligatorio(lugar, "lugar")
        self._estado = self._validar_estado(estado)

    @classmethod
    def crear(
        cls,
        id: str,
        nombre: str,
        fecha: date,
        horaInicio: time,
        lugar: str,
        ahora: datetime,
    ) -> Self:
        """Crea un evento nuevo en BORRADOR exigiendo inicio estrictamente futuro."""
        evento = cls(
            id=id,
            nombre=nombre,
            fecha=fecha,
            horaInicio=horaInicio,
            lugar=lugar,
            estado=EstadoEvento.BORRADOR,
        )
        cls._validar_inicio_futuro(evento.obtenerInicio(), ahora)
        return evento

    @classmethod
    def reconstruir(
        cls,
        id: str,
        nombre: str,
        fecha: date,
        horaInicio: time,
        lugar: str,
        estado: EstadoEvento,
    ) -> Self:
        """Reconstruye un evento persistido sin revalidar si su inicio sigue siendo futuro."""
        return cls(
            id=id,
            nombre=nombre,
            fecha=fecha,
            horaInicio=horaInicio,
            lugar=lugar,
            estado=estado,
        )

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def fecha(self) -> date:
        return self._fecha

    @property
    def horaInicio(self) -> time:
        return self._hora_inicio

    @property
    def lugar(self) -> str:
        return self._lugar

    @property
    def estado(self) -> EstadoEvento:
        return self._estado

    def estaEnBorrador(self) -> bool:
        return self._estado == EstadoEvento.BORRADOR

    def estaPublicado(self) -> bool:
        return self._estado == EstadoEvento.PUBLICADO

    def publicar(self, cantidadLocalidades: int, ahora: datetime) -> None:
        """Pasa el evento de BORRADOR a PUBLICADO si aún no inicia y tiene localidades."""
        if not self.estaEnBorrador():
            raise ValueError("Solo se pueden publicar eventos en estado BORRADOR.")
        if self.ventaCerrada(ahora):
            raise ValueError("No se puede publicar un evento desde su hora de inicio.")
        if cantidadLocalidades < 1:
            raise ValueError("El evento debe tener al menos una localidad para publicarse.")

        self._estado = EstadoEvento.PUBLICADO

    def obtenerInicio(self) -> datetime:
        """Combina fecha y hora en America/Bogota y retorna el instante en UTC."""
        return self._combinar_inicio_utc(self._fecha, self._hora_inicio)

    def ventaCerrada(self, ahora: datetime) -> bool:
        """Indica si la venta cerró respecto al instante actual recibido."""
        ahora_utc = self._normalizar_ahora(ahora)
        return ahora_utc >= self.obtenerInicio()

    def editar(
        self,
        nombre: str,
        fecha: date,
        horaInicio: time,
        lugar: str,
        ahora: datetime,
    ) -> None:
        """Actualiza los datos del evento validando estado BORRADOR e inicio futuro."""
        if not self.estaEnBorrador():
            raise ValueError("Solo se pueden editar eventos en estado BORRADOR.")

        nombre_valido = self._validar_texto_obligatorio(nombre, "nombre")
        fecha_valida = self._validar_fecha(fecha)
        hora_valida = self._validar_hora(horaInicio)
        lugar_valido = self._validar_texto_obligatorio(lugar, "lugar")
        inicio_utc = self._combinar_inicio_utc(fecha_valida, hora_valida)
        self._validar_inicio_futuro(inicio_utc, ahora)

        self._nombre = nombre_valido
        self._fecha = fecha_valida
        self._hora_inicio = hora_valida
        self._lugar = lugar_valido

    def editarConTipo(
        self,
        clase_destino: type["Evento"],
        nombre: str,
        fecha: date,
        horaInicio: time,
        lugar: str,
        ahora: datetime,
    ) -> "Evento":
        """Edita el evento en BORRADOR permitiendo cambiar a otra clase concreta de Evento."""
        if not self.estaEnBorrador():
            raise ValueError("Solo se pueden editar eventos en estado BORRADOR.")
        if not (isinstance(clase_destino, type) and issubclass(clase_destino, Evento) and clase_destino is not Evento):
            raise ValueError("El tipo de evento destino no es válido.")

        if clase_destino is type(self):
            self.editar(
                nombre=nombre,
                fecha=fecha,
                horaInicio=horaInicio,
                lugar=lugar,
                ahora=ahora,
            )
            return self

        return clase_destino.crear(
            id=self._id,
            nombre=nombre,
            fecha=fecha,
            horaInicio=horaInicio,
            lugar=lugar,
            ahora=ahora,
        )

    @classmethod
    def _combinar_inicio_utc(cls, fecha: date, hora_inicio: time) -> datetime:
        inicio_local = datetime.combine(fecha, hora_inicio, tzinfo=cls._ZONA_HORARIA)
        return inicio_local.astimezone(timezone.utc)

    @staticmethod
    def _normalizar_ahora(ahora: datetime) -> datetime:
        if not isinstance(ahora, datetime) or ahora.tzinfo is None or ahora.utcoffset() is None:
            raise ValueError("El instante actual 'ahora' debe ser un datetime con zona horaria.")
        return ahora.astimezone(timezone.utc)

    @classmethod
    def _validar_inicio_futuro(cls, inicio_utc: datetime, ahora: datetime) -> None:
        ahora_utc = cls._normalizar_ahora(ahora)
        if inicio_utc <= ahora_utc:
            raise ValueError("La fecha y hora de inicio del evento deben ser posteriores al instante actual.")

    @staticmethod
    def _validar_texto_obligatorio(valor: str, campo: str) -> str:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"El campo '{campo}' es obligatorio y no puede estar vacío.")
        return valor.strip()

    @staticmethod
    def _validar_fecha(fecha: date) -> date:
        if not isinstance(fecha, date) or isinstance(fecha, datetime):
            raise ValueError("La fecha del evento debe ser una fecha válida.")
        return fecha

    @staticmethod
    def _validar_hora(hora_inicio: time) -> time:
        if not isinstance(hora_inicio, time) or hora_inicio.tzinfo is not None:
            raise ValueError("La hora de inicio debe ser una hora local válida sin zona horaria.")
        return hora_inicio

    @staticmethod
    def _validar_estado(estado: EstadoEvento) -> EstadoEvento:
        if not isinstance(estado, EstadoEvento):
            raise ValueError("El estado del evento no es válido.")
        return estado
