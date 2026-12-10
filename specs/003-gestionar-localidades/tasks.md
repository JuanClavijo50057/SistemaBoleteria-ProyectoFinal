# Tareas: 003 Gestionar localidades del evento en borrador (CU-03)

Entrada: `spec.md` y `plan.md` de esta carpeta; `AGENTS.md`, `docs/arquitectura.md`, `docs/vistas/03-desarrollo.md` y `prompts/3-descomponer.md`.

Estado: propuesta para revisión del gerente de planeación. Las estimaciones son horas-persona; todas las tareas tienen un único archivo y un máximo de 4 horas. Los escenarios abreviados E01–E11 corresponden a CU-03-E01–CU-03-E11 de `spec.md`.

- [x] T-01 Implementar Localidad y sus invariantes
      Archivos: `src/domain/localidad.py`
      Escenarios: E01, E02, E03, E06, E07, E08, E09, E10
      Depende de: ninguna
      Estimación: 2 h
      Alcance: Datos id, eventoId, nombre, aforo y precioBoleta. Nombre obligatorio y sin espacios al inicio ni al final; aforo entero ≥ 1; precio entero ≥ 0 (rechazar `bool` y decimales). `editar(...)` valida todo antes de asignar. `tieneNombreEquivalenteA` compara con `strip().casefold()`. Sin métodos de cupo.

- [x] T-02 Definir puerto RepositorioLocalidad
      Archivos: `src/application/puertos/repositorio_localidad.py`
      Escenarios: E01, E02, E03, E04, E05, E08, E09
      Depende de: T-01
      Estimación: 1 h
      Alcance: `buscarPorId(id)`, `obtenerTodos(*, eventoId=None)`, `guardar(localidad, *, estado_evento_esperado, es_nueva)` y `eliminar(id, *, estado_evento_esperado)`.

- [ ] T-03 Definir DTO LocalidadEntrada
      Archivos: `src/application/dto/localidad_entrada.py`
      Escenarios: E01, E02, E03, E06, E07, E08
      Depende de: ninguna
      Estimación: 0,5 h
      Alcance: eventoId, nombre, aforo, precio e id (solo al modificar). Sin Pydantic.

- [ ] T-04 Definir DTO LocalidadSalida
      Archivos: `src/application/dto/localidad_salida.py`
      Escenarios: E01, E02, E03, E08, E10
      Depende de: ninguna
      Estimación: 0,5 h
      Alcance: id, eventoId, nombre, aforo y precio.

- [ ] T-05 Implementar consulta y alta en GestionarLocalidades
      Archivos: `src/application/gestionar_localidades.py`
      Escenarios: E01, E02, E05, E06, E08, E09, E10, E11
      Depende de: T-01, T-02, T-03, T-04
      Estimación: 2 h
      Alcance: Inyectar RepositorioEvento, RepositorioLocalidad y Reloj. Guarda común: evento existente, `estaEnBorrador()` y no `ventaCerrada(reloj.ahora())`. `agregar` genera UUID textual, rechaza nombre equivalente y guarda con estado esperado BORRADOR y `es_nueva=True`. `consultar` exige solo que el evento exista.

- [ ] T-06 Completar modificación y eliminación en GestionarLocalidades
      Archivos: `src/application/gestionar_localidades.py`
      Escenarios: E03, E04, E05, E07, E08, E09, E11
      Depende de: T-05
      Estimación: 2 h
      Alcance: Aplicar la guarda común y exigir que la localidad pertenezca al evento. `modificar` rechaza el nombre de otra localidad (acepta conservar el propio), llama a `editar` y guarda con `es_nueva=False`. `eliminar` borra con estado esperado BORRADOR. No invocar otros CU.

- [ ] T-07 Crear esquema relacional de localidades
      Archivos: `src/infraestructura/repositorios/esquema_localidades.sql`
      Escenarios: E01, E02, E06, E07, E09, E10
      Depende de: T-01
      Estimación: 1 h
      Alcance: Crear la tabla `localidades` (columnas y CHECK del plan, FK a `eventos`) y el índice único `(evento_id, lower(nombre))`, sin borrar datos. Ejecutarlo en Supabase de desarrollo después de `esquema_eventos.sql`.

- [ ] T-08 Implementar lectura del repositorio de localidades en Supabase
      Archivos: `src/infraestructura/repositorios/repositorio_localidad_supabase.py`
      Escenarios: E01, E02, E03, E04, E05, E09
      Depende de: T-02, T-07
      Estimación: 2 h
      Alcance: Conexión inyectada, `buscarPorId` y `obtenerTodos` con Psycopg 3 y SQL parametrizado; reconstruir `Localidad`; fallos de acceso a `RuntimeError`.

- [ ] T-09 Completar escritura condicionada del repositorio de localidades
      Archivos: `src/infraestructura/repositorios/repositorio_localidad_supabase.py`
      Escenarios: E01, E02, E03, E04, E05, E09, E10, E11
      Depende de: T-08
      Estimación: 3 h
      Alcance: `guardar` y `eliminar` en una transacción que bloquea la fila del evento (`FOR SHARE`) y comprueba el estado esperado. Traducir nombre repetido, número fuera de rango y estado cambiado a `ValueError`; inexistencia a `LookupError`. Una modificación fallida nunca inserta.

- [ ] T-10 Definir esquema HTTP LocalidadSolicitud
      Archivos: `src/infraestructura/web/localidad_solicitud.py`
      Escenarios: E01, E03, E06, E07, E10
      Depende de: T-03
      Estimación: 0,75 h
      Alcance: `nombre: str`, `aforo: StrictInt`, `precio: StrictInt`, `extra="forbid"` y conversión a `LocalidadEntrada`.

- [ ] T-11 Definir esquema HTTP LocalidadRespuesta
      Archivos: `src/infraestructura/web/localidad_respuesta.py`
      Escenarios: E01, E02, E03, E10
      Depende de: T-04
      Estimación: 0,5 h
      Alcance: JSON de salida y construcción desde `LocalidadSalida`.

- [ ] T-12 Ampliar RouterAdministracion con las rutas de localidades
      Archivos: `src/infraestructura/web/router_administracion.py`
      Escenarios: E01, E02, E03, E04, E05, E06, E07, E09, E10, E11
      Depende de: T-06, T-10, T-11
      Estimación: 2,5 h
      Alcance: Recibir `GestionarLocalidades` y exponer GET (200), POST (201), PUT (200) y DELETE (204) bajo `/admin/eventos/{id}/localidades`; errores 404, 422 y 503 como en CU-02. Las rutas de eventos no cambian de comportamiento.

- [ ] T-13 Ampliar el Composition Root
      Archivos: `src/infraestructura/composicion.py`
      Escenarios: E01, E11
      Depende de: T-09, T-12
      Estimación: 1 h
      Alcance: Un solo reloj compartido por CU-02 y CU-03; construir el repositorio y el caso de uso nuevos e inyectarlos en el router. Sin variables nuevas.

- [ ] T-14 Construir la pantalla de localidades
      Archivos: `src/infraestructura/web/organizador/localidades.html`
      Escenarios: E01, E02, E03, E04, E06, E07
      Depende de: T-13
      Estimación: 1 h
      Alcance: Nombre y estado del evento, lista de localidades, formulario de alta y modificación, botón de eliminar y área de mensajes. Aforo y precio como texto con `inputmode="numeric"`. Referenciar `eventos.css` y `localidades.js`.

- [ ] T-15 Añadir estilos de la lista de localidades
      Archivos: `src/infraestructura/web/organizador/eventos.css`
      Escenarios: E01, E02
      Depende de: T-14
      Estimación: 0,5 h
      Alcance: Lista y acciones legibles; sin frameworks ni cambios al formulario de eventos.

- [ ] T-16 Conectar la pantalla de localidades con la API
      Archivos: `src/infraestructura/web/organizador/localidades.js`
      Escenarios: E01, E02, E03, E04, E05, E06, E07, E09, E10, E11
      Depende de: T-12, T-13, T-14
      Estimación: 2,5 h
      Alcance: Leer `?evento=<id>`, obtener el evento y sus localidades y enviar POST, PUT y DELETE. Aforo y precio se envían como número si son enteros exactos y, si no, como texto. Mostrar los mensajes del servidor, que es la autoridad de validación.

- [ ] T-17 Agregar el enlace a localidades en la pantalla de eventos
      Archivos: `src/infraestructura/web/organizador/eventos.html`
      Escenarios: E01
      Depende de: T-14
      Estimación: 0,25 h
      Alcance: Enlace, oculto mientras no haya un evento recuperado.

- [ ] T-18 Activar el enlace con el evento recuperado
      Archivos: `src/infraestructura/web/organizador/eventos.js`
      Escenarios: E01
      Depende de: T-17
      Estimación: 0,5 h
      Alcance: Apuntar a `localidades.html?evento=<id>` al registrar o recuperar un evento.

- [ ] T-19 Validar CU-03 y registrar evidencias
      Archivos: `specs/003-gestionar-localidades/validacion.md`
      Escenarios: E01, E02, E03, E04, E05, E06, E07, E08, E09, E10, E11
      Depende de: T-15, T-16, T-18
      Estimación: 3,5 h
      Alcance: Ejecutar manualmente cada escenario y ejemplo. Para E05, fijar los estados en la base de desarrollo; para E11, reiniciar con cada `RELOJ_INSTANTE_INICIAL`. Verificar QA-13 (cero importaciones prohibidas). Registrar resultados reales; no afirmar aprobación de lo no ejecutado y dejar explícita la integración pendiente con CU-01.

## Cierre de planeación

- Total: 19 tareas; 27 horas-persona estimadas, incluyendo la validación.
- Las tareas T-05/T-06 y T-08/T-09 se dividen deliberadamente por operación dentro de la misma clase, sin crear componentes adicionales.
- No hay tareas de `.env.example`, dependencias ni datos de demostración: el plan no añade variables, librerías ni seed.
- Pendientes ya declarados en el plan: tabla `localidades` sin ADR, `Reloj` no listado para Administración en la vista de desarrollo, CU-01 sin integrar y CU-04 deberá bloquear la fila del evento antes de contar localidades. No se modifica `docs/` en esta fase.
- Una tarea por sesión, un commit por tarea tras revisión humana. El gerente de planeación registra cada tarea como sub-issue del CU-03 con estimación, responsable e iteración. No se han asignado responsables ni modificado GitHub.
- Detenerse para revisión. No implementar ni generar `validacion.md` hasta ejecutar las fases respectivas.
