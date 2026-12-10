# Validación: 004 Publicar evento (CU-04)

Estado: ejecutada por el agente; pendiente de revisión del gerente de calidad y proceso. E05 queda **sin verificar** hasta que existan CU-07 y CU-08.

## Entorno y pasos

- Fecha: 2026-12-09. Código validado: commit `2773a6b` (T-10).
- Python 3.13.17 con las versiones de `requirements.txt`; Node 26.12.0 para manejar el navegador.
- Base de datos: Supabase de desarrollo (PostgreSQL 17.12), por la cadena de sesión (`DIRECT_URL` del `.env`) entregada al servidor como `DATABASE_URL`. No hubo cambios de esquema. Las tablas `eventos` y `localidades` estaban vacías.
- Servidor: `python -m uvicorn src.infraestructura.composicion:app` con `RELOJ_ADAPTADOR=controlable` y `RELOJ_INSTANTE_INICIAL=2026-12-09T15:00:00Z` (09/12/2026 10:00 en Colombia). Para E08 se reinició con cada hora del ejemplo.

Pasos:

1. Cada evento se registró por la API con sus localidades y se publicó con `POST /admin/eventos/{id}/publicar`.
2. La persistencia se comprobó consultando `eventos` y `localidades` por SQL, aparte de la aplicación.
3. Para E04, el estado de cada evento se cambió por SQL.
4. La interfaz se recorrió con Edge sin ventana, controlado por el protocolo DevTools.
5. Al final se borraron los 16 eventos creados por la validación (14 por API y 2 por interfaz) y sus localidades; ambas tablas quedaron con 0 filas.

Los guiones usados son temporales y no se versionan (no se piden pruebas automatizadas). Resultado: 0 comprobaciones fallidas.

## Validación funcional

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU-04-E01 Publicar con una localidad | Cumple | POST `200` con `estado: PUBLICADO`; GET igual. En la fila solo cambió `estado`: "Concierto de fin de año", CONCIERTO, 18/12/2026 19:00, "Auditorio de la Universidad de Caldas". Queda ("Platea", 100, 50000). |
| CU-04-E02 Varias localidades, una gratuita | Cumple | POST `200`; la tabla conserva ("Balcón", 40, 30000), ("General", 200, 0) y ("Platea", 100, 50000). |
| CU-04-E03 Rechazar sin localidades | Cumple, salvo la cartelera | `422` "El evento debe tener al menos una localidad para publicarse."; la fila sigue en `BORRADOR`. "No aparece en la cartelera pública" queda pendiente de CU-07. |
| CU-04-E04 Rechazar fuera de borrador | Cumple | PUBLICADO, CANCELADO, FINALIZADO y ELIMINADO: `422` "Solo se pueden publicar eventos en estado BORRADOR."; estado y localidad sin cambios. |
| CU-04-E05 Habilitar cartelera y reservas | No verificado | El evento queda en `PUBLICADO` (E01). La cartelera (CU-07) y las reservas (CU-08) no existen todavía: no se da por cumplido. |
| CU-04-E06 Congelar localidades y datos | Cumple | Sobre un evento publicado por la API: agregar "Balcón", cambiar "Platea" a 80 y 65000 y eliminarla dan `422` "Solo se pueden gestionar localidades de eventos en estado BORRADOR."; cambiar el nombre da `422` "Solo se pueden editar eventos en estado BORRADOR.". La fila y la localidad no cambian. |
| CU-04-E07 Independencia del núcleo (QA-13) | Cumple | Ver validación arquitectónica: 0 importaciones prohibidas en 16 archivos del núcleo. |
| CU-04-E08 No publicar desde la hora de inicio | Cumple | 18/12 18:59: `200`, `PUBLICADO`. 18/12 19:00, 19:01 y 19/12 10:00: `422` "No se puede publicar un evento desde su hora de inicio.", `BORRADOR`. |

### Otras comprobaciones

| Comprobación | Resultado |
|---|---|
| Publicar un evento inexistente o un id que no es UUID | `404` |
| Base de datos inaccesible | `503` "No fue posible acceder al almacenamiento de eventos." |
| Concurrencia: una transacción con los bloqueos de CU-03 elimina la última localidad mientras se publica | La publicación espera el bloqueo (visible en `pg_stat_activity`) y, al confirmarse la eliminación, responde `422`; el evento queda en `BORRADOR` sin localidades. |
| Concurrencia: una transacción tiene el bloqueo de publicación y llega `DELETE` de la localidad por la API | La eliminación espera y responde `422` "El evento ya no está en estado BORRADOR."; la localidad se conserva. |
| Interfaz | Botón oculto sin evento y tras «Nuevo evento»; visible al registrar y al recuperar; rechazo sin localidades, publicación con estado actualizado, rechazo al repetir y rechazo desde la hora de inicio. Sin excepciones de JavaScript. |

### Sin verificar

- E05 completo y la parte de cartelera de E03: dependen de CU-07 y CU-08.
- La precondición "un organizador tiene acceso al módulo de administración": CU-01 no está integrado.

## Validación arquitectónica

- **Regla de dependencia (QA-13).** Búsqueda ejecutada:

  ```text
  grep -rnE "infraestructura|fastapi|pydantic|supabase|psycopg|qrcode|dotenv|smtplib|mercadopago|wompi|os\.environ|getenv|\.now\(|utcnow|today\(\)" src/domain src/application --include=*.py
  ```

  Resultado: sin coincidencias. El núcleo solo importa módulos de la biblioteca estándar (`abc`, `dataclasses`, `datetime`, `enum`, `typing`, `uuid`, `zoneinfo`) y de `src.domain` y `src.application`.
- **Tiempo.** CU-04 solo obtiene la hora con `self._reloj.ahora()` (`src/application/publicar_evento.py:32`).
- **ADR citados en el plan:**

| ADR | Dónde se ve |
|---|---|
| ADR-001 Clean Architecture | Regla en `src/domain/evento.py:105`, coordinación en `src/application/publicar_evento.py`, SQL en `src/infraestructura/repositorios/` |
| ADR-002 FastAPI | `src/infraestructura/web/router_administracion.py:37` y `:70` |
| ADR-003 HTML + CSS + JavaScript | `src/infraestructura/web/organizador/eventos.html:74` y `eventos.js:62` (desde el rediseño, `evento.html` y `evento.js`; ver la validación de CU-02) |
| ADR-004 Supabase / PostgreSQL | `repositorio_evento_supabase.py:122` |
| ADR-005 Persistencia y concurrencia | `FOR UPDATE` sobre el evento (`repositorio_evento_supabase.py:132`), que se serializa con el `FOR SHARE` de CU-03 (`repositorio_localidad_supabase.py:71` y `:114`) |
| ADR-008 Tiempo como puerto | `publicar_evento.py:32` |
| ADR-009 Configuración y composición | `src/infraestructura/composicion.py:67`, sin variables nuevas |
| ADR-011 Límite por comprador | No aplica: CU-04 no bloquea comprador ni localidad |

- Pasarela y mensajería: CU-04 no las usa.
- Convenciones: una clase por archivo, nombres en español, DTO a la salida del caso de uso (la entrada es solo el identificador, según el plan), sin dependencias nuevas y `.env` sin cambios.

## Observaciones y deuda para `docs/arquitectura.md` §9

Ninguna está registrada en §9.

1. **E05 y la cartelera de E03 quedan por validar** cuando existan CU-07 y CU-08.
2. **Sin control de acceso (CU-01).** Cualquiera que llegue a las rutas `/admin` puede publicar un evento, y no se puede volver a BORRADOR; usar solo en desarrollo.
3. **`RepositorioEvento.guardar` no escribe estados distintos de PUBLICADO.** Publicar cambia solo el estado y la edición solo los datos: CU-05 (cancelar) tendrá que ampliar el puerto o el adaptador.
4. **La vista de desarrollo no lista `Reloj` para Administración**, y CU-04 lo usa (ya anotado en CU-03).
5. **Siguen pendientes las observaciones de CU-03:** tablas abiertas por la API de datos de Supabase (sin RLS), tabla `localidades` sin ADR y mensajes de formato de Pydantic en inglés. No se volvieron a comprobar.
