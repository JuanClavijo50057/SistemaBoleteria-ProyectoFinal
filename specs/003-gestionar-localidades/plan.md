# Plan: 003 Gestionar localidades del evento en borrador (CU-03)

**Estado:** listo para revisión del gerente de desarrollo. Entrada: `spec.md` (CU-03-E01 a CU-03-E11), `AGENTS.md`, `docs/arquitectura.md`, ADR y vistas citados.

## Decisiones que aplican

| Fuente | Qué exige en CU-03 |
|---|---|
| ADR-001; RT-01, QA-13 | Reglas en `domain`, coordinación en `application`, puertos en el núcleo, adaptadores fuera. |
| ADR-002 | `RouterAdministracion` traduce HTTP; Pydantic no entra al núcleo. |
| ADR-003 | Pantalla del organizador en HTML/CSS/JS; no decide reglas. |
| ADR-004; RT-03 | `RepositorioLocalidad` abstrae la persistencia en Supabase / PostgreSQL. |
| ADR-005, ADR-011 | Transacciones y bloqueos solo en el adaptador. CU-03 no aparta cupo ni bloquea comprador ni localidad. |
| ADR-008; RT-04 | `GestionarLocalidades` obtiene `ahora` de `Reloj` y usa `Evento.ventaCerrada(ahora)`. |
| ADR-009 | El Composition Root construye e inyecta; no hay selectores nuevos. |
| Vista lógica (`01-logica.md`) | `Localidad` (id, eventoId, nombre, aforo, precioBoleta); se modifica solo en BORRADOR. |
| Vista de desarrollo (`03-desarrollo.md`) | `GestionarLocalidades`, `RepositorioLocalidad`, `RepositorioEvento`, `RouterAdministracion`, repositorios Supabase. |

### Precisiones técnicas

- **Dinero:** `precioBoleta` es un `int` en COP (S-08); no se crea una clase aparte.
- **Cupo:** no se guarda columna de cupo disponible. `cupoDisponible`, `tieneCupoPara`, `apartarCupo` y `liberarCupo` se implementan con los CU de cartelera y reserva.
- **Nombre:** se guarda sin espacios al inicio ni al final; la repetición se compara con `strip().casefold()` y la respalda un índice único.
- **Concurrencia con la publicación:** cada escritura bloquea la fila del evento (`FOR SHARE`) y comprueba que siga en BORRADOR dentro de la misma transacción. CU-04 deberá bloquear esa fila antes de contar localidades.
- **Hora:** se evalúa al atender la solicitud, con `Reloj.ahora()`.
- **Excepción de proceso:** `prompts/2-planear.md` pide un ADR antes de crear una tabla. Por decisión del equipo, como en CU-02, la tabla `localidades` se define aquí, apoyada en la vista lógica y ADR-004/005. Queda pendiente regularizarlo.
- **Límite técnico:** el spec no fija máximo de aforo ni de precio; `BIGINT` impone uno (unos 9,2 × 10¹⁸) y la pantalla solo envía como número los enteros exactos en JavaScript (hasta 2^53 − 1). Fuera de eso se rechaza con mensaje.

## Componentes

### Dominio (`src/domain/`)

| Ruta | Responsabilidad |
|---|---|
| `src/domain/localidad.py` | `Localidad`. Valida nombre no vacío, aforo entero ≥ 1 y precio entero ≥ 0 (rechaza `bool` y decimales). `editar(...)` valida todo antes de asignar. `tieneNombreEquivalenteA(nombre)`. |

`src/domain/evento.py` se reutiliza sin cambios: `estaEnBorrador()` y `ventaCerrada(ahora)`.

### Aplicación (`src/application/`)

| Ruta | Responsabilidad |
|---|---|
| `src/application/puertos/repositorio_localidad.py` | `RepositorioLocalidad`: `buscarPorId(id)`, `obtenerTodos(*, eventoId=None)`, `guardar(localidad, *, estado_evento_esperado, es_nueva)`, `eliminar(id, *, estado_evento_esperado)`. |
| `src/application/dto/localidad_entrada.py` | eventoId, nombre, aforo, precio e id (solo al modificar). |
| `src/application/dto/localidad_salida.py` | id, eventoId, nombre, aforo, precio. |
| `src/application/gestionar_localidades.py` | `GestionarLocalidades`: `consultar`, `agregar`, `modificar`, `eliminar`. Usa `RepositorioEvento`, `RepositorioLocalidad` y `Reloj`. |

La vista de desarrollo no lista `Reloj` para Administración; CU-03 lo necesita por el spec, igual que CU-02. Es el mismo puerto de ADR-008.

### Infraestructura (`src/infraestructura/`)

| Ruta | Responsabilidad |
|---|---|
| `src/infraestructura/repositorios/repositorio_localidad_supabase.py` | Adaptador de `RepositorioLocalidad` con Psycopg 3 y SQL parametrizado. Traduce nombre repetido, número fuera de rango y estado cambiado a `ValueError`; inexistencia a `LookupError`; fallos de acceso a `RuntimeError`. |
| `src/infraestructura/repositorios/esquema_localidades.sql` | Crea tabla e índice sin borrar datos. |
| `src/infraestructura/web/localidad_solicitud.py` | Esquema HTTP de entrada: `nombre: str`, `aforo: StrictInt`, `precio: StrictInt`, `extra="forbid"`. |
| `src/infraestructura/web/localidad_respuesta.py` | Esquema HTTP de salida. |
| `src/infraestructura/web/router_administracion.py` | Se amplía: recibe también `GestionarLocalidades` y expone las rutas. |
| `src/infraestructura/composicion.py` | Se amplía: un solo reloj compartido por CU-02 y CU-03, repositorio y caso de uso nuevos. |
| `src/infraestructura/web/organizador/localidades.html`, `localidades.js` | Pantalla nueva. |
| `src/infraestructura/web/organizador/eventos.html`, `eventos.js`, `eventos.css` | Enlace a las localidades del evento recuperado y estilos de la lista. |

#### Tabla `localidades`

| Columna | Tipo PostgreSQL | Restricción |
|---|---|---|
| `id` | UUID | PRIMARY KEY (`uuid4` en aplicación) |
| `evento_id` | UUID | NOT NULL, REFERENCES `eventos(id)` |
| `nombre` | TEXT | NOT NULL, no vacío |
| `aforo` | BIGINT | NOT NULL, CHECK ≥ 1 |
| `precio` | BIGINT | NOT NULL, CHECK ≥ 0 |

Índice único `(evento_id, lower(nombre))`.

## Casos de uso que reutiliza

Ninguno: la vista de usos no establece que CU-03 invoque a otro. CU-01 (acceso) es una precondición aún no integrada; el evento viene de CU-02.

## Flujo

CU-03 no es primario según `drivers.md` §4; se describe con pasos numerados.

### Guarda común de agregar, modificar y eliminar

1. `RouterAdministracion` traduce la solicitud y llama a `GestionarLocalidades`.
2. El caso de uso busca el evento en `RepositorioEvento`; si no existe, rechaza (`LookupError`).
3. Rechaza si `not evento.estaEnBorrador()` (E05).
4. Rechaza si `evento.ventaCerrada(reloj.ahora())`, es decir, desde la hora de inicio (E11: 18:59 se acepta; 19:00 en adelante no).

### Agregar (E01, E02, E06, E09, E10)

1. Un aforo o precio ausente, decimal o no numérico se rechaza en el esquema HTTP (E06).
2. Guarda común.
3. Se construye `Localidad`; el dominio valida los datos (E06) y acepta los valores límite (E10).
4. Se obtienen las localidades del evento y se rechaza un nombre equivalente (E09).
5. `guardar(..., estado_evento_esperado=BORRADOR, es_nueva=True)`. No toca las demás localidades (E02) ni el estado del evento (E01).

### Modificar (E03, E07, E09, E10)

1. Validación HTTP y guarda común.
2. Se busca la localidad y se exige que pertenezca al evento de la ruta.
3. Se rechaza un nombre equivalente al de **otra** localidad; conservar el propio se acepta (E09).
4. `localidad.editar(...)`: si algo es inválido no cambia nada (E07).
5. `guardar(..., estado_evento_esperado=BORRADOR, es_nueva=False)` sobre la misma identidad (E03).

### Eliminar (E04, E05, E11)

1. Guarda común.
2. Se busca la localidad del evento y se llama a `eliminar` (borrado físico: en BORRADOR no hay reservas ni boletas). El evento puede quedar sin localidades y las demás conservan sus datos.

### Consultar

Comprueba que el evento exista y devuelve sus localidades; no exige BORRADOR ni consulta la hora.

### Independencia del núcleo (E08, QA-13)

En la revisión del cambio, ningún archivo de `src/domain/` ni de `src/application/` importa infraestructura, FastAPI, Pydantic o psycopg, ni lee el entorno o la hora del sistema.

## Configuración

Sin variables nuevas: usa `DATABASE_URL`, `RELOJ_ADAPTADOR` y `RELOJ_INSTANTE_INICIAL`. Para cada hora de E11 se reinicia el servidor con otro instante inicial.

Antes de validar se ejecuta `esquema_localidades.sql` después de `esquema_eventos.sql`.

## Interfaz web

Pantalla del organizador `localidades.html?evento=<id>`: muestra nombre y estado del evento, la lista de localidades (nombre, aforo, precio en COP), un formulario para agregar o modificar y un botón para eliminar. Aforo y precio son campos de texto con `inputmode="numeric"`: el JS envía número si es un entero exacto y, si no, el texto tal cual, para que lo rechace el servidor. Muestra los mensajes del servidor.

| Método | Ruta | Respuesta correcta |
|---|---|---|
| GET | `/admin/eventos/{id}/localidades` | 200 |
| POST | `/admin/eventos/{id}/localidades` | 201 |
| PUT | `/admin/eventos/{id}/localidades/{localidadId}` | 200 |
| DELETE | `/admin/eventos/{id}/localidades/{localidadId}` | 204 |

Errores como en CU-02: 404, 422 y 503.

## Fuera de alcance

- Publicar el evento y exigir al menos una localidad (CU-04); editar sus datos (CU-02).
- Cupo disponible, ventas, reservas y compra (CU-06 a CU-08 y siguientes).
- Autenticación del organizador (CU-01): las rutas solo se exponen en desarrollo.
- Sillas numeradas y mapas de asientos.
- Código, `tasks.md`, `validacion.md` y cambios en ADR o vistas.
