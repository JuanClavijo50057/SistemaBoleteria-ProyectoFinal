# Tareas: 010 Pagar reserva (CU-10)

Estado: actualizado con las aclaraciones aprobadas por el desarrollador el 09/12/2026. T-01 a T-04 están habilitadas para iniciar; no iniciar tareas con dependencias ausentes ni asumir aprobación de contratos compartidos. Cada tarea modifica un archivo de producto (más la casilla de seguimiento prevista en fase 4). Los E01–E17 son los escenarios CU-10-E01 a CU-10-E17. Las horas son estimaciones, no duración del agente. T-01–T-04 pueden implementarse ahora; T-05–T-07 pueden seguir tras revisar sus contratos y dependencias; no crear componentes de otros CU. Reutilizar archivos compartidos si ya existen. Si una decisión pendiente afecta una tarea, detener esa tarea, no improvisar. Las tareas de simulación no equivalen a sandbox real; si se exige, aprobar la ampliación del plan y agregar las tareas correspondientes antes de declarar el CU completo.

- [x] T-01 Definir EstadoPago
      Archivos: `src/domain/estado_pago.py`
      Escenarios: E01–E06, E11, E13, E15, E16, E17
      Depende de: ninguna
      Estimación: 0.5 h

- [x] T-02 Implementar Pago e invariantes
      Archivos: `src/domain/pago.py`
      Escenarios: E01–E05, E11, E13, E15, E16, E17
      Depende de: T-01
      Estimación: 2 h

- [x] T-03 Definir DTO ResultadoPago
      Archivos: `src/application/dto/resultado_pago.py`
      Escenarios: E01–E03, E12, E13, E15, E17
      Depende de: T-01
      Estimación: 0.5 h

- [x] T-04 Definir puerto PasarelaPago
      Archivos: `src/application/puertos/pasarela_pago.py`
      Escenarios: E01–E03, E11–E13, E15, E17
      Depende de: T-02, T-03
      Estimación: 1 h

- [ ] T-05 Definir puerto RepositorioPago
      Archivos: `src/application/puertos/repositorio_pago.py`
      Escenarios: E01–E11, E13, E15, E16, E17
      Depende de: T-02, T-03; acordar contrato transaccional con CU-08/15
      Estimación: 1.5 h

- [x] T-06 Definir DTO PagoEntrada
      Archivos: `src/application/dto/pago_entrada.py`
      Escenarios: E01, E08–E10, E13
      Depende de: ninguna
      Estimación: 0.5 h

- [x] T-07 Definir DTO PagoSalida
      Archivos: `src/application/dto/pago_salida.py`
      Escenarios: E01–E05, E08–E10, E13, E15, E16, E17
      Depende de: T-01
      Estimación: 0.5 h

- [ ] T-08 Implementar validaciones e inicio del pago
      Archivos: `src/application/pagar_reserva.py`
      Escenarios: E04–E11, E13, E16
      Depende de: T-04–T-07; contratos CU-08/09/15 acordados; implementar confirmación gratuita según plan (E16)
      Estimación: 3 h

- [ ] T-09 Completar procesamiento de estados, derivación tardía e integración de emisión
      Archivos: `src/application/pagar_reserva.py`
      Escenarios: E01–E03, E05–E07, E11, E13–E15, E16, E17
      Depende de: T-08; contratos CU-12/15; persistir aprobación tardía según plan; coordinar entrega a CU-11 antes de integrar
      Estimación: 3.5 h

- [ ] T-10 Crear esquema relacional de pagos
      Archivos: `src/infraestructura/repositorios/esquema_pagos.sql`
      Escenarios: E01–E05, E11, E15, E16, E17
      Depende de: T-05; esquema de reservas de CU-08 acordado y aplicado para comprobar FK
      Estimación: 1.5 h

- [ ] T-11 Implementar consultas y persistencia base de pagos
      Archivos: `src/infraestructura/repositorios/repositorio_pago_supabase.py`
      Escenarios: E01–E05, E09, E11, E15, E16, E17
      Depende de: T-05, T-10
      Estimación: 2.5 h

- [ ] T-12 Implementar inicio transaccional y confirmación gratuita
      Archivos: `src/infraestructura/repositorios/repositorio_pago_supabase.py`
      Escenarios: E04–E11, E15, E16
      Depende de: T-11; protocolo de bloqueos CU-08/15 acordado
      Estimación: 3.5 h

- [ ] T-13 Implementar transición atómica de pago y reserva y persistencia de aprobación tardía
      Archivos: `src/infraestructura/repositorios/repositorio_pago_supabase.py`
      Escenarios: E01–E07, E11, E15, E16, E17
      Depende de: T-12; contrato de Reserva confirmado; persistir marcador de aprobación pendiente de entrega según plan
      Estimación: 4 h

- [x] T-14 Implementar AdaptadorMercadoPago en modo simulado
      Archivos: `src/infraestructura/pasarelas/adaptador_mercado_pago.py`
      Escenarios: E01–E03, E11, E12, E15, E17
      Depende de: T-04
      Estimación: 2 h

- [x] T-15 Implementar AdaptadorWompi en modo simulado
      Archivos: `src/infraestructura/pasarelas/adaptador_wompi.py`
      Escenarios: E01–E03, E11, E12, E15, E17
      Depende de: T-04; T-14 como referencia de contrato, sin importar su clase
      Estimación: 2 h

- [ ] T-16 Definir esquema HTTP de respuesta
      Archivos: `src/infraestructura/web/pago_respuesta.py`
      Escenarios: E01–E05, E08–E10, E15, E16, E17
      Depende de: T-07
      Estimación: 0.75 h

- [ ] T-17 Implementar ruta de pago en RouterComprador
      Archivos: `src/infraestructura/web/router_comprador.py`
      Escenarios: E01–E11, E15, E16, E17
      Depende de: T-09, T-16
      Estimación: 2 h

- [ ] T-18 Documentar selectores de pasarela
      Archivos: `.env.example`
      Escenarios: E12, E13, E15
      Depende de: T-14, T-15
      Estimación: 0.5 h

- [ ] T-19 Integrar pago en Composition Root existente
      Archivos: `src/infraestructura/composicion.py`
      Escenarios: E01–E07, E11–E15, E16, E17
      Depende de: T-09, T-13–T-18; CU-08/09/12/15 disponibles; coordinar edición con Alan
      Estimación: 2.5 h

- [ ] T-20 Crear pantalla de pago
      Archivos: `src/infraestructura/web/comprador/pago.html`
      Escenarios: E01–E05, E08–E10, E14, E16, E17
      Depende de: T-17
      Estimación: 1 h

- [ ] T-21 Aplicar estilos mínimos
      Archivos: `src/infraestructura/web/comprador/pago.css`
      Escenarios: E01–E05, E14
      Depende de: T-20
      Estimación: 0.5 h

- [ ] T-22 Conectar pantalla de pago con API
      Archivos: `src/infraestructura/web/comprador/pago.js`
      Escenarios: E01–E05, E07–E11, E14, E15, E16, E17
      Depende de: T-19, T-20
      Estimación: 2 h

- [ ] T-23 Validar CU-10 y registrar evidencias
      Archivos: `specs/010-pagar-reserva/validacion.md`
      Escenarios: E01–E17
      Depende de: T-01–T-22; integración CU-08/09/12/13/15 y CU-11 para casos tardíos; verificar reinicio y recuperación del resultado E17
      Estimación: 4 h

## Agrupación de trabajo sugerida (no cambia los IDs ni las dependencias)

- Bloque 1: T-01 a T-04 (dominio y contrato de pasarela).
- Bloque 2: T-05 a T-07 (contratos y DTO).
- Bloque 3: T-08 y T-09 (aplicación; usar dobles temporales si faltan implementaciones, sin inventar contratos).
- Bloque 4: T-10 a T-13 (persistencia; separar T-12 y T-13 si es necesario, comprobar concurrencia real).
- Bloque 5: T-14 y T-15 (adaptadores simulados).
- Bloque 6: T-16 a T-19 (HTTP y composición).
- Bloque 7: T-20 a T-22 (frontend).
- Bloque 8: T-23 (validación).

Total: 23 tareas; 41.75 horas-persona estimadas, sin incluir desarrollo de otros CU ni sandbox real.

Registrar sub-issues con estimación, responsable e iteración 2 bajo el issue del CU-10 (#12, verificar antes de enlazar). Mantener commits por tarea cuando sea posible. Si se agrupan sesiones/commits, documentarlo en `docs/USO_IA.md`. No afirmar que un escenario integrado pasa hasta tener evidencia.
