from collections.abc import Callable
from typing import TypeVar

from fastapi import APIRouter, HTTPException, Response

from src.application.gestionar_localidades import GestionarLocalidades
from src.application.publicar_evento import PublicarEvento
from src.application.registrar_editar_evento import RegistrarEditarEvento
from src.infraestructura.web.evento_respuesta import EventoRespuesta
from src.infraestructura.web.evento_solicitud import EventoSolicitud
from src.infraestructura.web.localidad_respuesta import LocalidadRespuesta
from src.infraestructura.web.localidad_solicitud import LocalidadSolicitud

_Salida = TypeVar("_Salida")


class RouterAdministracion:
    """Adaptador de entrada HTTP para la administración de eventos y localidades (CU-02 a CU-04).

    El acceso administrativo (CU-01) es una precondición aún no integrada: estas
    rutas solo deben exponerse en un entorno de desarrollo.
    """

    def __init__(
        self,
        registrar_editar_evento: RegistrarEditarEvento,
        gestionar_localidades: GestionarLocalidades,
        publicar_evento: PublicarEvento,
    ) -> None:
        self._registrar_editar_evento = registrar_editar_evento
        self._gestionar_localidades = gestionar_localidades
        self._publicar_evento = publicar_evento
        self.router = APIRouter(prefix="/admin/eventos", tags=["administración"])
        self.router.add_api_route("", self.registrar, methods=["POST"], status_code=201)
        self.router.add_api_route("", self.listar, methods=["GET"])
        self.router.add_api_route("/{id}", self.obtener, methods=["GET"])
        self.router.add_api_route("/{id}", self.editar, methods=["PUT"])
        self.router.add_api_route("/{id}/publicar", self.publicar, methods=["POST"])
        self.router.add_api_route(
            "/{id}/localidades", self.consultar_localidades, methods=["GET"]
        )
        self.router.add_api_route(
            "/{id}/localidades", self.agregar_localidad, methods=["POST"], status_code=201
        )
        self.router.add_api_route(
            "/{id}/localidades/{localidadId}", self.modificar_localidad, methods=["PUT"]
        )
        self.router.add_api_route(
            "/{id}/localidades/{localidadId}",
            self.eliminar_localidad,
            methods=["DELETE"],
            status_code=204,
        )

    def registrar(self, solicitud: EventoSolicitud) -> EventoRespuesta:
        salida = self._ejecutar(
            lambda: self._registrar_editar_evento.registrar(solicitud.a_entrada())
        )
        return EventoRespuesta.desde_salida(salida)

    def listar(self) -> list[EventoRespuesta]:
        salidas = self._ejecutar(self._registrar_editar_evento.obtenerTodos)
        return [EventoRespuesta.desde_salida(salida) for salida in salidas]

    def obtener(self, id: str) -> EventoRespuesta:
        salida = self._ejecutar(lambda: self._registrar_editar_evento.obtenerPorId(id))
        return EventoRespuesta.desde_salida(salida)

    def editar(self, id: str, solicitud: EventoSolicitud) -> EventoRespuesta:
        salida = self._ejecutar(
            lambda: self._registrar_editar_evento.editar(solicitud.a_entrada(id))
        )
        return EventoRespuesta.desde_salida(salida)

    def publicar(self, id: str) -> EventoRespuesta:
        salida = self._ejecutar(lambda: self._publicar_evento.publicar(id))
        return EventoRespuesta.desde_salida(salida)

    def consultar_localidades(self, id: str) -> list[LocalidadRespuesta]:
        salidas = self._ejecutar(lambda: self._gestionar_localidades.consultar(id))
        return [LocalidadRespuesta.desde_salida(salida) for salida in salidas]

    def agregar_localidad(self, id: str, solicitud: LocalidadSolicitud) -> LocalidadRespuesta:
        salida = self._ejecutar(
            lambda: self._gestionar_localidades.agregar(solicitud.a_entrada(id))
        )
        return LocalidadRespuesta.desde_salida(salida)

    def modificar_localidad(
        self,
        id: str,
        localidadId: str,
        solicitud: LocalidadSolicitud,
    ) -> LocalidadRespuesta:
        salida = self._ejecutar(
            lambda: self._gestionar_localidades.modificar(solicitud.a_entrada(id, localidadId))
        )
        return LocalidadRespuesta.desde_salida(salida)

    def eliminar_localidad(self, id: str, localidadId: str) -> Response:
        self._ejecutar(lambda: self._gestionar_localidades.eliminar(id, localidadId))
        return Response(status_code=204)

    @staticmethod
    def _ejecutar(operacion: Callable[[], _Salida]) -> _Salida:
        """Ejecuta el caso de uso y traduce sus errores a respuestas HTTP."""
        try:
            return operacion()
        except LookupError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        except RuntimeError as error:
            raise HTTPException(status_code=503, detail=str(error)) from error
