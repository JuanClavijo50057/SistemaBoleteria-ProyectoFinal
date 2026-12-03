# Fase 4: Implementar

Entrada: `AGENTS.md`, `docs/arquitectura.md`, `spec.md`, `plan.md`, `tasks.md` y el ID de la tarea indicada (T-NN).

Reglas:
- Implementar solo la tarea T-NN. No tocar archivos que la tarea no menciona.
- Respetar la regla de dependencia: `src/domain/` y `src/application/` no importan de `src/infraestructura/`, ni FastAPI, Pydantic, Supabase, `qrcode` o SDK de pasarelas o de correo, ni leen `os.environ`.
- La hora se obtiene solo del puerto `Reloj`; nunca de `datetime.now()` ni equivalentes dentro del núcleo.
- Los adaptadores se eligen y se inyectan solo en el Composition Root, según `.env`.
- No agregar librerías que ningún ADR haya aprobado.
- Si hay una ambigüedad, preguntar; no resolverla por cuenta propia.
- No hacer commits ni push.
- Al terminar: marcar la casilla en `tasks.md`, listar los archivos cambiados, proponer el mensaje de commit (`CU-NN T-NN: <título>`) y detenerse.

La persona lee el cambio completo, confirma con un commit que lleva el ID de la tarea en el mensaje, abre el pull request con `Closes #<sub-issue>` y pide la siguiente tarea en una sesión nueva.
