# Plan: 015 Expirar reservas vencidas (CU-15)

**Estado:** listo para revisión del gerente de desarrollo. Entrada: `spec.md` (CU-15-E01 a CU-15-E19), `AGENTS.md`, `docs/arquitectura.md`, ADR y vistas citados.

## Decisiones que aplican

| Fuente | Qué exige en CU-15 |
|---|---|
| ADR-001; RT-01, QA-13 | La regla de vencimiento vive en `domain`, la coordinación en `application`; SQL, hilo y entorno fuera del núcleo. |
| ADR-004, ADR-005 | Persistencia por `RepositorioReserva` en Supabase / PostgreSQL; transacción y bloqueo de la localidad en el adaptador. |
| ADR-006 | CU-15 no lee ni modifica pagos: una reserva vence aunque tenga un pago PENDIENTE (RN-03). |
| ADR-008; RT-04 | `ahora` sale de `Reloj`; expiración periódica y bajo demanda. El cierre de venta lo aplican CU-08 y CU-10 con `Evento.ventaCerrada(ahora)`. |
| ADR-009; RT-02 | El intervalo se lee y valida en el Composition Root. |
| ADR-011 | Expirar bloquea solo la localidad, nunca al comprador. |
| Vista lógica (`01-logica.md`) | `Reserva` y `EstadoReserva`; de los estados de partida, solo VIGENTE pasa a VENCIDA. |
| Vista de desarrollo (`03-desarrollo.md`) | `ExpirarReservas`, `TareaExpiracion`, `RepositorioReserva`, `Reloj`; CU-06, CU-07, CU-08, CU-10 y CU-11 usan `ExpirarReservas`. |

### Precisiones técnicas

- **Vencimiento:** una reserva está vencida cuando `expiraEn <= ahora`. La hora de inicio del evento no lo adelanta (E19).
- **Cupo derivado:** no se guarda columna de cupo disponible, igual que se decidió en CU-03. El cupo es aforo − boletas pagadas − boletas en reservas vigentes, así que cambiar el estado ya lo libera.
- **Diferencia con la vista de desarrollo:** el catálogo dice que `ExpirarReservas` depende de `RepositorioLocalidad`. Con el cupo derivado no lo necesita, porque el bloqueo de la localidad queda dentro del adaptador de reservas; por eso no se inyecta. Debe aprobarlo quien revisa.
- **Idempotencia:** la actualización exige que la reserva siga VIGENTE. Si otro disparo ya la venció, no se modifica nada y no es un error (E06).
- **Transacciones:** una por reserva, como en la secuencia de CU-15.
- **Excepción de proceso:** `prompts/2-planear.md` pide un ADR antes de crear una tabla. Por decisión del equipo, como en CU-02 y CU-03, la tabla `reservas` se define aquí, apoyada en la vista lógica y ADR-004/005. Queda pendiente regularizarlo.

## Componentes

### Dominio (`src/domain/`)

| Ruta | Responsabilidad |
|---|---|
| `src/domain/estado_reserva.py` | `EstadoReserva`: VIGENTE, PAGADA, VENCIDA, ANULADA, CANCELADA. |
| `src/domain/reserva.py` | `Reserva`: id, compradorId, eventoId, localidadId, cantidad (1 a `MAX_BOLETAS` = 4), total, descuentoAplicado, creadaEn, expiraEn y estado. `estaVigente(ahora)`, `estaVencida(ahora)` y `vencer(ahora)`, que solo admite una reserva VIGENTE ya vencida. |

Los demás métodos de la vista lógica (`estaPagada`, `ocupaCupo`, `tieneDescuento`) y la duración de 10 minutos llegan con los CU que los usan.

### Aplicación (`src/application/`)

| Ruta | Responsabilidad |
|---|---|
| `src/application/puertos/repositorio_reserva.py` | `RepositorioReserva`: `obtenerTodos(*, estado=None, expiranHasta=None)` y `guardar(reserva, *, estado_esperado) -> bool` (falso si ya no estaba en el estado esperado). Buscar, crear y eliminar se agregan con los CU que los necesiten. |
| `src/application/dto/expiracion_salida.py` | `ExpiracionSalida`: cantidad de reservas vencidas. No hay DTO de entrada porque el caso de uso no recibe datos. |
| `src/application/expirar_reservas.py` | `ExpirarReservas.ejecutar() -> ExpiracionSalida`. Usa `RepositorioReserva` y `Reloj`. |

El puerto `Reloj` y los adaptadores `RelojSistema` y `RelojControlable` se reutilizan sin cambios.

### Infraestructura (`src/infraestructura/`)

| Ruta | Responsabilidad |
|---|---|
| `src/infraestructura/repositorios/repositorio_reserva_supabase.py` | Adaptador de `RepositorioReserva` con Psycopg 3 y SQL parametrizado, como `repositorio_localidad_supabase.py`. `guardar` bloquea la fila de la localidad (`FOR UPDATE`) y actualiza el estado con `WHERE estado = estado_esperado`. Fallos de acceso a `RuntimeError`. |
| `src/infraestructura/repositorios/esquema_reservas.sql` | Crea tabla e índice sin borrar datos. |
| `src/infraestructura/tareas/tarea_expiracion.py` | `TareaExpiracion`: hilo de la biblioteca estándar con `iniciar()` y `detener()`. Ejecuta por primera vez al cumplirse un intervalo y cuenta la cadencia de inicio a inicio. Si una ejecución falla, registra el error y sigue. La espera se limita a `threading.TIMEOUT_MAX`. |
| `src/infraestructura/composicion.py` | Se amplía: lee y valida el intervalo, construye repositorio, caso de uso y tarea, y arranca y detiene la tarea con el `lifespan` de FastAPI. Reutiliza `reloj` y `conectar`. |

Además, `.env.example` documenta la variable nueva.

#### Tabla `reservas`

| Columna | Tipo PostgreSQL | Restricción |
|---|---|---|
| `id` | UUID | PRIMARY KEY |
| `comprador_id` | UUID | NOT NULL; la llave foránea la agrega el CU que cree `compradores` |
| `evento_id` | UUID | NOT NULL, REFERENCES `eventos(id)` |
| `localidad_id` | UUID | NOT NULL, REFERENCES `localidades(id)` |
| `cantidad` | INTEGER | NOT NULL, entre 1 y 4 |
| `total` | BIGINT | NOT NULL, CHECK ≥ 0 |
| `descuento_aplicado` | BIGINT | NOT NULL, DEFAULT 0, CHECK ≥ 0; CU-09 precisa su unidad |
| `creada_en` | TIMESTAMPTZ | NOT NULL |
| `expira_en` | TIMESTAMPTZ | NOT NULL, posterior a `creada_en` |
| `estado` | TEXT | NOT NULL, DEFAULT 'VIGENTE', CHECK en los cinco estados |

Índice `(estado, expira_en)`.

## Casos de uso que reutiliza

Ninguno: la vista de usos prohíbe que `ExpirarReservas` use otro caso de uso. CU-06, CU-07, CU-08, CU-10 y CU-11 llamarán a `ejecutar()` antes de abrir su propia transacción; cada uno lo integra en su plan.

## Flujo

Según [`cu15-expirar-reservas.puml`](../../docs/diagramas/secuencias/cu15-expirar-reservas.puml):

1. `TareaExpiracion` (periódica) o un caso de uso (bajo demanda) llama a `ExpirarReservas.ejecutar()`.
2. `ExpirarReservas` obtiene `ahora` con `Reloj.ahora()`.
3. Pide `RepositorioReserva.obtenerTodos(estado=VIGENTE, expiranHasta=ahora)`.
4. Por cada reserva llama a `reserva.vencer(ahora)` y a `guardar(reserva, estado_esperado=VIGENTE)`, que en una transacción bloquea la localidad y cambia el estado.
5. Devuelve cuántas reservas venció.

### Seguimiento de escenarios

| Escenarios | Cómo se cumplen | Cuándo se validan |
|---|---|---|
| E01, E02, E03, E19 | Pasos 1 a 5; el criterio es `<=` y el inicio del evento no interviene | En CU-15 |
| E04 | Los pagos no se consultan | La reserva en CU-15; el estado del pago en CU-10 |
| E05 | El paso 3 filtra VIGENTE y `vencer` lo exige | En CU-15 |
| E06 | Actualización condicionada al estado | En CU-15 |
| E07 | `ejecutar()` antes de consultar | CU-06 y CU-07 |
| E08, E11, E12 | `ejecutar()` antes de reservar; cupo, límite y descuento cuentan solo vigentes y pagadas | CU-08 y CU-09 |
| E09, E15 | `ejecutar()` antes de pagar; `ventaCerrada` | CU-10 |
| E10 | `ejecutar()` antes de la transacción de confirmación | CU-11 |
| E13, E14 | Pasos 1 a 5 | El vencimiento en CU-15; consulta, reserva y SIA con CU-07 a CU-09 |
| E16 | El núcleo no importa nada externo ni lee la hora o el entorno | En la revisión del cambio |
| E17, E18 | Intervalo configurable, validado al arrancar | En CU-15 |

Mientras no exista CU-08, las reservas de prueba se insertan con SQL y el cupo se comprueba con una consulta SQL. Para adelantar el reloj controlable se reinicia el servidor con otro `RELOJ_INSTANTE_INICIAL`.

## Configuración

| Variable | Uso |
|---|---|
| `EXPIRACION_INTERVALO_SEGUNDOS` | Nueva. Ausente o vacía vale 60. Si no es un entero mayor o igual que 1 (`0`, `-5`, `1.5`, `abc`), el sistema no arranca y muestra que el intervalo no es válido (E17, E18). |

Se reutilizan `DATABASE_URL`, `RELOJ_ADAPTADOR` y `RELOJ_INSTANTE_INICIAL`. Antes de validar se ejecuta `esquema_reservas.sql` después de `esquema_localidades.sql`.

## Interfaz web

Ninguna pantalla cambia.

## Fuera de alcance

- Crear reservas, límite de 4 boletas, descuento, consulta de cupo y ventas, pagos y confirmación tardía (CU-06 a CU-11).
- Cancelación de la reserva por el comprador (S-06), anulación por cancelación del evento (CU-05) y paso del evento a FINALIZADO.
- Pasarela simulada: `spec.md` la menciona, pero no está en la vista de desarrollo ni en ADR-007 (S-04 sí pide adaptadores simulados). Debe resolverse antes de planear CU-10.
- Código, `tasks.md`, `validacion.md` y cambios en ADR o vistas.
