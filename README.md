# Sistema de boletería para los eventos culturales de la universidad

Proyecto final de Arquitectura de Soluciones de Software (Universidad de Caldas).
Autores: Juan Felipe Clavijo y Alan Nayib Soto.

Clean Architecture con Python y FastAPI, interfaz en HTML, CSS y JavaScript, y
PostgreSQL en Supabase. La arquitectura está en [docs/arquitectura.md](docs/arquitectura.md).

## Estado

| Funciona | Pendiente |
|---|---|
| Registrar y editar eventos en borrador (CU-02) | Toda la parte del comprador: cartelera, reserva, tarifa, pago y boletas |
| Gestionar localidades (CU-03) | Pasarelas de pago, mensajería y SIA |
| Publicar eventos (CU-04) | Cancelar eventos y acceso del organizador |
| Vencer reservas cumplidas (CU-15) | Script de datos de demostración |

**El módulo de administración no tiene control de acceso: úsalo solo en desarrollo.**

## Requisitos

- Python 3.13
- Una base de datos PostgreSQL (el proyecto usa [Supabase](https://supabase.com))
- Git

## Instalación

Desde la raíz del repositorio, en Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

En Linux o macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Configuración

Edita `.env`. No se versiona.

| Variable | Uso |
|---|---|
| `DATABASE_URL` | Obligatoria. Cadena de conexión PostgreSQL con TLS (`sslmode=require`). En Supabase, usa la conexión directa o el Session Pooler (puerto 5432), sin `?pgbouncer=true`. |
| `RELOJ_ADAPTADOR` | `sistema` (predeterminado) o `controlable`. |
| `RELOJ_INSTANTE_INICIAL` | Obligatoria con el reloj controlable. Instante ISO 8601 con zona horaria; `2026-12-09T15:00:00Z` son las 10:00 en Colombia. |
| `EXPIRACION_INTERVALO_SEGUNDOS` | Cada cuánto se vencen las reservas. Predeterminado: 60. |

El reloj controlable se fija al arrancar: para cambiar la hora, edita `.env` y reinicia.

## Base de datos

Ejecuta estos scripts en este orden, por ejemplo en el editor SQL de Supabase.
No borran datos existentes.

1. `src/infraestructura/repositorios/esquema_eventos.sql`
2. `src/infraestructura/repositorios/esquema_localidades.sql`
3. `src/infraestructura/repositorios/esquema_reservas.sql`

## Ejecución

```bash
python -m uvicorn src.infraestructura.composicion:app --reload
```

- Interfaz del organizador: <http://127.0.0.1:8000/organizador/eventos.html>
- Documentación de la API: <http://127.0.0.1:8000/docs>

## Estructura

```text
src/domain/           Entidades y reglas de negocio
src/application/      Casos de uso y puertos
src/infraestructura/  Web, repositorios, relojes, tarea periódica y composición
specs/                Una carpeta por caso de uso (spec, plan, tareas y validación)
docs/                 Visión, drivers, ADR, vistas y arquitectura
```

La validación se registra escenario por escenario en el `validacion.md` de cada caso de uso.
