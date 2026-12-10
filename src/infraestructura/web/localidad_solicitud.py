from pydantic import BaseModel, ConfigDict, StrictInt

from src.application.dto.localidad_entrada import LocalidadEntrada


class LocalidadSolicitud(BaseModel):
    """Esquema HTTP de entrada para agregar o modificar una localidad."""

    model_config = ConfigDict(extra="forbid")

    nombre: str
    aforo: StrictInt
    precio: StrictInt

    def a_entrada(self, eventoId: str, id: str | None = None) -> LocalidadEntrada:
        """Traduce la solicitud HTTP al DTO de entrada del caso de uso."""
        return LocalidadEntrada(
            eventoId=eventoId,
            nombre=self.nombre,
            aforo=self.aforo,
            precio=self.precio,
            id=id,
        )
