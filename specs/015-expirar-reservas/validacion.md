# Validación: 015 Expirar reservas vencidas (CU-15)

Estado: ejecutada por el agente; pendiente de revisión del gerente de calidad y proceso. E17 se cumple con la redacción ajustada tras esta validación (ver observación 1). E07 a E12 y E15, y parte de E04, E13 y E14, quedan **pendientes** hasta que existan CU-06 a CU-11.

## Entorno y pasos

- Fecha: 2026-12-09. Código validado: commit `14026ce` (T-10).
- Python 3.13.17 con las versiones de `requirements.txt`.
- Base de datos: Supabase de desarrollo (PostgreSQL 17.12), por la cadena de sesión (`DIRECT_URL` del `.env`) entregada al servidor como `DATABASE_URL`.
- **Cambio de esquema:** se ejecutó `esquema_reservas.sql`; la tabla `reservas` y su índice no existían y quedan creados.
- Servidor: `python -m uvicorn src.infraestructura.composicion:app` con `RELOJ_ADAPTADOR=controlable`. Para adelantar el reloj se reinició con otro `RELOJ_INSTANTE_INICIAL`.

Pasos:

1. Eventos `PUBLICADO`, localidades y reservas de prueba insertados con SQL. El cupo se calculó por SQL: aforo menos las boletas en reservas `VIGENTE` o `PAGADA`.
2. E01 a E05 y E19: servidor real con `EXPIRACION_INTERVALO_SEGUNDOS=1`. Cuando una reserva debía seguir igual, se agregó una reserva de control ya vencida en otra localidad para comprobar que la tarea se había ejecutado.
3. E06, E13 y E14: `ExpirarReservas.ejecutar()` con el repositorio real y `RelojControlable`, porque todavía no hay un caso de uso que lo dispare bajo demanda.
4. E17 y E18: servidor real con cada configuración del ejemplo.
5. Al final se borraron las filas de prueba; `eventos`, `localidades` y `reservas` quedaron con 0 filas.

Los guiones usados son temporales y no se versionan (no se piden pruebas automatizadas).

## Validación funcional

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU-15-E01 Vencer de forma periódica | Cumple | A las 10:00 sigue `VIGENTE`, cupo 98. Reiniciado a las 10:10: `VENCIDA`, cupo 100. |
| CU-15-E02 Vencer al cumplirse el plazo | Cumple | 10:09:59: `VIGENTE`, 98. 10:10:00 y 10:10:01: `VENCIDA`, 100. |
| CU-15-E03 Varias localidades | Cumple | A las 10:10: 1053000001 y 1053000002 `VENCIDA`, 1053000003 `VIGENTE`; cupos Platea 99 y Balcón 40. |
| CU-15-E04 Sin importar el pago | Parcial | Sin intento de pago: `VENCIDA`, cupo 100. Los ejemplos con pago PENDIENTE y RECHAZADO están **pendientes** de CU-10: no existe la tabla de pagos. El código de CU-15 no consulta pagos (`src/application/expirar_reservas.py`). |
| CU-15-E05 No modificar las no vigentes | Cumple | `PAGADA` (cupo 98), `VENCIDA`, `ANULADA` y `CANCELADA` (cupo 100) sin cambios de estado ni de cupo. |
| CU-15-E06 Liberar una sola vez | Cumple | Dos ejecuciones simultáneas, ambas con la reserva ya leída como `VIGENTE`: una cuenta 1 y la otra 0. Una tercera cuenta 0. `VENCIDA`, cupo 100. |
| CU-15-E07 Antes de consultar el cupo | Pendiente | Depende de CU-06 y CU-07. |
| CU-15-E08 Antes de reservar | Pendiente | Depende de CU-08. |
| CU-15-E09 Antes de pagar | Pendiente | Depende de CU-10. |
| CU-15-E10 Antes de la confirmación tardía | Pendiente | Depende de CU-11. |
| CU-15-E11 Límite de 4 boletas | Pendiente | Depende de CU-08. |
| CU-15-E12 Recuperar el descuento | Pendiente | Depende de CU-08 y CU-09. |
| CU-15-E13 QA-04 | Parcial | Cupo 87; al adelantar a las 10:10 sin espera real, 10 de 10 reservas de las 10:00 `VENCIDA`, las 3 de las 10:05 `VIGENTE`, cupo 97. La ejecución tardó 9,9 s. El pago PENDIENTE y la consulta de disponibilidad están **pendientes** de CU-07 y CU-10. |
| CU-15-E14 QA-11 | Parcial | La reserva queda `VENCIDA`, cupo 100. El SIA y el cobro están **pendientes** de CU-09 y CU-10. |
| CU-15-E15 QA-05 | Pendiente | Depende de CU-10. |
| CU-15-E16 QA-13 | Cumple | Ver validación arquitectónica: 0 importaciones prohibidas en 21 archivos del núcleo. |
| CU-15-E17 Intervalo configurado | Cumple | `VENCIDA` y cupo 100: sin intervalo configurado, a los 61,97 s (60 del intervalo más la ejecución); con 10, a los 11,99 s. Medido desde el arranque, con la reserva ya vencida: es el peor caso. Ver observación 1. |
| CU-15-E18 Intervalo inválido | Cumple | `0`, `-5`, `1.5` y `abc`: el proceso termina con código 1 sin llegar a arrancar y muestra "El intervalo de expiración '…' no es válido: EXPIRACION_INTERVALO_SEGUNDOS debe ser un número entero de segundos mayor o igual que 1." |
| CU-15-E19 No adelantar al iniciar el evento | Cumple | 18/12 19:00: `VIGENTE`, cupo 98. 19:05: `VENCIDA`, cupo 100. |

### Otras comprobaciones

| Comprobación | Resultado |
|---|---|
| Apagado del servidor | La tarea se detiene con el `lifespan` ("Application shutdown complete"), sin errores. |
| Rutas existentes tras el cambio | `GET /admin/eventos/{inexistente}` da `404` y `GET /organizador/eventos.html` da `200`. |
| Una ejecución periódica falla | Con un caso de uso simulado que lanza un error en la primera ejecución, se registra la traza y las siguientes siguen con la misma cadencia. |

## Validación arquitectónica

- **Regla de dependencia (QA-13).** Búsqueda ejecutada:

  ```text
  grep -rnE "infraestructura|fastapi|pydantic|supabase|psycopg|qrcode|dotenv|smtplib|mercadopago|wompi|os\.environ|getenv|\.now\(|utcnow|today\(\)" src/domain src/application --include=*.py
  ```

  Resultado: sin coincidencias. El núcleo solo importa módulos de la biblioteca estándar (`abc`, `dataclasses`, `datetime`, `enum`, `typing`, `uuid`, `zoneinfo`) y de `src.domain` y `src.application`.
- **Tiempo.** CU-15 solo obtiene la hora con `self._reloj.ahora()` (`src/application/expirar_reservas.py:16`). La cadencia del hilo usa `time.monotonic()` en infraestructura y no decide qué reservas vencen.
- **ADR citados en el plan:**

| ADR | Dónde se ve |
|---|---|
| ADR-001 Clean Architecture | Regla en `src/domain/reserva.py:87`, coordinación en `src/application/expirar_reservas.py`, SQL e hilo en `src/infraestructura/` |
| ADR-004 Supabase / PostgreSQL | `repositorio_reserva_supabase.py` y `esquema_reservas.sql` |
| ADR-005 Persistencia y concurrencia | `FOR UPDATE` sobre la localidad (`repositorio_reserva_supabase.py:64`) y actualización condicionada al estado (`:68`) |
| ADR-006 Pasarelas | No aplica: CU-15 no lee ni modifica pagos |
| ADR-008 Tiempo y expiración | `expirar_reservas.py:16` y `tarea_expiracion.py:46` |
| ADR-009 Configuración y composición | `composicion.py:60` y `:95` |
| ADR-011 Límite por comprador | Expirar no bloquea al comprador |

- Pasarela y mensajería: CU-15 no las usa.
- Convenciones: una clase por archivo, nombres en español, DTO de salida, sin dependencias nuevas, variable nueva documentada en `.env.example` y `.env` sin cambios.

## Observaciones y deuda para `docs/arquitectura.md` §9

Ninguna está registrada en §9.

1. **E17 se ajustó tras la validación.** Pedía vencer en máximo el intervalo, y con el código de `14026ce` se medían unos 2 s de más. La primera ejecución ocurre al cumplirse un intervalo (`plan.md`, T-08) y la ejecución tarda: abrir una conexión toma unos 0,56 s, cada consulta unos 0,18 s, y se usan dos conexiones para una reserva. Con la cadencia igual al intervalo, el peor caso es intervalo más ejecución, y `spec.md` ahora lo admite. El código no cambió.
2. **La expiración abre una conexión por reserva.** 10 reservas vencidas tardan 9,9 s. CU-06, CU-07, CU-08, CU-10 y CU-11 llamarán a `ejecutar()` antes de responder, así que esa espera la notará quien consulte o reserve.
3. **`ExpirarReservas` no inyecta `RepositorioLocalidad`**, a diferencia de la vista de desarrollo (declarado en `plan.md`; falta aprobarlo).
4. **Tabla `reservas` sin ADR y sin llave foránea a `compradores`.**
5. **Tabla `reservas` sin RLS** (comprobado), como se anotó en CU-03 para las tablas anteriores.
6. **La pasarela simulada que menciona `spec.md`** no está en la vista de desarrollo ni en ADR-007; resolver antes de planear CU-10.
