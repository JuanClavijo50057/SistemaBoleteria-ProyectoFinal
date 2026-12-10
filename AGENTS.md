# AGENTS.md: Sistema de Boletería para los eventos culturales de la universidad

> Ningún agente lee este archivo por su cuenta: se le entrega al inicio de cada
> sesión con el mensaje de arranque (`prompts/0-arranque.md`).
> Es corto a propósito: enlaza a `docs/` en lugar de copiar su contenido.

## Fuentes de verdad

- `docs/arquitectura.md`: mapa de la arquitectura (estilo y regla de dependencia, stack, resolución de drivers, vistas, índice de ADR en §6, contexto en §7, casos de uso primarios en §8 y deuda técnica en §9). Se lee primero.
- `docs/vision.md`: objetivos (OB), restricciones (RT), reglas de negocio (RN, §5) y supuestos (S).
- `docs/drivers.md`: catálogo de casos de uso (CU, §2), prioridad (§3), casos primarios (§4), escenarios de calidad (QA, §5) y preocupaciones (AC, §7).
- `docs/adr/`: decisiones ADR-001 a ADR-011. El índice está en `arquitectura.md` §6.
- `docs/vistas/`: 4+1. Las más usadas: `01-logica.md` (entidades y estados), `03-desarrollo.md` (capas, rutas, puertos, adaptadores y vista de usos) y `05-escenarios.md` (índice de secuencias en `docs/diagramas/secuencias/`).
- `specs/NNN-nombre/`: una carpeta por caso de uso, con `spec.md`, `plan.md`, `tasks.md` y `validacion.md`. NNN es el número del CU (CU-08 → `specs/008-reservar-boletas/`); el nombre exacto está en la columna "Se especifica en" de drivers.md §2.
- Si el código contradice una especificación, gana la especificación.
- Si la especificación parece incorrecta o incompleta: detenerse y preguntar. No suponer.

## Arquitectura

- Estilo: Clean Architecture (ADR-001, `arquitectura.md` §2). Núcleo = `domain` + `application`.
- Capas en `src/`, con dependencias solo hacia adentro: `infraestructura/` → `application/` → `domain/`. Los nombres de carpetas y componentes son los de `docs/vistas/03-desarrollo.md`.
  - `domain/`: entidades, estados y reglas (Evento, Localidad, Comprador, Tarifa, Reserva, Pago, Boleta). No importa nada externo.
  - `application/`: casos de uso CU-01 a CU-16 y puertos en `application/puertos/`.
  - `infraestructura/`: adaptadores de entrada (routers FastAPI, webhook de la pasarela, tarea periódica) y de salida (repositorios Supabase, pasarelas, mensajería, SIA, relojes, generador de boletas).
- Regla de dependencia (QA-13): ningún archivo de `domain/` ni de `application/` importa `infraestructura/`, FastAPI, Pydantic, Supabase, `qrcode`, SDK de pasarelas o de correo, ni lee `os.environ`.
- Puertos (vista de desarrollo): `RepositorioEvento`, `RepositorioLocalidad`, `RepositorioComprador`, `RepositorioReserva`, `RepositorioBoleta`, `RepositorioPago`, `PasarelaPago` (ADR-006), `ServicioMensajeria` y `ConsultaAcademica` (ADR-007), `Reloj` (ADR-008) y `GeneradorBoleta` (ADR-010).
- Composición: un único Composition Root, fuera del núcleo, lee `.env`, valida que el adaptador pedido exista y lo inyecta (ADR-009). Cambiar de pasarela, mensajería, SIA o reloj = cambiar `.env`, nunca código.
- Tiempo: ningún caso de uso ni entidad lee la hora del sistema; la hora llega de `Reloj.ahora()` (RelojSistema o RelojControlable, ADR-008).
- Persistencia: Supabase / PostgreSQL (ADR-004). Transacciones y bloqueo pesimista de la localidad viven en los adaptadores de repositorio; las llamadas a pasarela, SIA o mensajería se hacen fuera del bloqueo (ADR-005). Al reservar, asignar el descuento o confirmar tarde se bloquea antes al comprador, siempre en el orden comprador → localidad (ADR-011).
- Pasarelas: Mercado Pago Colombia y Wompi, normalizadas a APROBADO, RECHAZADO o PENDIENTE, con idempotencia (ADR-006, ADR-007). Mensajería: SMTP o simulada. SIA: siempre simulado.
- Frontend: HTML + CSS + JavaScript sin framework, para organizador y comprador (ADR-003). El navegador no tiene la última palabra sobre ninguna regla de negocio: solo captura datos y muestra resultados.
- Casos de uso que usan otros casos de uso: solo los de la "vista de usos" de `03-desarrollo.md`. Ningún ciclo.
- No se usa ninguna tecnología, librería o componente que no esté en un ADR o en el `plan.md` de la funcionalidad.

## Reglas de negocio que no se reinterpretan

- Cupo disponible = aforo − boletas pagadas − boletas en reservas vigentes; nunca se aparta ni se vende por encima (OB-01, QA-01).
- Comprador por documento, sin contraseña; máximo 4 boletas por evento sumando vigentes y pagadas (RN-02, S-01, S-09).
- Reserva: un evento, una localidad, de 1 a 4 boletas, 10 minutos aunque el pago esté pendiente (RN-03).
- Pago pendiente bloquea otro intento sobre la misma reserva; rechazado permite reintentar dentro del plazo (QA-06, ADR-006).
- Confirmación tardía: confirma si hay cupo, el evento sigue vigente, no se superan las 4 boletas ni se repite el descuento; si no, reembolsa y notifica (QA-07, CU-11, ADR-011).
- Descuento: 50 % estudiante, 30 % egresado, el mayor si es ambos, solo a una boleta por evento (RN-04). Montos enteros en COP redondeados al peso (S-08).
- Desde la hora de inicio del evento no hay reservas ni pagos (RN-01, QA-05).
- Si existe una duda sobre una regla, se consulta `docs/vision.md` §5 y `docs/drivers.md`; si no lo resuelven, se pregunta.

## Convenciones de código

- Lenguaje: Python con FastAPI (ADR-002). Frontend en HTML, CSS y JavaScript (ADR-003).
- Una clase por archivo.
- DTO en la entrada y en la salida de los casos de uso. Los esquemas HTTP (Pydantic) viven solo en `infraestructura/`.
- Nombres de clases, atributos, métodos y estados en español, como aparecen en la vista lógica (`01-logica.md`) y en la vista de desarrollo (`03-desarrollo.md`).
- Clean Code y SOLID.
- `.env` nunca se versiona; toda variable nueva se documenta en `.env.example`.
- Los adaptadores simulados escriben sus mensajes en consola o en un archivo de registro.
- No se piden pruebas automatizadas: la validación se hace escenario por escenario en `validacion.md`.

## Forma de trabajar

- Una fase o una tarea por sesión.
- Ejecutar solo lo que pide el prompt de la fase indicada; no adelantar fases.
- Implementar una sola tarea de `tasks.md` a la vez.
- Al terminar: listar los archivos creados o cambiados, marcar la tarea y detenerse.
- El agente no hace commits ni push. La persona revisa el cambio y hace el commit con el CU y la tarea en el mensaje (por ejemplo, `CU-08 T-03: ...`). Si el comportamiento cambia, `spec.md` se actualiza en el mismo commit.
- No inventar requisitos: lo que no esté en `spec.md` se pregunta.
- Si un cambio rompe la regla de dependencia o contradice un ADR: avisar y detenerse. Se corrige el código o se escribe un ADR nuevo; nunca se deja la contradicción.
- Si una solución deja deuda técnica (un atajo, algo simulado, algo pendiente), decirlo al terminar para que la persona la registre en `arquitectura.md` §9.
- No modificar archivos de `docs/` salvo que la persona lo pida.
