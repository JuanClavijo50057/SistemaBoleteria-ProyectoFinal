# Tareas: 004 Publicar evento (CU-04)

Entrada: `spec.md` y `plan.md` de esta carpeta; `AGENTS.md`, `docs/arquitectura.md`, `docs/vistas/03-desarrollo.md` y `prompts/3-descomponer.md`.

Estado: propuesta para revisión del gerente de planeación. Las estimaciones son horas-persona; todas las tareas tienen un único archivo y un máximo de 4 horas. Los escenarios abreviados E01–E08 corresponden a CU-04-E01–CU-04-E08 de `spec.md`.

- [x] T-01 Implementar la transición Evento.publicar
      Archivos: `src/domain/evento.py`
      Escenarios: E01, E02, E03, E04, E06, E08
      Depende de: ninguna
      Estimación: 1 h
      Alcance: `publicar(cantidadLocalidades, ahora)` exige, en este orden, estado BORRADOR, instante anterior al inicio y al menos una localidad; si algo falla lanza `ValueError` y el estado no cambia. Reutiliza `estaEnBorrador()` y `ventaCerrada(ahora)`. No modifica ningún otro dato.

- [ ] T-02 Documentar la publicación atómica en el puerto RepositorioEvento
      Archivos: `src/application/puertos/repositorio_evento.py`
      Escenarios: E01, E02, E03, E04
      Depende de: ninguna
      Estimación: 0,25 h
      Alcance: Misma firma. El contrato de `guardar` indica que, si el evento llega PUBLICADO con `estado_esperado=BORRADOR`, se cambia solo el estado, de forma atómica y solo si sigue en BORRADOR y tiene alguna localidad.

- [ ] T-03 Agregar EventoSalida.desde_evento
      Archivos: `src/application/dto/evento_salida.py`
      Escenarios: E01, E02
      Depende de: ninguna
      Estimación: 0,5 h
      Alcance: `desde_evento(evento)` construye el DTO con los nombres de tipo "Concierto", "Obra de teatro" y "Conferencia".

- [ ] T-04 Usar desde_evento en RegistrarEditarEvento
      Archivos: `src/application/registrar_editar_evento.py`
      Escenarios: E06
      Depende de: T-03
      Estimación: 0,5 h
      Alcance: Reemplazar `_a_salida` y `_NOMBRES_TIPO` por `EventoSalida.desde_evento`. El comportamiento de CU-02 no cambia, incluido el rechazo de editar fuera de BORRADOR.

- [ ] T-05 Implementar el caso de uso PublicarEvento
      Archivos: `src/application/publicar_evento.py`
      Escenarios: E01, E02, E03, E04, E05, E07, E08
      Depende de: T-01, T-02, T-03
      Estimación: 1,5 h
      Alcance: Inyectar RepositorioEvento, RepositorioLocalidad y Reloj. `publicar(id) -> EventoSalida`: identificador obligatorio; evento inexistente es `LookupError`; contar `obtenerTodos(eventoId=...)`; llamar `evento.publicar(cantidad, reloj.ahora())` y `guardar(evento, estado_esperado=BORRADOR)`. No invocar otros CU.

- [ ] T-06 Publicar de forma atómica en el repositorio de eventos de Supabase
      Archivos: `src/infraestructura/repositorios/repositorio_evento_supabase.py`
      Escenarios: E01, E02, E03, E04, E06
      Depende de: T-02
      Estimación: 3 h
      Alcance: Cuando el evento llega PUBLICADO, en una transacción: bloquear la fila del evento (`FOR UPDATE`), comprobar que siga en BORRADOR y que exista alguna localidad, y actualizar solo `estado`. Estado cambiado o sin localidades: `ValueError`; inexistencia: `LookupError`; fallo de acceso: `RuntimeError`. La edición de CU-02 no cambia.

- [ ] T-07 Exponer la ruta de publicación en RouterAdministracion
      Archivos: `src/infraestructura/web/router_administracion.py`
      Escenarios: E01, E02, E03, E04, E08
      Depende de: T-05
      Estimación: 1 h
      Alcance: Recibir `PublicarEvento` y exponer `POST /admin/eventos/{id}/publicar` (200) con `_ejecutar` y `EventoRespuesta`; errores 404, 422 y 503. Las demás rutas no cambian.

- [ ] T-08 Ampliar el Composition Root
      Archivos: `src/infraestructura/composicion.py`
      Escenarios: E01, E08
      Depende de: T-05, T-06, T-07
      Estimación: 0,5 h
      Alcance: Construir `PublicarEvento` con los repositorios y el reloj existentes e inyectarlo en el router. Sin variables nuevas.

- [ ] T-09 Agregar el botón «Publicar» en la pantalla de eventos
      Archivos: `src/infraestructura/web/organizador/eventos.html`
      Escenarios: E01
      Depende de: T-08
      Estimación: 0,25 h
      Alcance: Botón junto al enlace de localidades, oculto mientras no haya un evento cargado.

- [ ] T-10 Conectar el botón «Publicar» con la API
      Archivos: `src/infraestructura/web/organizador/eventos.js`
      Escenarios: E01, E02, E03, E04, E08
      Depende de: T-08, T-09
      Estimación: 1 h
      Alcance: Mostrar el botón con un evento cargado y ocultarlo al reiniciar; enviar el POST, actualizar el estado mostrado si se publica y mostrar el mensaje del servidor si se rechaza. La pantalla no decide reglas.

- [ ] T-11 Validar CU-04 y registrar evidencias
      Archivos: `specs/004-publicar-evento/validacion.md`
      Escenarios: E01, E02, E03, E04, E05, E06, E07, E08
      Depende de: T-04, T-10
      Estimación: 3 h
      Alcance: Ejecutar manualmente cada escenario y ejemplo. Para E04, fijar los estados en la base de desarrollo; para E08, reiniciar con cada `RELOJ_INSTANTE_INICIAL`. Verificar QA-13 (cero importaciones prohibidas). La cartelera y las reservas de E03 y E05 quedan pendientes de CU-07 y CU-08; no darlas por aprobadas. Registrar resultados reales y dejar explícita la integración pendiente con CU-01.

## Cierre de planeación

- Total: 11 tareas; 12,5 horas-persona estimadas, incluyendo la validación.
- T-07 cambia el constructor del router: la aplicación no arranca hasta completar T-08.
- No hay tareas de `.env.example`, esquema de base de datos, dependencias, estilos ni datos de demostración: el plan no los pide.
- Pendientes ya declarados en el plan: CU-01 sin integrar, `Reloj` no listado para Administración en la vista de desarrollo, y cartelera y reservas sin construir (CU-07, CU-08). No se modifica `docs/` en esta fase.
- Una tarea por sesión, un commit por tarea tras revisión humana. El gerente de planeación registra cada tarea como sub-issue del CU-04 con estimación, responsable e iteración. No se han asignado responsables ni modificado GitHub.
- Detenerse para revisión. No implementar ni generar `validacion.md` hasta ejecutar las fases respectivas.
