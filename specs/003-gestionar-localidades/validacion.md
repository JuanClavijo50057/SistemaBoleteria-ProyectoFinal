# Validación: 003 Gestionar localidades del evento en borrador (CU-03)

Estado: ejecutada por el agente; pendiente de revisión del gerente de calidad y proceso.

## Entorno y pasos

- Fecha: 2026-12-09. Código validado: commit `f3abf13` (T-18).
- Python 3.13.17 con las versiones de `requirements.txt`; Node 26.12.0 para manejar el navegador.
- Base de datos: Supabase de desarrollo (PostgreSQL 17.12), por la cadena de sesión (`DIRECT_URL` del `.env`) entregada al servidor como `DATABASE_URL`.
- Antes de validar se ejecutó `src/infraestructura/repositorios/esquema_localidades.sql` (T-07). Las tablas `eventos` y `localidades` estaban vacías.
- Servidor: `python -m uvicorn src.infraestructura.composicion:app` con `RELOJ_ADAPTADOR=controlable` y `RELOJ_INSTANTE_INICIAL=2026-12-09T15:00:00Z` (09/12/2026 10:00 en Colombia). Para E11 se reinició con cada hora del ejemplo.

Pasos:

1. Cada ejemplo se envió por HTTP a `/admin/eventos/{id}/localidades`.
2. La persistencia se comprobó consultando la tabla `localidades` por SQL, aparte de la aplicación.
3. Para E05, cada evento se registró por la API con su localidad y su estado se cambió por SQL.
4. La interfaz se recorrió con Edge sin ventana, controlado por el protocolo DevTools.
5. Al final se borraron los 23 eventos creados por la validación y sus localidades; ambas tablas quedaron con 0 filas.

Los guiones usados son temporales y no se versionan (no se piden pruebas automatizadas). Resultado: 0 comprobaciones fallidas.

## Validación funcional

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU-03-E01 Agregar una localidad | Cumple | POST `201`; GET devuelve "Platea", 100, 50000; la fila coincide; el evento sigue en `BORRADOR`. |
| CU-03-E02 Agregar varias localidades | Cumple | POST de "Balcón" `201`; la tabla tiene ("Balcón", 40, 30000) y ("Platea", 100, 50000) sin cambios. |
| CU-03-E03 Modificar una localidad | Cumple | PUT `200`; GET del mismo id devuelve "Platea preferencial", 80, 65000; 1 localidad; `BORRADOR`. |
| CU-03-E04 Eliminar una localidad | Cumple | Con dos: DELETE `204`, queda ("Balcón", 40, 30000). Con una: `204`, 0 localidades. `BORRADOR` en ambos. |
| CU-03-E05 No gestionar fuera de borrador | Cumple | PUBLICADO, CANCELADO, FINALIZADO y ELIMINADO: alta, modificación y eliminación `422` "Solo se pueden gestionar localidades de eventos en estado BORRADOR."; localidad y estado sin cambios. |
| CU-03-E06 Rechazar alta inválida | Cumple | Los 11 ejemplos y los 3 datos ausentes: `422`; 0 localidades. Ejemplos: "El campo 'nombre' es obligatorio y no puede estar vacío."; "El campo 'aforo' debe ser un número entero mayor o igual que 1."; "precio: Input should be a valid integer". |
| CU-03-E07 Rechazar modificación inválida | Cumple | Los 9 ejemplos y los 3 datos ausentes: `422`; la fila conserva ("Platea", 100, 50000) y el evento `BORRADOR`. |
| CU-03-E08 Independencia del núcleo (QA-13) | Cumple | Ver validación arquitectónica: 0 importaciones prohibidas en 15 archivos del núcleo. |
| CU-03-E09 Rechazar nombres repetidos | Cumple | Alta de "Platea", "platea" y "  Platea  " y cambio de "Balcón" a "PLATEA": `422` "Ya existe una localidad con ese nombre en el evento."; 2 localidades intactas. Cambiar el aforo de "Platea" a 80 con su propio nombre: `200`, queda ("Platea", 80, 50000). |
| CU-03-E10 Valores límite | Cumple | (1, 50000), (100, 0), (100000, 50000) y (100, 5000000): `201`; GET y la fila devuelven los mismos valores. |
| CU-03-E11 No gestionar desde la hora de inicio | Cumple | 18/12 18:59: `201`, `200` y `204`; queda solo ("Balcón", 40, 30000). 18/12 19:00, 19:01 y 19/12 10:00: tres `422` "No se pueden gestionar localidades desde la hora de inicio del evento."; queda solo ("Platea", 100, 50000). `BORRADOR` en los cuatro. |

### Otras comprobaciones

| Comprobación | Resultado |
|---|---|
| Evento o localidad inexistente, e id que no es UUID | `404` |
| Modificar o eliminar una localidad a través de otro evento | `404`; no cambia nada |
| POST con un campo adicional (`cupo`) | `422` |
| Aforo `2**63` (no cabe en `BIGINT`) | `422` "El aforo o el precio superan el máximo que se puede almacenar." |
| Índice único: guardar "PLATEA" directamente por el adaptador, sin pasar por el caso de uso | Rechazado |
| Escritura del adaptador sobre un evento que ya no está en BORRADOR | Rechazada sin modificar la fila |
| Base de datos inaccesible | `503` |
| Interfaz: enlace desde eventos (al recuperar y al registrar), agregar, modificar, eliminar, 9 datos inválidos, valores límite, sin `?evento` y evento inexistente | Mensajes y lista correctos, sin excepciones de JavaScript |

### Sin verificar

- La precondición "un organizador tiene acceso al módulo de administración": CU-01 no está integrado.
- La concurrencia real entre una escritura y la publicación del evento (`FOR SHARE`): CU-04 no existe. Solo se comprobó, en secuencia, que el adaptador rechaza un estado distinto de BORRADOR.

## Validación arquitectónica

- **Regla de dependencia (QA-13).** Búsqueda ejecutada:

  ```text
  grep -rnE "infraestructura|fastapi|pydantic|supabase|psycopg|qrcode|dotenv|smtplib|mercadopago|wompi|os\.environ|getenv|\.now\(|utcnow|today\(\)" src/domain src/application --include=*.py
  ```

  Resultado: sin coincidencias. El núcleo solo importa módulos de la biblioteca estándar (`abc`, `dataclasses`, `datetime`, `enum`, `typing`, `uuid`, `zoneinfo`) y de `src.domain` y `src.application`.
- **Tiempo.** CU-03 solo obtiene la hora con `self._reloj.ahora()` (`src/application/gestionar_localidades.py:90`).
- **ADR citados en el plan:**

| ADR | Dónde se ve |
|---|---|
| ADR-001 Clean Architecture | Puerto `src/application/puertos/repositorio_localidad.py`; adaptador en `src/infraestructura/repositorios/` |
| ADR-002 FastAPI | `src/infraestructura/web/router_administracion.py`; esquemas Pydantic en `localidad_solicitud.py:12-13` (`StrictInt`) y `localidad_respuesta.py` |
| ADR-003 HTML + CSS + JavaScript | `src/infraestructura/web/organizador/localidades.html` y `localidades.js` (desde el rediseño, `evento.html` y `evento.js`; ver la validación de CU-02) |
| ADR-004 Supabase / PostgreSQL | `repositorio_localidad_supabase.py` y `esquema_localidades.sql` (índice único en la línea 16) |
| ADR-005 Persistencia y concurrencia | `FOR SHARE` sobre el evento en la misma transacción (`repositorio_localidad_supabase.py:71` y `:114`) |
| ADR-008 Tiempo como puerto | `gestionar_localidades.py:90` |
| ADR-009 Configuración y composición | `src/infraestructura/composicion.py:61-65`, un solo reloj para CU-02 y CU-03 |
| ADR-011 Límite por comprador | No aplica: CU-03 no bloquea comprador ni localidad |

- Pasarela y mensajería: CU-03 no las usa.
- Convenciones: una clase por archivo, nombres en español, DTO en la entrada y salida del caso de uso, esquemas HTTP solo en infraestructura y `.env` sin cambios.

## Observaciones y deuda para `docs/arquitectura.md` §9

Ninguna se registró en §9.

1. **Las tablas `localidades` y `eventos` están abiertas por la API de datos de Supabase.** No tienen RLS y los roles `anon` y `authenticated` tienen todos los permisos (comprobado en `localidades`). Quien tenga la clave anónima del proyecto puede modificarlas sin pasar por la aplicación ni por sus reglas.
2. **Sin control de acceso (CU-01).** Las rutas `/admin` son públicas; usar solo en desarrollo.
3. **La tabla `localidades` se creó sin ADR**, como excepción declarada en el plan.
4. **CU-04 deberá bloquear la fila del evento antes de contar localidades**; si no, podría publicarse un evento mientras se elimina su última localidad.
5. **La vista de desarrollo no lista `Reloj` para Administración**, y CU-03 lo usa.
6. **Mensajes de formato en inglés** ("Input should be a valid integer", "Field required"), generados por Pydantic.
