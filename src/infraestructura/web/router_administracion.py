from collections.abc import Callable

from fastapi import APIRouter, HTTPException

from src.application.dto.evento_salida import EventoSalida
from src.application.registrar_editar_evento import RegistrarEditarEvento
from src.infraestructura.web.evento_respuesta import EventoRespuesta
from src.infraestructura.web.evento_solicitud import EventoSolicitud


class RouterAdministracion:
    """Adaptador de entrada HTTP para la administración de eventos (CU-02).

    El acceso administrativo (CU-01) es una precondición aún no integrada: estas
    rutas solo deben exponerse en un entorno de desarrollo.
    """

    def __init__(self, registrar_editar_evento: RegistrarEditarEvento) -> None:
        self._registrar_editar_evento = registrar_editar_evento
        self.router = APIRouter(prefix="/admin/eventos", tags=["administración"])
        self.router.add_api_route("", self.registrar, methods=["POST"], status_code=201)
        self.router.add_api_route("/{id}", self.obtener, methods=["GET"])
        self.router.add_api_route("/{id}", self.editar, methods=["PUT"])

    def registrar(self, solicitud: EventoSolicitud) -> EventoRespuesta:
        return self._ejecutar(
            lambda: self._registrar_editar_evento.registrar(solicitud.a_entrada())
        )

    def obtener(self, id: str) -> EventoRespuesta:
        return self._ejecutar(lambda: self._registrar_editar_evento.obtenerPorId(id))

    def editar(self, id: str, solicitud: EventoSolicitud) -> EventoRespuesta:
        return self._ejecutar(
            lambda: self._registrar_editar_evento.editar(solicitud.a_entrada(id))
        )

    @staticmethod
    def _ejecutar(operacion: Callable[[], EventoSalida]) -> EventoRespuesta:
        """Ejecuta el caso de uso y traduce sus errores a respuestas HTTP."""
        try:
            salida = operacion()
        except LookupError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        except RuntimeError as error:
            raise HTTPException(status_code=503, detail=str(error)) from error
        return EventoRespuesta.desde_salida(salida)
