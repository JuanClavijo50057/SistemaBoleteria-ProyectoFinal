# Plan: 012 Emitir boletas con QR (CU-12)

## Decisiones que aplican

| Fuente | Qué exige aquí |
|---|---|
| ADR-001, QA-13 | Núcleo sin FastAPI, Psycopg, `qrcode`, `secrets` para códigos ni lectura de entorno. |
| ADR-004, ADR-005 | Boletas en PostgreSQL; transacción corta en el adaptador; QR generado fuera de ella. |
| ADR-007, QA-12 | La falla de envío no deshace la emisión. |
| ADR-009, RT-02 | `EMISION_INTERVALO_SEGUNDOS` y adaptadores se resuelven en el Composition Root. |
| ADR-010, RN-05, QA-10 | Puerto `GeneradorBoleta`; código aleatorio, `UNIQUE` en base de datos, QR local con `qrcode`. |
| Vista lógica | `Boleta`: id, reservaId, código, imagenQR, valor, conDescuento, estado; `EstadoBoleta`: EMITIDA, ANULADA. |
| Vista de desarrollo | `EmitirBoletas`, `TareaEmision`, `RepositorioBoleta/Localidad/Pago/Reserva`, `GeneradorBoleta`. |

Precisiones de implementación:

- Librería: `qrcode[pil]==8.2` (Pillow para el PNG). Imagen del QR en PNG. Código: `secrets.token_urlsafe(16)`.
- Excepción declarada y aprobada: la tabla `boletas` no tiene ADR propio, como las de `localidades`, `reservas` y `pagos`.

## Componentes

| Capa | Ruta | Contenido |
|---|---|---|
| domain | `src/domain/estado_boleta.py` | EstadoBoleta: EMITIDA, ANULADA. |
| domain | `src/domain/boleta.py` | Boleta: invariantes, `estaEmitida()` y reparto de valores (Flujo, paso 4). |
| application | `src/application/emitir_boletas.py` | `EmitirBoletas.ejecutar(reserva) -> EmisionSalida` y `reintentarPendientes() -> list[EmisionSalida]`. |
| application | `src/application/dto/emision_salida.py` | `reservaId`, `emitidas: bool`, `enviadas: bool \| None` (None: no se intentó). |
| application/puertos | `src/application/puertos/repositorio_boleta.py` | RepositorioBoleta: `buscarPorId`, `obtenerTodos(reservaId=None, codigo=None)`, `guardar(boletas) -> bool` (todo o nada; False si la reserva ya tenía), `eliminar` (interno, solo ANULADA). |
| application/puertos | `src/application/puertos/generador_boleta.py` | GeneradorBoleta: `generarCodigo() -> str`, `generarImagenQR(codigo) -> bytes`. |
| infraestructura | `src/infraestructura/repositorios/repositorio_boleta_supabase.py` | Adaptador de RepositorioBoleta. `guardar` bloquea la reserva `FOR UPDATE`, exige PAGADA, comprueba que no tenga boletas e inserta todas. No pide otros bloqueos, así no invierte el orden localidad → reserva. |
| infraestructura | `src/infraestructura/repositorios/esquema_boletas.sql` | Tabla de abajo. La ejecuta la persona en Supabase. |
| infraestructura | `src/infraestructura/boletas/generador_boleta_qr.py` | GeneradorBoletaQR; el QR codifica únicamente el código. |
| infraestructura | `src/infraestructura/tareas/tarea_emision.py` | TareaEmision, con el patrón de `tarea_expiracion.py`. |
| infraestructura | `src/infraestructura/composicion.py` | Ensambla CU-12 y la tarea; registra siempre la ruta de pago y `/comprador`. |
| raíz | `requirements.txt`, `.env.example` | Librería y variable nuevas. |

### Tabla `public.boletas`

| Columna | Definición |
|---|---|
| `id` | `UUID PRIMARY KEY` |
| `reserva_id` | `UUID NOT NULL REFERENCES public.reservas(id) ON DELETE RESTRICT` |
| `codigo` | `TEXT NOT NULL UNIQUE` |
| `imagen_qr` | `BYTEA NOT NULL` |
| `valor` | `BIGINT NOT NULL CHECK (valor >= 0)` |
| `con_descuento` | `BOOLEAN NOT NULL` |
| `estado` | `TEXT NOT NULL CHECK (estado IN ('EMITIDA','ANULADA'))` |

Índice por `reserva_id` y RLS habilitado.

### Adaptación de CU-10 (en la rama `feat/cu-12-emitir-boletas`)

| Ruta | Cambio |
|---|---|
| `src/application/pagar_reserva.py` | Recibe `EmisionSalida`; ya no llama `marcarEmisionVerificada` (lo hace CU-12); arma el mensaje. |
| `src/application/dto/pago_salida.py`, `src/infraestructura/web/pago_respuesta.py` | Campo `boletasEnviadas: bool \| None`. |
| `src/infraestructura/web/comprador/pago.js` | Muestra emisión y envío. |
| `specs/010-pagar-reserva/spec.md` | Emisión y envío se informan por separado. |

## Casos de uso que reutiliza

- **CU-13 NotificarComprador** (única relación de CU-12 en la vista de usos). Todavía no existe: `EmitirBoletas` recibe por constructor `enviar_boletas: Callable[[str, list[Boleta]], bool] | None` (compradorId, boletas). CU-13 debe cumplir ese contrato: True si se envió, False si falló. None, False o una excepción se informan como boletas no enviadas. No se crea un notificador ficticio.
- CU-12 no llama a CU-10, CU-11 ni CU-15. Lo llaman CU-10 y, cuando exista, CU-11.

## Flujo

Fuente: `docs/diagramas/secuencias/cu13-notificar-comprador.puml` (CU-12 no es primario ni tiene diagrama propio).

1. `PagarReserva` (o CU-11) invoca `EmitirBoletas.ejecutar(reserva)` tras confirmar el pago, incluido el gratuito (E01, E04, E05).
2. Si la reserva no está PAGADA: `emitidas=False`, sin generar ni enviar (E06).
3. Si `RepositorioBoleta.obtenerTodos(reservaId=...)` devuelve boletas: marca la emisión verificada y responde `emitidas=True`, `enviadas=None` (E07).
4. Lee `Localidad.precioBoleta` (congelado al publicar). Si `descuentoAplicado > 0`, una boleta vale `precio − descuentoAplicado` con `conDescuento=True`; las demás valen `precio`. La suma debe ser `reserva.total`; si no, la emisión falla. No recalcula la tarifa (E03, E05).
5. Por cada cupo, hasta 3 intentos de `generarCodigo()` hasta obtener uno que no esté en la base ni en el lote; luego `generarImagenQR(codigo)`. Todo en memoria (E02, E09, E12, E15). Si falla: `emitidas=False`, se registra en el log y no se guarda nada; el pago, la reserva, el cupo y el marcador `emision_pendiente` quedan igual (E10).
6. `RepositorioBoleta.guardar(boletas)` en una transacción. Si devuelve False, otra emisión ganó: no envía (E08). Una colisión de `UNIQUE` al insertar revierte todo y queda para el reintento.
7. `RepositorioPago.buscarPorReservaId` y `marcarEmisionVerificada` sobre el pago APROBADO. Si esto falla, el reintento lo corrige por el paso 3.
8. Solo quien guardó llama a `enviar_boletas`. Responde `emitidas=True` y `enviadas` True o False; la falla no cambia las boletas, el pago ni la reserva (E01, E11).
9. `PagarReserva` pone el mensaje (E10, E11):
   - enviadas: "Pago aprobado. Sus boletas fueron enviadas."
   - no enviadas: "Pago aprobado. Sus boletas quedaron emitidas, pero no se pudieron enviar. Reinténtelo en Reenviar boletas."
   - no emitidas: "Pago aprobado. Sus boletas todavía no se han emitido; el sistema lo reintentará."
10. Reintento: `TareaEmision` llama `reintentarPendientes()` cada intervalo real. Recorre `recuperarAprobacionesPendientesDeEmision()`, carga cada reserva y ejecuta los pasos 2 a 8; la falla de una no detiene las demás. No cobra (E16, E17).
11. Arranque: un intervalo no entero o menor que 1 impide iniciar, con un mensaje claro (E18).
12. E13 (recorrido en menos de 3 minutos) se comprueba con CU-07, CU-08, CU-09 y CU-13; E14 (QA-13), revisando los imports del núcleo.

## Configuración

`EMISION_INTERVALO_SEGUNDOS`: entero mayor o igual que 1; ausente o vacía vale 60. Se valida con la lógica de `_leer_intervalo_expiracion` de `composicion.py`, generalizada para las dos variables.

`crear_app` cambia su parámetro `emitir_boletas` por `enviar_boletas` (None hasta que exista CU-13).

## Interfaz web

Solo `comprador/pago.js`: "Emitidas y enviadas", "Emitidas, no enviadas", "Emitidas", "No emitidas" o "Emisión no verificada", más el mensaje del servidor. El navegador no decide ninguna regla y no recibe las imágenes QR.

## Fuera de alcance

- Contenido y envío del mensaje (CU-13), reenvío (CU-14), confirmación tardía (CU-11), anulación de boletas (CU-05, CU-16) y control de acceso en puerta.
- Para coordinar: CU-11 debe dejar `emision_pendiente` al confirmar tarde (parte de E04); CU-05 y CU-16 deben pasar el pago a REEMBOLSADO para que no se reintente su emisión.
- E01, E04, E06, E11 y E13 quedan parciales hasta tener CU-11 y CU-13.
