# Tareas: 002 Registrar y editar evento en borrador (CU-02)

Entrada: `spec.md` y `plan.md` aprobados de esta carpeta; `AGENTS.md`, `docs/arquitectura.md`, `docs/vistas/03-desarrollo.md` y `prompts/3-descomponer.md`.

Estado: propuesta para revisión del gerente de planeación. Las estimaciones son horas-persona; todas las tareas tienen un único archivo y un máximo de 4 horas. Los escenarios abreviados E01–E09 corresponden a CU-02-E01–CU-02-E09 de `spec.md`. Revisar si los archivos compartidos ya existen en una rama de trabajo; reutilizarlos sin duplicar componentes.

- [x] T-01 Definir EstadoEvento
      Archivos: `src/domain/estado_evento.py`
      Escenarios: E01, E02, E03, E04, E06
      Depende de: ninguna
      Estimación: 0,5 h
      Alcance: Definir BORRADOR, PUBLICADO, CANCELADO, FINALIZADO y ELIMINADO. No implementar transiciones de otros CU.

- [x] T-02 Implementar Evento y sus invariantes
      Archivos: `src/domain/evento.py`
      Escenarios: E01, E02, E04, E05, E06, E07, E08, E09
      Depende de: T-01
      Estimación: 2,5 h
      Alcance: Definir la entidad abstracta y sus datos; validar nombre/lugar, fecha/hora y edición exclusiva en BORRADOR. Interpretar el inicio con America/Bogota, convertir a UTC y comparar estrictamente con ahora recibido. Permitir reconstruir eventos existentes sin exigir que su inicio histórico sea futuro; aplicar la validación temporal al registrar o editar. Conservar las operaciones de consulta del estado e inicio de la vista lógica.

- [x] T-03 Implementar Concierto
      Archivos: `src/domain/concierto.py`
      Escenarios: E01, E02, E06
      Depende de: T-02
      Estimación: 0,5 h
      Alcance: Crear el tipo concreto Concierto heredando las reglas de Evento, sin duplicarlas.

- [x] T-04 Implementar ObraTeatro
      Archivos: `src/domain/obra_teatro.py`
      Escenarios: E01, E02, E06
      Depende de: T-02
      Estimación: 0,5 h
      Alcance: Crear el tipo concreto ObraTeatro heredando las reglas de Evento.

- [x] T-05 Implementar Conferencia
      Archivos: `src/domain/conferencia.py`
      Escenarios: E01, E02, E06
      Depende de: T-02
      Estimación: 0,5 h
      Alcance: Crear el tipo concreto Conferencia heredando las reglas de Evento.

- [x] T-06 Definir puerto RepositorioEvento
      Archivos: `src/application/puertos/repositorio_evento.py`
      Escenarios: E01, E02, E04, E06, E08, E09
      Depende de: T-01, T-02
      Estimación: 1 h
      Alcance: Definir buscarPorId, obtenerTodos, guardar y eliminar. Precisar guardar(evento, *, estado_esperado=None): inserción sin estado esperado, actualización condicionada al estado BORRADOR cuando se indica; sin inserción de reemplazo al fallar.

- [x] T-07 Definir puerto Reloj
      Archivos: `src/application/puertos/reloj.py`
      Escenarios: E06, E07, E08
      Depende de: ninguna
      Estimación: 0,5 h
      Alcance: Definir ahora() con retorno de un instante consciente de zona horaria en UTC. Reutilizable en los próximos CU.

- [x] T-08 Definir DTO EventoEntrada
      Archivos: `src/application/dto/evento_entrada.py`
      Escenarios: E01, E02, E05, E06, E09
      Depende de: ninguna
      Estimación: 0,5 h
      Alcance: Definir los cinco datos del evento y el id para edición cuando corresponda; no aceptar estado editable ni depender de Pydantic.

- [x] T-09 Definir DTO EventoSalida
      Archivos: `src/application/dto/evento_salida.py`
      Escenarios: E01, E02, E03, E06
      Depende de: T-01
      Estimación: 0,5 h
      Alcance: Definir id, tipo, nombre, fecha, horaInicio, lugar y estado; sin dependencias HTTP.

- [x] T-10 Implementar registro en RegistrarEditarEvento
      Archivos: `src/application/registrar_editar_evento.py`
      Escenarios: E01, E03, E05, E06, E07
      Depende de: T-03, T-04, T-05, T-06, T-07, T-08, T-09
      Estimación: 2 h
      Alcance: Inyectar los puertos, validar el tipo, generar UUID textual en aplicación, obtener ahora y crear el evento BORRADOR sin localidades. Guardar solo tras validar; devolver DTO de salida.

- [x] T-11 Completar recuperación y edición en RegistrarEditarEvento
      Archivos: `src/application/registrar_editar_evento.py`
      Escenarios: E02, E04, E06, E08, E09
      Depende de: T-10
      Estimación: 2,5 h
      Alcance: Recuperar por id y coordinar la edición. Validar BORRADOR, tipo, datos y fecha futura antes de guardar con estado esperado. Si cambia el tipo, reconstruirlo con el mismo id y conservar asociaciones; rechazar sin escrituras si falla. No invocar otros CU.

- [x] T-12 Registrar dependencias de ejecución
      Archivos: `requirements.txt`
      Escenarios: E01, E02, E06, E07
      Depende de: T-11
      Estimación: 0,5 h
      Alcance: Registrar fastapi, uvicorn, psycopg[binary], python-dotenv y tzdata con versiones comprobadas en el entorno de implementación. No agregar ORM ni otras librerías.

- [x] T-13 Proteger archivos locales y secretos
      Archivos: `.gitignore`
      Escenarios: E06
      Depende de: T-11
      Estimación: 0,25 h
      Alcance: Excluir .env, entorno virtual y cachés de Python sin excluir .env.example. Conservar reglas existentes.

- [x] T-14 Crear esquema relacional de eventos
      Archivos: `src/infraestructura/repositorios/esquema_eventos.sql`
      Escenarios: E01, E02, E04, E05, E09
      Depende de: T-01, T-02
      Estimación: 1 h
      Alcance: Crear tabla eventos con los siete campos y restricciones del plan, sin destruir datos; ejecutar el script en Supabase de desarrollo. Sin tabla de localidades ni CHECK basado en el reloj del servidor.

- [x] T-15 Implementar lectura e inserción del repositorio Supabase
      Archivos: `src/infraestructura/repositorios/repositorio_evento_supabase.py`
      Escenarios: E01, E02, E03, E05, E06
      Depende de: T-06, T-03, T-04, T-05, T-12, T-14
      Estimación: 3 h
      Alcance: Implementar la conexión configurada, consultas parametrizadas, buscarPorId, obtenerTodos e inserción; mapear discriminador a clase concreta, UUID y estado. Recuperar eventos históricos sin revalidar la fecha frente a ahora. No exponer detalles SQL al núcleo.

- [x] T-16 Completar escritura condicionada del repositorio Supabase
      Archivos: `src/infraestructura/repositorios/repositorio_evento_supabase.py`
      Escenarios: E02, E04, E06, E08, E09
      Depende de: T-15
      Estimación: 2 h
      Alcance: Completar guardar con UPDATE condicionado por id y BORRADOR, exigir una fila afectada y confirmar o revertir la transacción. Nunca insertar al fallar una edición. Completar el contrato eliminar del puerto sin exponerlo en CU-02; no implementar flujos de eliminación del evento.

- [x] T-17 Implementar RelojSistema
      Archivos: `src/infraestructura/relojes/reloj_sistema.py`
      Escenarios: E01, E02, E06, E07, E08
      Depende de: T-07
      Estimación: 0,5 h
      Alcance: Entregar el instante actual consciente de zona horaria en UTC, sin trasladar la lectura al núcleo.

- [x] T-18 Implementar RelojControlable
      Archivos: `src/infraestructura/relojes/reloj_controlable.py`
      Escenarios: E06, E07, E08
      Depende de: T-07
      Estimación: 0,75 h
      Alcance: Recibir el instante inicial con zona horaria, normalizar a UTC y permitir fijar el instante en memoria. No crear rutas públicas de control.

- [x] T-19 Definir esquema HTTP EventoSolicitud
      Archivos: `src/infraestructura/web/evento_solicitud.py`
      Escenarios: E01, E02, E05, E09
      Depende de: T-08, T-12
      Estimación: 0,75 h
      Alcance: Representar los cinco datos de entrada según el JSON del plan; interpretar fecha y hora, rechazar formatos inválidos y campos ausentes, sin admitir cambio de estado.

- [x] T-20 Definir esquema HTTP EventoRespuesta
      Archivos: `src/infraestructura/web/evento_respuesta.py`
      Escenarios: E01, E02, E03
      Depende de: T-09, T-12
      Estimación: 0,5 h
      Alcance: Representar el JSON de respuesta con id, tipo, nombre, fecha, horaInicio, lugar y estado.

- [x] T-21 Implementar RouterAdministracion para eventos
      Archivos: `src/infraestructura/web/router_administracion.py`
      Escenarios: E01, E02, E04, E05, E06, E07, E08, E09
      Depende de: T-11, T-19, T-20
      Estimación: 2,5 h
      Alcance: Exponer POST /admin/eventos, GET /admin/eventos/{id} y PUT /admin/eventos/{id}; traducir DTO y errores sin replicar reglas de dominio ni filtrar credenciales. Mantener CU-01 como precondición de acceso; validar aisladamente solo en desarrollo mientras no esté integrado.

- [x] T-22 Documentar configuración inicial
      Archivos: `.env.example`
      Escenarios: E01, E06, E07, E08
      Depende de: T-13
      Estimación: 0,25 h
      Alcance: Documentar DATABASE_URL, RELOJ_ADAPTADOR y RELOJ_INSTANTE_INICIAL con ejemplos sin secretos; modo controlable con instante UTC. No exigir variables de otros CU.

- [x] T-23 Implementar Composition Root
      Archivos: `src/infraestructura/composicion.py`
      Escenarios: E01, E02, E06, E07, E08
      Depende de: T-12, T-13, T-16, T-17, T-18, T-21, T-22
      Estimación: 2 h
      Alcance: Leer y validar configuración; seleccionar reloj, construir repositorio y caso de uso, inyectar en el router y exponer app FastAPI. Servir la interfaz del organizador prevista en el plan; comprobar arranque cuando estén sus archivos. No compartir transacciones globales ni exigir adaptadores de otros CU.

- [x] T-24 Construir formulario del organizador
      Archivos: `src/infraestructura/web/organizador/eventos.html`
      Escenarios: E01, E02, E04, E05, E07, E08, E09
      Depende de: T-23
      Estimación: 1 h
      Alcance: Crear campos, selector de tipo, recuperación por id, edición y área de estado/resultado. Referenciar los archivos JS y CSS previstos.

- [x] T-25 Aplicar estilos mínimos al formulario
      Archivos: `src/infraestructura/web/organizador/eventos.css`
      Escenarios: E01, E02
      Depende de: T-24
      Estimación: 0,5 h
      Alcance: Presentar los campos y mensajes de forma legible; no incorporar frameworks ni dedicar tiempo a diseño visual adicional.

- [x] T-26 Conectar formulario con la API
      Archivos: `src/infraestructura/web/organizador/eventos.js`
      Escenarios: E01, E02, E04, E05, E07, E08, E09
      Depende de: T-21, T-23, T-24
      Estimación: 1,5 h
      Alcance: Enviar POST/PUT y recuperar con GET; mantener id al editar, mostrar los datos y estado devueltos y comunicar rechazos. El servidor es autoridad de validación.

- [x] T-27 Validar CU-02 y registrar evidencias
      Archivos: `specs/002-registrar-editar-evento/validacion.md`
      Escenarios: E01, E02, E03, E04, E05, E06, E07, E08, E09
      Depende de: T-25, T-26
      Estimación: 3 h
      Alcance: Ejecutar manualmente los escenarios y sus ejemplos con el reloj controlable y datos de desarrollo; comprobar persistencia, identidad, rechazos y cero importaciones prohibidas (QA-13). Registrar pasos, resultados reales y evidencias, sin pruebas automatizadas obligatorias. E03 solo se comprueba integralmente al disponer de CU-07 y CU-08: registrar lo comprobado y dejar pendiente la parte no verificable; dejar explícita la integración pendiente con CU-01 si aún no existe. No afirmar aprobación de escenarios no ejecutados.

## Rediseño de la interfaz y consulta de eventos

Tareas añadidas después del cierre de planeación. Por decisión de la persona se implementan en una sola sesión.

- [x] T-28 Listar eventos desde la administración
      Archivos: `src/application/registrar_editar_evento.py`, `src/infraestructura/web/router_administracion.py`
      Escenarios: E10
      Depende de: T-21
      Estimación: 0,5 h
      Alcance: `obtenerTodos()` sin los ELIMINADO y GET /admin/eventos.

- [x] T-29 Crear la base común y los estilos del organizador
      Archivos: `src/infraestructura/web/organizador/comun.js`, `eventos.css`
      Escenarios: E10, E11, E12
      Depende de: T-26
      Estimación: 1 h
      Alcance: Barra lateral, tarjetas, etiquetas de estado, formularios y vista angosta; llamadas a la API y avisos compartidos.

- [x] T-30 Construir la lista de eventos con filtro por estado
      Archivos: `src/infraestructura/web/organizador/eventos.html`, `eventos.js`
      Escenarios: E10, E11, E12
      Depende de: T-28, T-29
      Estimación: 1 h
      Alcance: Tarjetas con Editar o Ver, filtro en la URL y mensajes de lista vacía.

- [x] T-31 Unificar la pantalla del evento
      Archivos: `src/infraestructura/web/organizador/evento.html`, `evento.js`; se eliminan `localidades.html` y `localidades.js`
      Escenarios: E01, E02, E04, E05, E07, E08, E09, E12
      Depende de: T-29
      Estimación: 2 h
      Alcance: Datos, localidades (CU-03) y publicación (CU-04) en una página; solo lectura fuera de BORRADOR.

- [x] T-32 Validar el rediseño
      Archivos: `specs/002-registrar-editar-evento/validacion.md`
      Escenarios: E10, E11, E12
      Depende de: T-30, T-31
      Estimación: 1 h
      Alcance: Recorrer las pantallas y registrar evidencias.

## Cierre de planeación

- Total: 27 tareas; 31,5 horas-persona estimadas, incluyendo validación inicial.
- Las tareas T-10/T-11 y T-15/T-16 se dividen deliberadamente por operación dentro de la misma clase, para respetar el límite de horas sin crear componentes adicionales.
- Los escenarios E03 y la precondición de acceso administrativo tienen dependencias de integración ya declaradas en el plan. No se implementan CU-01, CU-07 ni CU-08 en estas tareas. No hay estimación de trabajo de esos CU en este total.
- No se agregan archivos de seed específicos: el plan no los incluye. Se preparan datos de desarrollo durante la validación manual, sin modificar otros archivos. El seed general del producto sigue pendiente.
- La excepción documental aprobada en el plan (decisiones técnicas sin ADR adicional, multiplicidad Evento–Localidad y dependencia del Reloj) se mantiene como pendiente de regularización; no se modifica `docs/` en CU-02.
- Una tarea por sesión, un commit por tarea tras revisión humana. El gerente de planeación registra cada tarea como sub-issue del CU-02 (#5) con estimación, responsable e iteración. No se han asignado responsables ni modificado GitHub.
- Detenerse para revisión. No implementar ni generar `validacion.md` hasta ejecutar las fases respectivas.
