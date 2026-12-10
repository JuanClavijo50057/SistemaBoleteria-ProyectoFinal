# Plan: 002 Registrar y editar evento en borrador (CU-02)

**Estado:** plan técnico consolidado, listo para revisión y aprobación del gerente de desarrollo.
**Alcance del ajuste:** por decisión de planeación del equipo, se concentran las precisiones técnicas de CU-02 en este archivo, sin modificar otros documentos en esta fase.
**Entrada:** `spec.md` aprobado (CU-02-E01 a CU-02-E09), `AGENTS.md`, `docs/arquitectura.md`, ADR y vistas citados a continuación.

## Decisiones que aplican

| Fuente | Aplicación a CU-02 |
|---|---|
| ADR-001 — Clean Architecture; RT-01, QA-13 | Las reglas del evento residen en `domain`; la coordinación del registro y edición, en `application`. Los puertos están en el núcleo; los adaptadores y la composición, fuera. |
| ADR-002 — FastAPI | `RouterAdministracion` traduce solicitudes y respuestas HTTP; Pydantic no entra al núcleo. |
| ADR-003 — HTML + CSS + JavaScript | Formulario web del organizador para registrar, consultar y editar los datos; no decide las reglas del negocio. |
| ADR-004 — Supabase / PostgreSQL; RT-03 | `RepositorioEvento` abstrae la persistencia; el adaptador concreto conserva la identidad y los datos del evento. |
| ADR-005 — Persistencia y concurrencia | Las operaciones de persistencia mantienen la consistencia; el adaptador no debe sobrescribir un evento que haya dejado de estar en BORRADOR entre la lectura y la escritura. No se implementa aquí el bloqueo de cupos. |
| ADR-008 — Tiempo como puerto; RT-04 | `RegistrarEditarEvento` obtiene `ahora` de `Reloj` y lo entrega al dominio. Se compara el inicio con el instante actual; el reloj controlable permite validar los límites sin esperar. |
| ADR-009 — Configuración y composición | Un único Composition Root externo selecciona el reloj, configura el repositorio y los inyecta; `.env` no se versiona. |
| Vista lógica: `docs/vistas/01-logica.md` y `docs/diagramas/01-logica.puml` | `Evento`, `EstadoEvento`, `Concierto`, `ObraTeatro`, `Conferencia`; se conserva el identificador del evento al editar. La multiplicidad de localidades debe ajustarse a la regla aprobada: cero o más en borrador, al menos una para publicar. |
| Vista de desarrollo: `docs/vistas/03-desarrollo.md` y `docs/diagramas/03-desarrollo.puml` | `RegistrarEditarEvento` (CU-02), `RepositorioEvento`, `Reloj`, `RouterAdministracion`, repositorios Supabase, `RelojSistema`, `RelojControlable` y Composition Root. No se añaden componentes arquitectónicos. |
| AGENTS.md; spec.md | DTO de entrada y salida, una clase por archivo, nombres en español; datos obligatorios, tipo válido, inicio estrictamente futuro, edición exclusiva en BORRADOR. |

### Precisiones técnicas adoptadas para CU-02

Para avanzar con el MVP se detallan aquí decisiones de implementación compatibles con ADR-001, ADR-004, ADR-005, ADR-008 y ADR-009. No se cambia el estilo arquitectónico, motor de persistencia, ni catálogo de componentes.

- **Evento y localidades:** se aplica el `spec.md` aprobado: BORRADOR admite cero localidades; CU-04 exigirá al menos una para publicar. La multiplicidad `1..*` de la vista lógica queda como inconsistencia documental conocida, no como requisito aplicable al borrador. CU-02 no modifica ni elimina localidades. La sincronización de las vistas y la visión se aplaza.
- **Acceso a datos:** Psycopg 3 (`psycopg[binary]`) con SQL parametrizado y transacciones explícitas, exclusivamente en infraestructura. Se emplea Supabase como PostgreSQL gestionado, sin ORM ni SDK adicional. El Composition Root proporciona la conexión configurada al adaptador; no comparte una transacción global entre solicitudes.
- **Modelo relacional:** una tabla `eventos` representa las tres clases concretas mediante un discriminador `tipo`. La identidad se genera en aplicación con `uuid.uuid4()` de la biblioteca estándar, se representa como texto en el núcleo y como UUID en PostgreSQL. Un cambio de tipo conserva esa identidad. El adaptador reconstruye la clase concreta según el discriminador.
- **Tiempo:** la fecha y hora del evento se interpretan en `America/Bogota`; los dos relojes entregan instantes conscientes de zona horaria en UTC. El dominio combina la fecha y hora local mediante `datetime` y `zoneinfo`, convierte a UTC y exige `inicio > ahora`. Los ejemplos del spec usan hora colombiana; 09/12/2026 10:00 equivale a 2026-12-09T15:00:00Z. Se declara `tzdata` para disponer de las zonas IANA también en Windows si el sistema no las proporciona. El núcleo no importa `tzdata` ni lee la hora del sistema.
- **Dependencia del reloj:** CU-02 reutiliza el puerto `Reloj` y sus dos adaptadores ya documentados en ADR-008 y en el diagrama de desarrollo. La descripción detallada de esta dependencia en la vista se aplaza; no se introduce otro puerto.

**Excepción de proceso:** `prompts/2-planear.md` exige un ADR previo para librerías, formatos o tablas no decididos. Estas precisiones se consignan en el plan por la decisión de limitar los cambios documentales a este archivo. No equivale a haber actualizado o aprobado nuevos ADR ni elimina la discrepancia de las vistas. El gerente de desarrollo debe revisar esta excepción; queda pendiente regularizar la documentación antes de la entrega si la rúbrica lo exige.

En la revisión previa no se encontró `src/` ni `specs/` versionado en `main`. Las rutas siguientes son propuestas de organización de los componentes existentes y artefactos auxiliares exigidos por AGENTS.md; no describen archivos ya creados. Revisar las ramas de trabajo antes de crear archivos compartidos.

## Componentes

### Dominio (`src/domain/`)

| Ruta propuesta | Elemento de la vista lógica / responsabilidad |
|---|---|
| `src/domain/estado_evento.py` | `EstadoEvento`: BORRADOR, PUBLICADO, CANCELADO, FINALIZADO, ELIMINADO; sin implementar aquí todas las transiciones. |
| `src/domain/evento.py` | `Evento` abstracta: identidad, nombre, fecha, horaInicio, lugar y estado. Validar nombre/lugar no vacíos ni solo espacios, fecha/hora válidas y comienzo estrictamente posterior a `ahora`; validar que solo se edita BORRADOR. Mantener las operaciones de consulta del estado y del inicio de la vista lógica. Nunca consultar el reloj directamente. |
| `src/domain/concierto.py` | `Concierto`: tipo concreto de Evento, mismas reglas. |
| `src/domain/obra_teatro.py` | `ObraTeatro`: tipo concreto de Evento, mismas reglas. |
| `src/domain/conferencia.py` | `Conferencia`: tipo concreto de Evento, mismas reglas. |

No crear una entidad genérica alternativa ni un segundo modelo de evento. La edición de tipo se realiza reconstruyendo la representación concreta con el mismo identificador, manteniendo estado BORRADOR y asociaciones, solo tras validar todos los datos. No borrar y volver a insertar el evento como una nueva identidad.

### Aplicación (`src/application/`)

| Ruta propuesta | Elemento / responsabilidad |
|---|---|
| `src/application/puertos/repositorio_evento.py` | `RepositorioEvento`, operaciones de la vista de desarrollo: `buscarPorId`, `obtenerTodos`, `guardar`, `eliminar`. CU-02 utiliza búsqueda, consulta administrativa y guardado; no expone eliminación. Contrato de guardado: `guardar(evento, *, estado_esperado=None)` inserta un evento nuevo cuando no hay estado esperado; cuando se pasa `EstadoEvento.BORRADOR`, actualiza únicamente el registro existente que conserve ese estado. Si no se modifica ninguna fila, informa conflicto o inexistencia, sin insertar un reemplazo. |
| `src/application/puertos/reloj.py` | `Reloj.ahora()`; puerto compartido, no duplicarlo en CU-15. |
| `src/application/dto/evento_entrada.py` | DTO de entrada con tipo, nombre, fecha, horaInicio y lugar; id cuando corresponde a edición, sin aceptar estado editable por el usuario. |
| `src/application/dto/evento_salida.py` | DTO de salida con id, tipo, nombre, fecha, horaInicio, lugar y estado. |
| `src/application/registrar_editar_evento.py` | `RegistrarEditarEvento` (nombre del diagrama de desarrollo): registra, recupera y edita el mismo evento para la administración. Coordina puertos, selecciona el tipo concreto, entrega el instante actual al dominio y guarda únicamente si todas las reglas se cumplen. No contiene HTTP, SQL ni lecturas del entorno. |

Los DTO son artefactos auxiliares del caso de uso exigidos por AGENTS.md, no nuevos componentes de la arquitectura. No se crea otro CU para consultar los datos de un evento al editarlo.

### Infraestructura (`src/infraestructura/`)

| Ruta propuesta | Componente existente / responsabilidad |
|---|---|
| `src/infraestructura/repositorios/repositorio_evento_supabase.py` | Adaptador de RepositorioEvento dentro de «Repositorios Supabase». Guarda y recupera los datos y tipo concreto; preserva identidad y asociaciones, y rechaza escrituras de edición si el estado persistido dejó de ser BORRADOR. Usa Psycopg 3, consultas parametrizadas y el esquema definido en este plan. |
| `src/infraestructura/relojes/reloj_sistema.py` | `RelojSistema`, implementación del puerto Reloj para operación normal. |
| `src/infraestructura/relojes/reloj_controlable.py` | `RelojControlable`, permite fijar el instante para los escenarios. |
| `src/infraestructura/web/evento_solicitud.py` | Esquema HTTP de entrada de FastAPI/Pydantic, separado de los DTO del núcleo. |
| `src/infraestructura/web/evento_respuesta.py` | Esquema HTTP de salida, separado de los DTO del núcleo. |
| `src/infraestructura/web/router_administracion.py` | `RouterAdministracion`: operaciones de registro, recuperación de datos para editar y guardado de edición; transforma errores de datos o reglas en respuestas comprensibles. No replica la lógica de negocio. |
| `src/infraestructura/composicion.py` | Composition Root único: configura los adaptadores disponibles, construye CU-02 e inyecta dependencias en el router. Se amplía progresivamente con otros CU. |
| `src/infraestructura/web/organizador/eventos.html`, `eventos.js` | Lista de eventos con filtro por estado. |
| `src/infraestructura/web/organizador/evento.html`, `evento.js` | Registro y edición de un evento (también aloja las localidades y la publicación). |
| `src/infraestructura/web/organizador/comun.js` | Llamadas a la API, avisos y formatos compartidos. |
| `src/infraestructura/web/organizador/eventos.css` | Estilos de las pantallas del organizador. |

### Archivos de apoyo y persistencia

| Ruta propuesta | Responsabilidad |
|---|---|
| `src/infraestructura/repositorios/esquema_eventos.sql` | Script SQL inicial, ejecutable en Supabase, para crear la tabla `eventos` con el esquema que se indica abajo. No borra datos existentes. |
| `requirements.txt` | Dependencias de ejecución: `fastapi`, `uvicorn`, `psycopg[binary]`, `python-dotenv` y `tzdata`. Registrar las versiones probadas durante la implementación. |
| `.env.example` | Documentar las variables de configuración sin secretos. |
| `.gitignore` | Excluir `.env`, entorno virtual y cachés de Python. |

Son archivos previstos para la implementación, no archivos creados por este plan. No se introduce otro componente arquitectónico ni un servidor adicional.

#### Esquema mínimo de `eventos`

| Columna | Tipo PostgreSQL | Restricción |
|---|---|---|
| `id` | UUID | PRIMARY KEY |
| `nombre` | TEXT | NOT NULL; no vacío ni compuesto solo de espacios |
| `tipo` | TEXT | NOT NULL; CHECK: CONCIERTO, OBRA_TEATRO, CONFERENCIA |
| `fecha` | DATE | NOT NULL |
| `hora_inicio` | TIME WITHOUT TIME ZONE | NOT NULL; hora civil colombiana, con precisión de minutos en el formulario |
| `lugar` | TEXT | NOT NULL; no vacío ni compuesto solo de espacios |
| `estado` | TEXT | NOT NULL; CHECK: BORRADOR, PUBLICADO, CANCELADO, FINALIZADO, ELIMINADO; valor inicial BORRADOR |

El adaptador guarda los valores de tipo y estado como texto y recupera las clases del dominio. La comprobación temporal es del dominio, no de un CHECK dependiente de la hora del servidor: debe funcionar con el reloj controlable. La creación ejecuta INSERT; la edición ejecuta UPDATE de los cinco datos con `WHERE id = %s AND estado = %s`, usando BORRADOR como estado esperado. Se verifica que se actualice exactamente una fila y se confirma la transacción; en caso contrario se rechaza y no se hace INSERT. No se modifica la clave primaria ni el estado en una edición. Las futuras localidades podrán referenciar `eventos.id`; su esquema se define en CU-03. Las transacciones de reserva y bloqueo de cupos no se implementan aquí.

## Casos de uso que reutiliza

Ninguno. La vista de usos no establece que CU-02 invoque otro caso de uso. Usa `Evento`, `RepositorioEvento` y el puerto `Reloj` existente. CU-01 es una precondición de acceso administrativo, no una llamada desde CU-02. CU-03 y CU-04 usan el evento registrado en posteriores incrementos. CU-07 y CU-08 permiten completar la comprobación observable de E03. No hay llamadas a esos CU desde `RegistrarEditarEvento`.

## Flujo

CU-02 no es primario según `drivers.md` §4. Se describe mediante pasos numerados en lugar de inventar un diagrama de secuencia no exigido por la fase.

### Registro (E01, E05, E07)

1. El organizador, con acceso administrativo, selecciona el tipo y diligencia nombre, fecha, hora de inicio y lugar en la pantalla web.
2. La interfaz envía los cinco datos a `RouterAdministracion`; este verifica la forma del mensaje y transforma los datos a la entrada de `RegistrarEditarEvento`. Los campos ausentes o formatos que no pueden interpretarse se rechazan sin persistir nada.
3. `RegistrarEditarEvento` solicita el instante actual mediante `Reloj.ahora()` y valida que el tipo sea uno de los tres admitidos. Construye el tipo de `Evento` correspondiente con estado BORRADOR y sin localidades; el dominio verifica los datos y el inicio estrictamente futuro. El dominio no consulta la hora por sí mismo.
4. Si falla cualquier validación, devuelve el error sin llamar al guardado del repositorio. El adaptador web lo comunica al organizador.
5. Si los datos son válidos, guarda mediante `RepositorioEvento`; el adaptador Supabase persiste el evento con su identidad. Devuelve la salida y el router responde al navegador. El organizador puede recuperar los cinco datos registrados y comprobar el estado BORRADOR (E01).
6. Con `RelojControlable` fijado en 09/12/2026 10:00, comprobar los cuatro ejemplos de E07: día anterior, 09:59 y 10:00 rechazados; 10:01 aceptado. Para E05 probar los ejemplos de campos faltantes, tipo inválido, fecha/hora inválidas y texto vacío o solo espacios.

### Edición (E02, E04, E08, E09)

1. El organizador recupera el evento por su id a través de `RouterAdministracion`, `RegistrarEditarEvento` y `RepositorioEvento`, y visualiza sus datos.
2. Envía el id y los cinco datos propuestos. El router traduce la solicitud; no acepta una modificación de estado como parte del formulario.
3. El caso de uso recupera el evento actual, comprueba con el dominio que está en BORRADOR y obtiene `ahora` mediante el puerto. Si no está en BORRADOR, rechaza sin cambios (E04).
4. Valida el tipo, los cinco datos y el inicio futuro antes de persistir. Si el tipo cambia, prepara el tipo concreto correspondiente preservando id, estado y asociaciones. Si la validación falla, no modifica el evento persistido (E08, E09).
5. Guarda la modificación mediante `RepositorioEvento` sobre la misma identidad y exige que el estado persistido siga siendo BORRADOR. No crea un segundo evento ni altera las localidades. Devuelve la salida actualizada a la pantalla (E02).
6. Con el reloj fijado como en E08, comprobar el día anterior, 09:59 y 10:00; conservar el inicio anterior y el estado. Comprobar todos los ejemplos de datos inválidos de E09; conservar los cinco datos originales.

### Escenarios transversales

- **E03:** el resultado de CU-02 siempre queda en BORRADOR. La exclusión efectiva de la cartelera y la imposibilidad de reservar se validarán de extremo a extremo cuando CU-07 y CU-08 estén disponibles. No implementar aquí esas funcionalidades ni marcar el escenario integral como aprobado antes de tenerlas.
- **E06 (QA-13):** en la revisión del PR inspeccionar las importaciones de `src/domain/` y `src/application/`; deben existir cero archivos del núcleo que importen adaptadores, frameworks, ORM o librerías externas, y ninguno debe leer directamente el entorno o la hora del sistema. No integrar si se viola la regla. Registrar evidencia en la fase 5.

## Configuración

El Composition Root lee `.env` con `python-dotenv` (sin sobrescribir variables ya presentes en el entorno) y valida la configuración al arrancar. El núcleo no lee variables ni conoce credenciales.

| Variable | Valor de ejemplo / uso |
|---|---|
| `DATABASE_URL` | Cadena de conexión PostgreSQL de Supabase; usar conexión directa si es accesible o Session Pooler si se requiere IPv4, con TLS. Obligatoria; no publicar valores reales. |
| `RELOJ_ADAPTADOR` | `sistema` o `controlable`; predeterminado `sistema`. |
| `RELOJ_INSTANTE_INICIAL` | `2026-12-09T15:00:00Z` como ejemplo, obligatorio cuando se selecciona `controlable`; debe incluir zona/desplazamiento y se normaliza a UTC. |

El Composition Root instancia `RepositorioEventoSupabase`, `RelojSistema` o `RelojControlable`, el caso de uso y `RouterAdministracion`. `RelojControlable` permite fijar el instante en memoria para los escenarios; no se expone una ruta pública para alterarlo. Se prevé iniciar desde la raíz con `python -m uvicorn src.infraestructura.composicion:app`. No se exige configurar pagos, mensajería ni SIA para este incremento. Se versiona únicamente `.env.example`; las credenciales permanecen en `.env` o el entorno del proceso.

## Interfaz web

La interfaz del organizador tiene una barra lateral (Todos los eventos, Nuevo evento) y dos pantallas:

- `eventos.html`: lista de eventos con filtro por estado (`?estado=`), ordenada como la entrega el servidor. Cada evento se abre con **Editar** (BORRADOR) o **Ver** (los demás) (E10 a E12). El filtro es solo de presentación.
- `evento.html`: crea un evento o, con `?id=<id>`, lo muestra para editarlo junto con sus localidades (CU-03) y la publicación (CU-04). Un evento que no está en BORRADOR se muestra sin acciones de cambio; el servidor sigue rechazando cualquier cambio.

Para listar, el router ofrece GET `/admin/eventos`: `RegistrarEditarEvento.obtenerTodos()` usa `RepositorioEvento.obtenerTodos()`, omite los ELIMINADO y responde una lista con el mismo esquema que la consulta de un evento. No se crea otro CU. `comun.js` reúne lo que comparten las dos pantallas y `eventos.css` es su hoja de estilos.

Campos: selector Concierto/Obra de teatro/Conferencia, nombre, fecha, hora de inicio y lugar. Muestra estado BORRADOR y confirmación o rechazo de la operación; una edición exitosa conserva el mismo id. HTML/JS puede comprobar campos por comodidad, pero el servidor vuelve a validar cada regla. El router ofrece POST `/admin/eventos` (registro), GET `/admin/eventos/{id}` (recuperación para edición) y PUT `/admin/eventos/{id}` (edición de los cinco datos). La pantalla recupera un evento mediante su identificador, tomado de la lista. El JSON de entrada usa `tipo`, `nombre`, `fecha` (AAAA-MM-DD), `horaInicio` (HH:MM), `lugar`; la respuesta incluye también `id` y `estado`. La interfaz presenta las fechas/horas locales. Los errores de datos y de estado se comunican de manera clara, sin exponer SQL o credenciales. No incluye publicación, cancelación, gestión de localidades ni compra. CU-01 proveerá el acceso autenticado; cualquier validación aislada previa a su integración se limita a un entorno de desarrollo, no a un módulo administrativo público de producción.

## Fuera de alcance

- CU-01, CU-03, CU-04, CU-05, CU-06, CU-07 y todos los casos de compra/pago/emisión/notificación/expiración; sus dependencias de validación se mantienen explícitas.
- CRUD completo de eventos: no eliminar, publicar, cancelar ni finalizar desde CU-02. No reservar ni pagar desde este CU.
- Nuevos frameworks, ORM, SDK o componentes distintos de las dependencias expresamente detalladas en este plan. La tarea periódica de expiración corresponde a CU-15.
- Escribir código, `tasks.md`, `validacion.md` o modificar los ADR/vistas en esta sesión. La implementación y la validación son fases posteriores.

**Cierre de fase:** las tres precisiones técnicas se resuelven en este documento. Revisar y aprobar el plan con la excepción de proceso declarada; después descomponer en `tasks.md` sin introducir nuevas decisiones ni adelantar código. La reconciliación documental y la validación integral de E03 y del acceso administrativo quedan pendientes para los incrementos correspondientes.
