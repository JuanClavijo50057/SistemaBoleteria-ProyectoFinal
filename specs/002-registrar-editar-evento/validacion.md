# Validación: 002 Registrar y editar evento en borrador (CU-02)

Estado: ejecutada por el agente; pendiente de revisión del gerente de calidad y proceso.

## Entorno y pasos

- Fecha: 2026-12-09. Código validado: commit `802a5db` (T-26).
- Python 3.13.17 con las versiones de `requirements.txt`.
- Base de datos: Supabase de desarrollo (PostgreSQL 17.12), con TLS y por la cadena de sesión (puerto 5432, `DIRECT_URL` del `.env`) entregada al servidor como `DATABASE_URL`.
- La base no tenía tablas: antes de validar se ejecutó `src/infraestructura/repositorios/esquema_eventos.sql`.
- Servidor: `python -m uvicorn src.infraestructura.composicion:app` con `RELOJ_ADAPTADOR=controlable` y `RELOJ_INSTANTE_INICIAL=2026-12-09T15:00:00Z` (09/12/2026 10:00 en Colombia).

Pasos:

1. Cada ejemplo se envió por HTTP a `/admin/eventos`.
2. La persistencia se comprobó consultando la tabla `eventos` por SQL, aparte de la aplicación (conteo de filas y contenido antes y después).
3. Para E04, cada evento se registró por la API y su estado se cambió por SQL.
4. La interfaz se recorrió con Edge sin ventana, controlado por el protocolo DevTools.
5. Al final se borraron las 12 filas creadas por la validación; la tabla quedó con 0 filas.

Los guiones usados son temporales y no se versionan (no se piden pruebas automatizadas). Resultado: 0 comprobaciones fallidas.

## Validación funcional

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU-02-E01 Registrar en borrador sin localidades | Cumple | Concierto, Obra de teatro y Conferencia: POST `201`; GET devuelve los cinco datos (18/12/2026, 19:00, "Auditorio de la Universidad de Caldas") y `BORRADOR`; filas persistidas como `CONCIERTO`, `OBRA_TEATRO`, `CONFERENCIA`. 0 localidades: la única tabla es `eventos` y el registro no crea ninguna. |
| CU-02-E02 Editar datos y tipo | Cumple | PUT `200`; GET del mismo id devuelve "Obra de teatro", "Obra de cierre cultural", 2026-12-19, 18:00, "Teatro de la Universidad de Caldas", `BORRADOR`. Filas antes y después: 4 y 4. |
| CU-02-E03 Borrador fuera de la cartelera | **Pendiente (sin verificar)** | La cartelera (CU-07) y las reservas (CU-08) no existen. Solo se comprobó que lo registrado queda en `BORRADOR` (E01). |
| CU-02-E04 No editar fuera de borrador | Cumple | PUBLICADO, CANCELADO, FINALIZADO y ELIMINADO: PUT `422` "Solo se pueden editar eventos en estado BORRADOR."; nombre, tipo y estado de la fila sin cambios. |
| CU-02-E05 Rechazar registro inválido | Cumple | Los 10 ejemplos devuelven `422` y el conteo no cambia (8 → 8). Los datos vacíos se probaron además como campo ausente. Ejemplos: "El tipo de evento debe ser 'Concierto', 'Obra de teatro' o 'Conferencia'."; "El campo 'nombre' es obligatorio y no puede estar vacío."; fecha 2027-02-31 y hora 25:00 rechazadas por formato. |
| CU-02-E06 Independencia del núcleo (QA-13) | Cumple | Ver validación arquitectónica: 0 importaciones prohibidas en 10 archivos del núcleo. |
| CU-02-E07 Límite temporal al registrar | Cumple | 08/12 19:00, 09/12 09:59 y 09/12 10:00: `422` "La fecha y hora de inicio del evento deben ser posteriores al instante actual.", conteo 8 → 8. 09/12 10:01: `201` `BORRADOR`, conteo 8 → 9. |
| CU-02-E08 Rechazar edición con inicio no futuro | Cumple | Los 3 ejemplos: `422`; la fila conserva 18/12/2026 19:00 y `BORRADOR`. |
| CU-02-E09 Rechazar edición inválida | Cumple | Los 10 ejemplos (y los vacíos como campo ausente): `422`; los cinco datos y el estado de la fila quedan intactos. |

### Otras comprobaciones

| Comprobación | Resultado |
|---|---|
| GET de un id inexistente | `404` |
| PUT que incluye `estado: PUBLICADO` | `422`; el estado no cambia |
| Reinicio del servidor y GET del evento editado | Se recuperan los datos guardados |
| `obtenerTodos` y `eliminar` del adaptador contra la base real | Devuelve todas las filas; `eliminar` deja la fila en `ELIMINADO` |
| Escritura con una lectura obsoleta (`estado_esperado=BORRADOR` sobre un evento ya eliminado) | Rechazada sin modificar la fila |
| Interfaz: registrar, editar tipo y nombre, rechazo por fecha vacía y por inicio no futuro, "Nuevo evento", recuperar por id e id inexistente | Mensajes y estado correctos, mismo id al editar, sin excepciones de JavaScript |

## Validación arquitectónica

- **Regla de dependencia (QA-13).** Búsqueda ejecutada:

  ```text
  grep -rnE "infraestructura|fastapi|pydantic|supabase|psycopg|qrcode|dotenv|smtplib|mercadopago|wompi|os\.environ|getenv|\.now\(|utcnow|today\(\)" src/domain src/application --include=*.py
  ```

  Resultado: sin coincidencias. Los únicos módulos importados por el núcleo son de la biblioteca estándar (`abc`, `dataclasses`, `datetime`, `enum`, `typing`, `uuid`, `zoneinfo`) y de `src.domain` y `src.application`.
- **Tiempo.** El núcleo solo obtiene la hora con `self._reloj.ahora()` (`src/application/registrar_editar_evento.py:33` y `:70`).
- **ADR citados en el plan:**

| ADR | Dónde se ve |
|---|---|
| ADR-001 Clean Architecture | Puertos en `src/application/puertos/`; adaptadores en `src/infraestructura/` |
| ADR-002 FastAPI | `src/infraestructura/web/router_administracion.py`; esquemas Pydantic en `evento_solicitud.py` y `evento_respuesta.py` |
| ADR-003 HTML + CSS + JavaScript | `src/infraestructura/web/organizador/` |
| ADR-004 Supabase / PostgreSQL | `src/infraestructura/repositorios/repositorio_evento_supabase.py` y `esquema_eventos.sql` |
| ADR-005 Persistencia y concurrencia | UPDATE condicionado `WHERE id = %s AND estado = %s` (`repositorio_evento_supabase.py:106`), con reversión si no modifica una fila |
| ADR-008 Tiempo como puerto | `puertos/reloj.py`, `relojes/reloj_sistema.py`, `relojes/reloj_controlable.py` |
| ADR-009 Configuración y composición | `src/infraestructura/composicion.py` lee `.env`, valida y selecciona el reloj |

- Pasarela y mensajería: CU-02 no las usa.
- Convenciones: una clase por archivo, nombres en español, DTO en la entrada y salida del caso de uso, esquemas HTTP solo en infraestructura y `.env` sin versionar.

## Rediseño de la interfaz (CU-02-E10 a E12)

- Fecha: 2026-12-09. Código validado: cambios sobre `1560f92`; el listado (T-28) se confirmó en la rama `feat/cu-02-registrar-editar-evento` y las pantallas (T-29 a T-31) en la rama `frontend`.
- **Sin Supabase:** se montó `RouterAdministracion` y la carpeta `organizador/` con repositorios en memoria y `RelojControlable` en 09/12/2026 10:00. La interfaz se recorrió con Edge sin ventana (protocolo DevTools). Los guiones son temporales y no se versionan.

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU-02-E10 Consultar todos los eventos | Cumple en memoria; **pendiente contra Supabase** | La lista muestra tipo, nombre, fecha, hora, lugar y estado, ordenada por fecha; un evento ELIMINADO sembrado no aparece. |
| CU-02-E11 Filtrar por estado | Cumple | Todos: 2; Borrador y Publicado: 1 cada uno; Cancelado y Finalizado: "No hay eventos en estado …". El filtro se conserva en la URL. |
| CU-02-E12 Abrir desde la lista | Cumple | BORRADOR: "Editar", formulario habilitado. PUBLICADO: "Ver", campos deshabilitados, sin botones de guardar, localidades ni publicar. |

Con la pantalla nueva se repitió: crear con fecha y hora vacías (rechazado), crear, publicar sin localidades (rechazado), agregar, nombre repetido y aforo decimal (rechazados), modificar, eliminar, publicar e id inexistente. Sin excepciones de JavaScript y sin desborde horizontal a 390 px. Las demás evidencias de interfaz de este archivo y las de CU-03 y CU-04 corresponden a las pantallas anteriores.

QA-13: la búsqueda de la validación arquitectónica, repetida sobre `src/domain` y `src/application`, no tiene coincidencias.

## Observaciones y deuda para `docs/arquitectura.md` §9

Ninguna está registrada todavía en §9.

1. **La tabla `eventos` está abierta por la API de datos de Supabase.** No tiene RLS y los roles `anon` y `authenticated` tienen todos los permisos (incluidos UPDATE, DELETE y TRUNCATE). Quien tenga la clave anónima del proyecto puede modificarla sin pasar por la aplicación ni por sus reglas. Conviene resolverlo antes de usar datos reales (por ejemplo, activar RLS sin políticas).
2. **Sin control de acceso (CU-01).** Las rutas `/admin` son públicas; usar solo en desarrollo.
3. **E03 sin integrar** hasta disponer de CU-07 y CU-08.
4. **Configuración local:** `DATABASE_URL` del `.env` trae `?pgbouncer=true`, que psycopg no admite; con ese valor toda operación responde `503`. Usar la cadena de sesión (puerto 5432), como indica el plan.
5. **Mensajes de formato parcialmente en inglés** ("Field required", "Input should be…"), generados por Pydantic; indican el campo afectado.
6. **`RelojControlable` solo se fija al arrancar** desde `.env`; cambiar la hora exige reiniciar (no hay ruta pública, según el plan).
7. **Evento–Localidad:** la vista lógica indica `1..*` y el `spec.md` admite borradores sin localidades (discrepancia ya declarada en el plan).
