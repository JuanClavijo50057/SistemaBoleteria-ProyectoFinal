# Tareas: 015 Expirar reservas vencidas (CU-15)

Entrada: `spec.md` y `plan.md` de esta carpeta; `AGENTS.md`, `docs/arquitectura.md`, `docs/vistas/03-desarrollo.md` y `prompts/3-descomponer.md`.

Estado: propuesta para revisión del gerente de planeación. Las estimaciones son horas-persona; todas las tareas tienen un único archivo y un máximo de 4 horas. Los escenarios abreviados E01–E19 corresponden a CU-15-E01–CU-15-E19 de `spec.md`.

- [x] T-01 Crear la enumeración EstadoReserva
      Archivos: `src/domain/estado_reserva.py`
      Escenarios: E01, E05
      Depende de: ninguna
      Estimación: 0,25 h
      Alcance: `EstadoReserva` con VIGENTE, PAGADA, VENCIDA, ANULADA y CANCELADA.

- [x] T-02 Crear la entidad Reserva con la regla de vencimiento
      Archivos: `src/domain/reserva.py`
      Escenarios: E01, E02, E03, E05, E19
      Depende de: T-01
      Estimación: 1,5 h
      Alcance: Atributos id, compradorId, eventoId, localidadId, cantidad (1 a `MAX_BOLETAS` = 4), total, descuentoAplicado, creadaEn, expiraEn y estado. `estaVigente(ahora)`, `estaVencida(ahora)` (`expiraEn <= ahora`) y `vencer(ahora)`, que solo admite una reserva VIGENTE ya vencida. No lee la hora del sistema ni conoce el inicio del evento. Sin `estaPagada`, `ocupaCupo`, `tieneDescuento` ni la duración de 10 minutos.

- [ ] T-03 Definir el puerto RepositorioReserva
      Archivos: `src/application/puertos/repositorio_reserva.py`
      Escenarios: E01, E05, E06
      Depende de: T-02
      Estimación: 0,5 h
      Alcance: `obtenerTodos(*, estado=None, expiranHasta=None)` y `guardar(reserva, *, estado_esperado) -> bool`, falso si la reserva ya no estaba en el estado esperado. Sin operaciones para buscar, crear o eliminar.

- [ ] T-04 Crear el DTO ExpiracionSalida
      Archivos: `src/application/dto/expiracion_salida.py`
      Escenarios: E01, E06
      Depende de: ninguna
      Estimación: 0,25 h
      Alcance: Cantidad de reservas vencidas. No hay DTO de entrada.

- [ ] T-05 Implementar el caso de uso ExpirarReservas
      Archivos: `src/application/expirar_reservas.py`
      Escenarios: E01, E02, E03, E04, E05, E06, E07, E08, E09, E10, E11, E12, E13, E14, E15, E16, E19
      Depende de: T-02, T-03, T-04
      Estimación: 1 h
      Alcance: Inyectar RepositorioReserva y Reloj. `ejecutar() -> ExpiracionSalida`: obtener `ahora`, pedir las reservas VIGENTE con `expiranHasta=ahora`, llamar `vencer(ahora)` y `guardar(reserva, estado_esperado=VIGENTE)` por cada una, y contar solo las que se guardaron. No consulta pagos ni usa otro CU. En E07 a E15, este CU solo aporta la expiración bajo demanda; cada CU la llama en su propio plan.

- [ ] T-06 Crear el esquema de la tabla reservas
      Archivos: `src/infraestructura/repositorios/esquema_reservas.sql`
      Escenarios: E01, E04, E05
      Depende de: ninguna
      Estimación: 0,75 h
      Alcance: Tabla `reservas` e índice `(estado, expira_en)` con las columnas y restricciones de `plan.md`, sin borrar datos. `comprador_id` queda sin llave foránea. Se ejecuta después de `esquema_localidades.sql`.

- [ ] T-07 Implementar el repositorio de reservas en Supabase
      Archivos: `src/infraestructura/repositorios/repositorio_reserva_supabase.py`
      Escenarios: E01, E02, E03, E05, E06
      Depende de: T-03, T-06
      Estimación: 3 h
      Alcance: Psycopg 3 y SQL parametrizado, como `repositorio_localidad_supabase.py`. `obtenerTodos` filtra por estado y `expira_en <= expiranHasta`. `guardar` actúa en una transacción por reserva: bloquea la fila de la localidad (`FOR UPDATE`) y actualiza solo el estado con `WHERE estado = estado_esperado`; no bloquea al comprador. Fallos de acceso: `RuntimeError`.

- [ ] T-08 Implementar la tarea periódica TareaExpiracion
      Archivos: `src/infraestructura/tareas/tarea_expiracion.py`
      Escenarios: E01, E06, E17
      Depende de: T-05
      Estimación: 2 h
      Alcance: Hilo de la biblioteca estándar con `iniciar()` y `detener()`. Primera ejecución al cumplirse un intervalo y cadencia contada de inicio a inicio. Si una ejecución falla, registra el error y sigue. La espera se limita a `threading.TIMEOUT_MAX`.

- [ ] T-09 Ampliar el Composition Root
      Archivos: `src/infraestructura/composicion.py`
      Escenarios: E17, E18
      Depende de: T-05, T-07, T-08
      Estimación: 1,5 h
      Alcance: Leer `EXPIRACION_INTERVALO_SEGUNDOS` (ausente o vacía vale 60) y no arrancar, con un mensaje claro, si no es un entero mayor o igual que 1. Construir repositorio, caso de uso y tarea reutilizando `reloj` y `conectar`, y arrancar y detener la tarea con el `lifespan` de FastAPI.

- [ ] T-10 Documentar el intervalo de expiración
      Archivos: `.env.example`
      Escenarios: E17, E18
      Depende de: T-09
      Estimación: 0,25 h
      Alcance: Agregar `EXPIRACION_INTERVALO_SEGUNDOS` con su valor por defecto y la regla de validez.

- [ ] T-11 Validar CU-15 y registrar evidencias
      Archivos: `specs/015-expirar-reservas/validacion.md`
      Escenarios: E01, E02, E03, E04, E05, E06, E07, E08, E09, E10, E11, E12, E13, E14, E15, E16, E17, E18, E19
      Depende de: T-09, T-10
      Estimación: 3 h
      Alcance: Ejecutar manualmente cada escenario y ejemplo. Insertar las reservas de prueba con SQL, comprobar el cupo con una consulta SQL y adelantar el reloj reiniciando con otro `RELOJ_INSTANTE_INICIAL`. Verificar QA-13 (cero importaciones prohibidas). Las partes de E04 (estado del pago) y de E07 a E15 que dependen de CU-06 a CU-11 quedan pendientes; no darlas por aprobadas. Registrar resultados reales.

## Cierre de planeación

- Total: 11 tareas; 14 horas-persona estimadas, incluyendo la validación.
- No hay tareas de interfaz web, datos de demostración ni dependencias nuevas: el plan no los pide.
- Pendientes ya declarados en el plan: `ExpirarReservas` no inyecta `RepositorioLocalidad`, a diferencia de la vista de desarrollo (debe aprobarlo quien revisa); la tabla `reservas` se define sin ADR y sin llave foránea a `compradores`; y la pasarela simulada que menciona `spec.md` debe resolverse antes de planear CU-10. No se modifica `docs/` en esta fase.
- Una tarea por sesión, un commit por tarea tras revisión humana. El gerente de planeación registra cada tarea como sub-issue del CU-15 con estimación, responsable e iteración. No se han asignado responsables ni modificado GitHub.
- Detenerse para revisión. No implementar ni generar `validacion.md` hasta ejecutar las fases respectivas.
