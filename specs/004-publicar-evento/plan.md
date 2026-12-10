# Plan: 004 Publicar evento (CU-04)

**Estado:** listo para revisión del gerente de desarrollo. Entrada: `spec.md` (CU-04-E01 a CU-04-E08), `AGENTS.md`, `docs/arquitectura.md`, ADR y vistas citados.

## Decisiones que aplican

| Fuente | Qué exige en CU-04 |
|---|---|
| ADR-001; RT-01, QA-13 | La regla de publicación vive en `domain`, la coordinación en `application` y SQL y HTTP fuera del núcleo. |
| ADR-002 | `RouterAdministracion` traduce HTTP a `PublicarEvento`. |
| ADR-003 | La pantalla del organizador solo pide publicar y muestra el resultado. |
| ADR-004; RT-03 | El estado se guarda por `RepositorioEvento` en Supabase / PostgreSQL. |
| ADR-005, ADR-011 | Transacción y bloqueo solo en el adaptador. CU-04 no aparta cupo ni bloquea comprador ni localidad. |
| ADR-008; RT-04 | `PublicarEvento` obtiene `ahora` de `Reloj`; el dominio usa `ventaCerrada(ahora)`. |
| ADR-009 | El Composition Root construye e inyecta; no hay selectores nuevos. |
| Vista lógica (`01-logica.md`) | `EstadoEvento`: solo BORRADOR pasa a PUBLICADO. |
| Vista de desarrollo (`03-desarrollo.md`) | `PublicarEvento`, `RepositorioEvento`, `RepositorioLocalidad`, `Reloj`, `RouterAdministracion`. |

### Precisiones técnicas

- **Transición:** `Evento.publicar(cantidadLocalidades, ahora)` exige, en este orden: BORRADOR, antes de la hora de inicio y al menos una localidad. Si algo falla, el estado no cambia.
- **Puerto:** no se agregan métodos. Se usa `guardar(evento, estado_esperado=BORRADOR)`; cuando el evento llega PUBLICADO, el adaptador cambia **solo** el estado.
- **Concurrencia con CU-03:** en una transacción, el adaptador bloquea la fila del evento (`FOR UPDATE`), comprueba que siga en BORRADOR y que exista alguna localidad, y actualiza el estado. El `FOR SHARE` que ya usa CU-03 se serializa con este bloqueo: no puede quedar publicado un evento sin localidades ni cambiar una localidad después de publicar.
- **Concurrencia con CU-02:** al escribir solo el estado, publicar no sobrescribe datos editados entre la lectura y el guardado.
- **Hora:** se evalúa al atender la solicitud, con `Reloj.ahora()`, como en CU-03.

## Componentes

### Dominio (`src/domain/`)

| Ruta | Cambio |
|---|---|
| `src/domain/evento.py` | Se agrega `publicar(cantidadLocalidades, ahora)`. Reutiliza `estaEnBorrador()` y `ventaCerrada(ahora)`. |

### Aplicación (`src/application/`)

| Ruta | Cambio |
|---|---|
| `src/application/publicar_evento.py` | Nuevo `PublicarEvento.publicar(id) -> EventoSalida`. Usa `RepositorioEvento`, `RepositorioLocalidad` y `Reloj`. |
| `src/application/dto/evento_salida.py` | Se agrega `EventoSalida.desde_evento(evento)` con los nombres de tipo, para no duplicarlos en CU-02 y CU-04. |
| `src/application/registrar_editar_evento.py` | Usa `desde_evento`; su comportamiento no cambia. |
| `src/application/puertos/repositorio_evento.py` | Misma firma; el contrato de `guardar` documenta la publicación atómica. |

La entrada es solo el identificador, como en `obtenerPorId` de CU-02. La vista de desarrollo no lista `Reloj` para Administración; CU-04 lo necesita por E08, igual que CU-02 y CU-03.

### Infraestructura (`src/infraestructura/`)

| Ruta | Cambio |
|---|---|
| `src/infraestructura/repositorios/repositorio_evento_supabase.py` | `guardar` atiende la publicación según las precisiones. Estado cambiado o sin localidades: `ValueError`; inexistencia: `LookupError`; fallo de acceso: `RuntimeError`. |
| `src/infraestructura/web/router_administracion.py` | Recibe `PublicarEvento` y expone la ruta; reutiliza `_ejecutar` y `EventoRespuesta`. |
| `src/infraestructura/composicion.py` | Construye `PublicarEvento` con los repositorios y el reloj existentes. |
| `src/infraestructura/web/organizador/evento.html`, `evento.js` | Botón «Publicar». |

No hay tablas nuevas ni cambios de esquema: `eventos.estado` ya admite PUBLICADO.

## Casos de uso que reutiliza

Ninguno: la vista de usos no establece que CU-04 invoque a otro. CU-01 (acceso) es una precondición aún no integrada; el evento y sus localidades vienen de CU-02 y CU-03.

## Flujo

CU-04 no es primario según `drivers.md` §4; se describe con pasos numerados.

### Publicar (E01, E02)

1. El organizador pulsa «Publicar»; la pantalla envía `POST /admin/eventos/{id}/publicar`.
2. `RouterAdministracion` llama a `PublicarEvento.publicar(id)`.
3. Se busca el evento en `RepositorioEvento`; si no existe, `LookupError` (404).
4. Se obtienen sus localidades con `RepositorioLocalidad.obtenerTodos(eventoId=...)`.
5. `evento.publicar(len(localidades), reloj.ahora())`.
6. `RepositorioEvento.guardar(evento, estado_esperado=BORRADOR)`, atómico en el adaptador.
7. Se responde 200 con el evento en PUBLICADO; tipo, nombre, fecha, hora, lugar y localidades no se escriben.

### Rechazos (422; el estado no cambia)

| Escenario | Paso que rechaza |
|---|---|
| E03, sin localidades | 5 (y 6 si se eliminaron entre tanto) |
| E04, estado distinto de BORRADOR | 5 (y 6 si cambió entre tanto) |
| E08, desde la hora de inicio | 5: a las 18:59 se acepta; desde las 19:00 no |

### Congelamiento (E06)

Sin cambios: `GestionarLocalidades` ya rechaza agregar, modificar y eliminar fuera de BORRADOR, y `RegistrarEditarEvento` ya rechaza editar.

### Cartelera y reservas (E05)

CU-04 deja el evento en PUBLICADO. La cartelera y las reservas se comprueban al construir CU-07 y CU-08.

### Independencia del núcleo (E07, QA-13)

En la revisión del cambio, ningún archivo de `src/domain/` ni de `src/application/` importa infraestructura, FastAPI, Pydantic o psycopg, ni lee el entorno o la hora del sistema.

## Configuración

Sin variables nuevas: usa `DATABASE_URL`, `RELOJ_ADAPTADOR` y `RELOJ_INSTANTE_INICIAL`. Para cada hora de E08 se reinicia el servidor con otro instante inicial.

## Interfaz web

En `evento.html`, un bloque «Publicar» debajo de las localidades, visible con un evento en BORRADOR. Pide confirmación y se deshabilita mientras haya cambios del evento sin guardar. No decide reglas: el servidor rechaza y la pantalla muestra su mensaje. Si se publica, actualiza el estado mostrado y la pantalla queda de solo lectura.

| Método | Ruta | Respuesta correcta |
|---|---|---|
| POST | `/admin/eventos/{id}/publicar` | 200 |

Errores como en CU-02: 404, 422 y 503.

## Fuera de alcance

- Cartelera, cupo y reservas (CU-07, CU-08); cancelación (CU-05); paso a FINALIZADO.
- Despublicar o volver a BORRADOR.
- Autenticación del organizador (CU-01): las rutas solo se exponen en desarrollo.
- Código, `tasks.md`, `validacion.md` y cambios en ADR o vistas.
