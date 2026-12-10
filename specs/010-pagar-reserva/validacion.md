# Validación CU-10: Pagar reserva

Fecha de revisión: 10/12/2026. Esta evidencia distingue ejecuciones aisladas con dobles de integración real. No se ejecutaron cobros, escrituras SQL ni migraciones contra Supabase.

## Evidencia técnica ejecutada

- `python -m compileall -q src`: correcto.
- `git diff --check`: correcto; Git avisó que `tasks.md` usa finales de línea CRLF.
- Ejecuciones Python directas con dobles en memoria: correctas para creación/transiciones de Reserva y Pago; pagos aprobados, rechazados, reintentos, pendientes, gratis, vencimiento y cierre de ventas; respuesta incierta y aprobación tardía; marcadores de emisión; selectores y simuladores de ambas pasarelas; reconstrucción de Reserva con total `None`; verificaciones estáticas del esquema SQL.
- Prueba directa HTTP con `TestClient` y caso de uso sustituido por un doble: 200 para aprobado/rechazado, 202 pendiente, 404 inexistente, 409 conflicto, 422 UUID inválido y 503 con mensaje saneado.
- `node --check src/infraestructura/web/comprador/pago.js`: correcto.
- Comprobación de composición: mantiene el router administrativo; el endpoint y estáticos del comprador solo se montan si se inyecta el callable real de CU-12.
- Revisión de QA-13: sin imports de infraestructura/frameworks ni lecturas de entorno o reloj del sistema desde `domain/` y `application/`.
- Consulta Supabase de solo lectura: PostgreSQL 17.12; existe `public.eventos`, pero no existen `reservas`, `localidades`, `compradores` ni `pagos`. No se mostró la URL ni credenciales.
- El código y esquema de T-10 a T-13 están implementados, pero sus tareas permanecen sin marcar hasta ejecutar las consultas y transacciones contra un PostgreSQL aislado con las tablas compatibles.

## Escenarios E01–E17

| Escenario | Estado | Evidencia / límite |
|---|---|---|
| E01 aprobado | Aislado | Doble de persistencia y pasarela; confirma pago/reserva y emite mediante callback de prueba. |
| E02 rechazado y reintento | Aislado | Primer intento rechazado; segundo aprobado; sin cobro duplicado en el mismo intento. |
| E03 pendiente | Aislado | Estado canónico pendiente y reserva vigente. |
| E04 bloqueo de otro intento | Aislado | El pago activo impide otra llamada al gateway; la unicidad concurrente SQL no se probó en DB. |
| E05 reserva pagada | Aislado | Rechaza reintento sin llamar a la pasarela. |
| E06 vencimiento exacto | Aislado | Se ejercitó `expiraEn == ahora` a través de ExpirarReservas; no se midieron cargas de muchas reservas. |
| E07 cierre de ventas | Parcial | Probado al instante exacto del inicio; no se ejecutó la matriz completa de un segundo antes/después. |
| E08 total pendiente | Aislado | `total=None` se rechaza antes del cobro. |
| E09 reserva inexistente | Aislado | Caso de uso y HTTP 404 probados con dobles. |
| E10 estados no habilitados | Parcial | Se probaron evento no publicado/cancelado y reserva no vigente; no toda la tabla de ejemplos. |
| E11 concurrencia e idempotencia | Parcial | Idempotencia de adaptadores en memoria comprobada; exclusión simultánea requiere índice y transacciones en PostgreSQL, no ejecutados. |
| E12 intercambio de pasarelas | Parcial | Ambos adaptadores pasan el contrato y selección por configuración; no se comparó una compra integrada completa. |
| E13 QA-13 | Aislado | Escaneo de dependencias del núcleo pasó. |
| E14 recorrido integrado | Pendiente | CU-07/08/09/12/13 y la composición ejecutable completa no están disponibles. |
| E15 respuesta incierta | Aislado | Timeout/conexión incierta conserva intento pendiente e identidad; no se ejecutó contra proveedor real. |
| E16 operación gratuita | Aislado | Se confirma sin llamada a gateway y sin generar cobro externo. |
| E17 aprobación tardía y reinicio | Parcial | El código SQL persiste marcador/referencia y la lógica aislada lo conserva; recuperación real tras reinicio requiere esquema y DB, aún no probada. CU-11 no está implementado. |

## Pendientes de integración

- La persistencia transaccional, bloqueos y concurrencia se implementaron, pero no se ejecutaron contra PostgreSQL porque las tablas de reserva no existen y no se autorizó escribir/esquematizar la base compartida.
- Los scripts SQL se inspeccionaron estáticamente; no se afirma que estén aplicados.
- T-10 a T-13 requieren verificación transaccional real para cerrar sus criterios (FK desplegada, escrituras/rollback, unicidad concurrente, confirmación atómica y recuperación). Por eso se mantienen pendientes en `tasks.md`, aunque su implementación está preparada.
- CU-11 debe consumir y resolver las aprobaciones tardías. CU-12 debe proveer el callable real de emisión; CU-13 no existe para completar notificación. El callable de emisión no se sustituye por una implementación de producción ficticia.
- CU-15 y las funcionalidades anteriores requieren regresión integrada cuando estén desplegados sus esquemas y datos de prueba aislados.
- T-19, T-22 y T-23 permanecen sin completar: la ruta está implementada pero su registro real depende de CU-12; JS existe pero no hay flujo visible registrado en la composición por esa dependencia; E14/E17 y persistencia integrada no cuentan con evidencia suficiente.

## Scripts SQL para aplicación manual

En una base nueva, ejecutar en este orden:

1. `src/infraestructura/repositorios/esquema_eventos.sql`
2. `src/infraestructura/repositorios/esquema_localidades.sql`
3. `src/infraestructura/repositorios/esquema_reservas.sql`
4. `src/infraestructura/repositorios/esquema_pagos.sql`

Para una instalación que ya tiene `reservas`, ejecutar después del esquema existente de reservas y antes del esquema de pagos:

- `src/infraestructura/repositorios/migracion_reservas_total_nullable.sql`

La migración únicamente permite `NULL` en `reservas.total`; no cambia los ceros ni elimina datos. Revisar y respaldar la base de destino antes de aplicar manualmente. Ninguno de estos scripts fue ejecutado en la base consultada.

## Configuración y demostración

- `DATABASE_URL`: conexión privada de PostgreSQL/Supabase; no imprimirla ni versionarla.
- `PASARELA_ADAPTADOR=mercado_pago` o `wompi`.
- `PASARELA_MODO=simulado`.
- `PASARELA_RESULTADO_SIMULADO=APROBADO`, `RECHAZADO` o `PENDIENTE`.
- Usar el reloj controlable según la configuración ya documentada por el proyecto.
- No configurar ni usar credenciales reales de pago. Para exponer `POST /reservas/{id}/pagos` y servir el frontend debe inyectarse la implementación real de CU-12 en `crear_app`; en el estado actual no se registra la ruta por defecto.
- Iniciar la aplicación con el comando de desarrollo ya usado por el proyecto tras aplicar el esquema en una base aislada. La demostración end-to-end queda pendiente hasta integrar CU-12 y disponer de datos aislados.
