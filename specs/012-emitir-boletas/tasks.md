# Tareas: 012 Emitir boletas con QR (CU-12)

E01 a E18 son los escenarios CU-12-E01 a CU-12-E18. Las horas son estimaciones de persona. Los datos de demostración que falten para validar se crean fuera del repositorio, porque `plan.md` no nombra ningún archivo para ellos.

- [x] T-01 Definir EstadoBoleta
      Archivos: `src/domain/estado_boleta.py`
      Escenarios: E01
      Depende de: ninguna
      Estimación: 0.5 h

- [x] T-02 Implementar Boleta, sus invariantes y el reparto de valores
      Archivos: `src/domain/boleta.py`
      Escenarios: E01–E03, E05, E09
      Depende de: T-01
      Estimación: 2 h

- [x] T-03 Definir puerto RepositorioBoleta
      Archivos: `src/application/puertos/repositorio_boleta.py`
      Escenarios: E01, E07–E10, E15
      Depende de: T-02
      Estimación: 0.75 h

- [x] T-04 Definir puerto GeneradorBoleta
      Archivos: `src/application/puertos/generador_boleta.py`
      Escenarios: E01, E09, E10, E12, E14, E15
      Depende de: ninguna
      Estimación: 0.5 h

- [x] T-05 Definir DTO EmisionSalida
      Archivos: `src/application/dto/emision_salida.py`
      Escenarios: E06, E07, E10, E11
      Depende de: ninguna
      Estimación: 0.5 h

- [x] T-06 Implementar la emisión en EmitirBoletas (Flujo, pasos 2 a 6)
      Archivos: `src/application/emitir_boletas.py`
      Escenarios: E01–E10, E12, E15
      Depende de: T-02–T-05
      Estimación: 3 h

- [x] T-07 Marcar la emisión verificada y enviar las boletas (Flujo, pasos 7 y 8)
      Archivos: `src/application/emitir_boletas.py`
      Escenarios: E01, E04, E05, E07, E08, E11
      Depende de: T-06
      Estimación: 1.5 h

- [x] T-08 Implementar el reintento de emisiones pendientes
      Archivos: `src/application/emitir_boletas.py`
      Escenarios: E10, E16, E17
      Depende de: T-07
      Estimación: 1.5 h

- [x] T-09 Agregar boletasEnviadas a PagoSalida
      Archivos: `src/application/dto/pago_salida.py`
      Escenarios: E11
      Depende de: ninguna
      Estimación: 0.5 h

- [x] T-10 Actualizar la spec de CU-10: emisión y envío por separado
      Archivos: `specs/010-pagar-reserva/spec.md`
      Escenarios: E10, E11
      Depende de: ninguna; va en el mismo commit que T-11
      Estimación: 0.5 h

- [x] T-11 Adaptar PagarReserva al resultado de CU-12 y sus mensajes
      Archivos: `src/application/pagar_reserva.py`
      Escenarios: E01, E10, E11
      Depende de: T-07, T-09, T-10
      Estimación: 2 h

- [x] T-12 Crear el esquema relacional de boletas
      Archivos: `src/infraestructura/repositorios/esquema_boletas.sql`
      Escenarios: E01, E07–E10, E12
      Depende de: T-03; esquema de reservas aplicado en Supabase
      Estimación: 1 h

- [x] T-13 Implementar consultas y eliminación en el repositorio de boletas
      Archivos: `src/infraestructura/repositorios/repositorio_boleta_supabase.py`
      Escenarios: E07, E09, E15
      Depende de: T-03, T-12
      Estimación: 1.5 h

- [x] T-14 Implementar el guardado atómico de la emisión
      Archivos: `src/infraestructura/repositorios/repositorio_boleta_supabase.py`
      Escenarios: E01, E02, E08–E10, E12
      Depende de: T-13
      Estimación: 2.5 h

- [x] T-15 Agregar la librería de QR
      Archivos: `requirements.txt`
      Escenarios: E01, E05
      Depende de: ninguna
      Estimación: 0.5 h

- [ ] T-16 Implementar GeneradorBoletaQR
      Archivos: `src/infraestructura/boletas/generador_boleta_qr.py`
      Escenarios: E01, E05, E12, E14
      Depende de: T-04, T-15
      Estimación: 1.5 h

- [ ] T-17 Agregar boletasEnviadas a la respuesta HTTP
      Archivos: `src/infraestructura/web/pago_respuesta.py`
      Escenarios: E11
      Depende de: T-09
      Estimación: 0.5 h

- [ ] T-18 Implementar TareaEmision
      Archivos: `src/infraestructura/tareas/tarea_emision.py`
      Escenarios: E16, E17
      Depende de: T-08
      Estimación: 1.5 h

- [ ] T-19 Integrar CU-12 en el Composition Root
      Archivos: `src/infraestructura/composicion.py`
      Escenarios: E01, E11, E13, E16–E18
      Depende de: T-11, T-14, T-16–T-18
      Estimación: 3 h

- [ ] T-20 Documentar el intervalo de reintento
      Archivos: `.env.example`
      Escenarios: E16–E18
      Depende de: T-19
      Estimación: 0.5 h

- [ ] T-21 Mostrar emisión y envío en la pantalla de pago
      Archivos: `src/infraestructura/web/comprador/pago.js`
      Escenarios: E10, E11, E13
      Depende de: T-17, T-19
      Estimación: 1 h

- [ ] T-22 Validar CU-12 y registrar evidencias
      Archivos: `specs/012-emitir-boletas/validacion.md`
      Escenarios: E01–E18
      Depende de: T-01–T-21; esquemas de reservas, pagos y boletas aplicados en Supabase
      Estimación: 4 h

## Dependencias de otros casos de uso

No bloquean T-01 a T-21. En T-22 quedan parciales o pendientes: E01, E06 y E11 (CU-13), E04 (CU-11) y E13 (CU-07, CU-08, CU-09 y CU-13).

Total: 22 tareas; 30.75 horas estimadas.
