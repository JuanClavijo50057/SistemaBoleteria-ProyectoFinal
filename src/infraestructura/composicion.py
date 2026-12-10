"""Composition Root: único lugar que lee la configuración e inyecta los adaptadores.

Arranque desde la raíz: python -m uvicorn src.infraestructura.composicion:app
"""

import os
from datetime import datetime
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.application.gestionar_localidades import GestionarLocalidades
from src.application.publicar_evento import PublicarEvento
from src.application.puertos.reloj import Reloj
from src.application.registrar_editar_evento import RegistrarEditarEvento
from src.infraestructura.relojes.reloj_controlable import RelojControlable
from src.infraestructura.relojes.reloj_sistema import RelojSistema
from src.infraestructura.repositorios.repositorio_evento_supabase import RepositorioEventoSupabase
from src.infraestructura.repositorios.repositorio_localidad_supabase import (
    RepositorioLocalidadSupabase,
)
from src.infraestructura.web.router_administracion import RouterAdministracion

_RAIZ_PROYECTO = Path(__file__).resolve().parents[2]
_DIRECTORIO_ORGANIZADOR = Path(__file__).resolve().parent / "web" / "organizador"


def _leer_obligatoria(variable: str) -> str:
    valor = os.environ.get(variable, "").strip()
    if not valor:
        raise RuntimeError(f"Falta la variable de configuración {variable}. Revise .env.example.")
    return valor


def _crear_reloj() -> Reloj:
    adaptador = os.environ.get("RELOJ_ADAPTADOR", "").strip() or "sistema"
    if adaptador == "sistema":
        return RelojSistema()
    if adaptador != "controlable":
        raise RuntimeError("RELOJ_ADAPTADOR debe ser 'sistema' o 'controlable'.")

    valor = _leer_obligatoria("RELOJ_INSTANTE_INICIAL")
    try:
        return RelojControlable(datetime.fromisoformat(valor))
    except ValueError as error:
        raise RuntimeError(
            "RELOJ_INSTANTE_INICIAL debe ser un instante ISO 8601 con zona horaria."
        ) from error


def crear_app() -> FastAPI:
    """Lee y valida la configuración, construye CU-02 a CU-04 y expone la aplicación web."""
    load_dotenv(_RAIZ_PROYECTO / ".env", override=False)
    url_base_datos = _leer_obligatoria("DATABASE_URL")

    def conectar() -> psycopg.Connection:
        return psycopg.connect(url_base_datos, connect_timeout=10)

    reloj = _crear_reloj()
    repositorio_evento = RepositorioEventoSupabase(conectar)
    repositorio_localidad = RepositorioLocalidadSupabase(conectar)
    registrar_editar_evento = RegistrarEditarEvento(repositorio_evento, reloj)
    gestionar_localidades = GestionarLocalidades(repositorio_evento, repositorio_localidad, reloj)
    publicar_evento = PublicarEvento(repositorio_evento, repositorio_localidad, reloj)

    app = FastAPI(title="Sistema de Boletería")
    router_administracion = RouterAdministracion(
        registrar_editar_evento, gestionar_localidades, publicar_evento
    )
    app.include_router(router_administracion.router)
    app.mount(
        "/organizador",
        StaticFiles(directory=_DIRECTORIO_ORGANIZADOR, check_dir=False),
        name="organizador",
    )
    return app


app = crear_app()
