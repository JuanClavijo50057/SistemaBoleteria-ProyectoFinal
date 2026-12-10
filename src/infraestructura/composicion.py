"""Composition Root: único lugar que lee la configuración e inyecta los adaptadores.

Arranque desde la raíz: python -m uvicorn src.infraestructura.composicion:app
"""

import os
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.application.expirar_reservas import ExpirarReservas
from src.application.gestionar_localidades import GestionarLocalidades
from src.application.pagar_reserva import PagarReserva
from src.application.publicar_evento import PublicarEvento
from src.application.puertos.pasarela_pago import PasarelaPago
from src.application.puertos.reloj import Reloj
from src.application.registrar_editar_evento import RegistrarEditarEvento
from src.domain.estado_pago import EstadoPago
from src.domain.reserva import Reserva
from src.infraestructura.pasarelas.adaptador_mercado_pago import AdaptadorMercadoPago
from src.infraestructura.pasarelas.adaptador_wompi import AdaptadorWompi
from src.infraestructura.relojes.reloj_controlable import RelojControlable
from src.infraestructura.relojes.reloj_sistema import RelojSistema
from src.infraestructura.repositorios.repositorio_evento_supabase import RepositorioEventoSupabase
from src.infraestructura.repositorios.repositorio_localidad_supabase import (
    RepositorioLocalidadSupabase,
)
from src.infraestructura.repositorios.repositorio_pago_supabase import RepositorioPagoSupabase
from src.infraestructura.repositorios.repositorio_reserva_supabase import RepositorioReservaSupabase
from src.infraestructura.tareas.tarea_expiracion import TareaExpiracion
from src.infraestructura.web.router_administracion import RouterAdministracion
from src.infraestructura.web.router_comprador import RouterComprador

_RAIZ_PROYECTO = Path(__file__).resolve().parents[2]
_DIRECTORIO_ORGANIZADOR = Path(__file__).resolve().parent / "web" / "organizador"
_DIRECTORIO_COMPRADOR = Path(__file__).resolve().parent / "web" / "comprador"
_INTERVALO_EXPIRACION_PREDETERMINADO = 60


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


def _leer_intervalo_expiracion() -> int:
    valor = os.environ.get("EXPIRACION_INTERVALO_SEGUNDOS", "").strip()
    if not valor:
        return _INTERVALO_EXPIRACION_PREDETERMINADO

    mensaje = (
        f"El intervalo de expiración '{valor}' no es válido: EXPIRACION_INTERVALO_SEGUNDOS "
        "debe ser un número entero de segundos mayor o igual que 1."
    )
    try:
        intervalo = int(valor)
    except ValueError as error:
        raise RuntimeError(mensaje) from error
    if intervalo < 1:
        raise RuntimeError(mensaje)
    return intervalo


def _crear_pasarela_pago() -> tuple[PasarelaPago, str]:
    """Resuelve y valida la pasarela simulada solicitada en la configuración."""
    adaptador = os.environ.get("PASARELA_ADAPTADOR", "mercado_pago").strip() or "mercado_pago"
    modo = os.environ.get("PASARELA_MODO", "simulado").strip() or "simulado"
    resultado_texto = (
        os.environ.get("PASARELA_RESULTADO_SIMULADO", "APROBADO").strip() or "APROBADO"
    )
    if modo != "simulado":
        raise RuntimeError("PASARELA_MODO debe ser 'simulado'; no hay cobros reales habilitados.")
    try:
        resultado = EstadoPago(resultado_texto)
    except ValueError as error:
        raise RuntimeError(
            "PASARELA_RESULTADO_SIMULADO debe ser APROBADO, RECHAZADO o PENDIENTE."
        ) from error
    if resultado == EstadoPago.REEMBOLSADO:
        raise RuntimeError(
            "PASARELA_RESULTADO_SIMULADO debe ser APROBADO, RECHAZADO o PENDIENTE."
        )
    if adaptador == "mercado_pago":
        return AdaptadorMercadoPago(resultado), adaptador
    if adaptador == "wompi":
        return AdaptadorWompi(resultado), adaptador
    raise RuntimeError("PASARELA_ADAPTADOR debe ser 'mercado_pago' o 'wompi'.")


def crear_app(
    emitir_boletas: Callable[[Reserva], object] | None = None,
) -> FastAPI:
    """Construye la aplicación y activa CU-10 solo cuando recibe el CU-12 real."""
    load_dotenv(_RAIZ_PROYECTO / ".env", override=False)
    url_base_datos = _leer_obligatoria("DATABASE_URL")

    def conectar() -> psycopg.Connection:
        return psycopg.connect(url_base_datos, connect_timeout=10)

    reloj = _crear_reloj()
    intervalo_expiracion = _leer_intervalo_expiracion()
    repositorio_evento = RepositorioEventoSupabase(conectar)
    repositorio_localidad = RepositorioLocalidadSupabase(conectar)
    registrar_editar_evento = RegistrarEditarEvento(repositorio_evento, reloj)
    gestionar_localidades = GestionarLocalidades(repositorio_evento, repositorio_localidad, reloj)
    publicar_evento = PublicarEvento(repositorio_evento, repositorio_localidad, reloj)
    repositorio_reserva = RepositorioReservaSupabase(conectar)
    expirar_reservas = ExpirarReservas(repositorio_reserva, reloj)
    tarea_expiracion = TareaExpiracion(expirar_reservas, intervalo_expiracion)
    pasarela_pago, nombre_pasarela = _crear_pasarela_pago()
    repositorio_pago = RepositorioPagoSupabase(conectar)
    pagar_reserva = PagarReserva(
        repositorio_reserva=repositorio_reserva,
        repositorio_evento=repositorio_evento,
        repositorio_pago=repositorio_pago,
        pasarela_pago=pasarela_pago,
        reloj=reloj,
        expirar_reservas=expirar_reservas,
        proveedor_pasarela=nombre_pasarela,
        emitir_boletas=emitir_boletas,
    )

    @asynccontextmanager
    async def ciclo_de_vida(_: FastAPI) -> AsyncIterator[None]:
        tarea_expiracion.iniciar()
        try:
            yield
        finally:
            tarea_expiracion.detener()

    app = FastAPI(title="Sistema de Boletería", lifespan=ciclo_de_vida)
    router_administracion = RouterAdministracion(
        registrar_editar_evento, gestionar_localidades, publicar_evento
    )
    app.include_router(router_administracion.router)
    app.state.pagar_reserva = pagar_reserva
    if emitir_boletas is not None:
        app.include_router(RouterComprador(pagar_reserva).router)
        app.mount(
            "/comprador",
            StaticFiles(directory=_DIRECTORIO_COMPRADOR, check_dir=False),
            name="comprador",
        )
    app.mount(
        "/organizador",
        StaticFiles(directory=_DIRECTORIO_ORGANIZADOR, check_dir=False),
        name="organizador",
    )
    return app


app = crear_app()
