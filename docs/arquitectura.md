# Arquitectura del sistema de boletería cultural — Universidad de Caldas

## Estado
Iteración 2 en curso. Construidos CU-02, CU-03, CU-04 y CU-15; CU-10 en desarrollo; los demás casos de uso, pendientes.

## 1. Propósito y alcance
Este documento consolida la arquitectura base del sistema de boletería para eventos culturales de la Universidad de Caldas, articulando las decisiones registradas en los `ADR-001` a `ADR-011`, las vistas arquitectónicas y de secuencia del sistema, y la deuda técnica inicial aceptada.

La Iteración 1 consolidó la documentación base (ADR, vistas, normas, roles y este documento). Las especificaciones y la implementación bajo Specification-Driven Development (SDD) se hacen en la Iteración 2, caso de uso por caso de uso (`specs/`).

## 2. Estilo arquitectónico y regla de dependencia
El sistema adopta **Clean Architecture** (`ADR-001`) como estilo arquitectónico principal:

- **Núcleo (`domain` y `application`):** Contiene las entidades, reglas de negocio y casos de uso, así como los puertos (interfaces) hacia el exterior. No depende de frameworks web, bases de datos, pasarelas, reloj del sistema ni librerías de infraestructura.
- **Capa externa (`infraestructura`, composición y vistas web):** Implementa los puertos mediante adaptadores concretos, expone la interfaz web y ensambla las dependencias en un punto único de composición (*Composition Root*).
- **Regla de dependencia:** Las dependencias apuntan exclusivamente hacia adentro (hacia el núcleo). Ningún archivo del núcleo puede importar código de frameworks, adaptadores o infraestructura, lo cual debe verificarse en cada *pull request*.

## 3. Stack tecnológico y configuración
- **Backend:** **FastAPI** en Python (`ADR-002`), actuando como adaptador web/HTTP sobre los casos de uso del núcleo.
- **Frontend:** **HTML + CSS + JavaScript** sin framework frontend (`ADR-003`), cubriendo las dos interfaces web (administrador/organizador y comprador).
- **Base de datos relacional:** **Supabase** (PostgreSQL como DBaaS) (`ADR-004`), accedida mediante adaptadores de repositorio.
- **Configuración y composición:** **Variables de entorno** (documentadas en `.env.example`) leídas en un punto único de composición fuera del núcleo (`ADR-009`), permitiendo intercambiar adaptadores sin modificar el núcleo.

## 4. Resolución de drivers, reglas y flujos clave
- **Persistencia, identidad y concurrencia (`ADR-005`):** Uso de transacciones relacionales ACID con bloqueo pesimista a nivel de fila/localidad en PostgreSQL para evitar sobreventas ante reservas/pagos concurrentes, manteniendo llamadas externas fuera de bloqueos prolongados. El comprador se identifica por su documento de identidad (sin contraseña), conservando sus datos de contacto y respetando el límite máximo de 4 boletas por evento y documento. Para garantizar ese límite y el descuento único, se bloquea primero la fila del comprador y después la de la localidad (`ADR-011`).
- **Modelo de integración con pasarelas (`ADR-006`):** Puerto único de pasarela con estados canónicos (**APROBADO**, **RECHAZADO**, **PENDIENTE**), control de idempotencia por intento/referencia, bloqueo de nuevos intentos conflictivos mientras exista un pago pendiente o aprobado sobre la reserva y, cuando llegue una confirmación aprobada sobre una reserva vencida, confirmación de la compra si todavía hay cupo o reembolso automático si no lo hay, si el evento ya inició o si fue cancelado; también se reembolsa si confirmar superaría el límite de 4 boletas o repetiría el descuento (`ADR-011`).
- **Pasarelas concretas, mensajería y SIA (`ADR-007`):** **Mercado Pago Colombia** y **Wompi** como pasarelas intercambiables por configuración; **correo electrónico gratuito (SMTP / plan gratuito)** junto con un **adaptador simulado** para notificación/entrega de boletas; y un **adaptador SIA simulado** con datos controlados de estudiantes y egresados para el cálculo de tarifas diferenciales.
- **Tiempo y expiración (`ADR-008`):** Puerto de reloj con adaptadores de **reloj del sistema** y **reloj controlable** (para pruebas deterministas), combinando expiración al consultar/reservar/confirmar con un proceso periódico para reservas de 10 minutos y el cierre de venta al inicio del evento.
- **Emisión de boletas (`ADR-010`):** Generación de código único aleatorio no consecutivo y generación local gratuita de código/imagen QR detrás de un puerto en la capa externa.

## 5. Vistas arquitectónicas y diagramas de secuencia
El contexto está en `docs/contexto.md`, las vistas en `docs/vistas/` y sus diagramas en `docs/diagramas/` (las secuencias en `docs/diagramas/secuencias/`):

- **Vista de contexto:** El sistema como caja negra, con el comprador, el organizador y tres sistemas externos: pasarela de pago, SIA y servicio de mensajería.
- **Vista lógica:** Modelo de dominio: entidades, relaciones, reglas y estados.
- **Vista de desarrollo:** Capas, casos de uso, puertos, adaptadores y dirección de las dependencias.
- **Vista de procesos:** Coordinación en tiempo de ejecución de concurrencia/bloqueos, expiración de 10 minutos, estados de pago, confirmaciones tardías con reembolso y cierre al inicio del evento.
- **Vista física / despliegue:** Nodos y componentes en ejecución (navegador con HTML/CSS/JS, servidor FastAPI, base de datos en Supabase y servicios externos).
- **Diagramas de secuencia de casos de uso primarios:** Secuencias detalladas para los casos de uso primarios del sistema.

## 6. Índice de ADRs
- `ADR-001`: Estilo arquitectónico — Clean Architecture.
- `ADR-002`: Tecnología de backend — FastAPI.
- `ADR-003`: Tecnología de frontend — HTML + CSS + JavaScript.
- `ADR-004`: Motor de base de datos relacional — Supabase (PostgreSQL como DBaaS).
- `ADR-005`: Persistencia y concurrencia — Transacciones relacionales, bloqueo de cupos y comprador por documento.
- `ADR-006`: Modelo de integración con pasarelas de pago — Puerto único, estados y concurrencia/idempotencia.
- `ADR-007`: Pasarelas, servicio de mensajería concretos y SIA simulado.
- `ADR-008`: Tiempo y expiración — Puerto de reloj, expiración al consultar/periódica y cierre al inicio del evento.
- `ADR-009`: Configuración y composición de adaptadores — Variables de entorno y punto único de composición.
- `ADR-010`: Emisión de boletas — Código aleatorio no consecutivo y generación de QR detrás de puertos.
- `ADR-011`: Límite de boletas y descuento por comprador — Bloqueo del comprador además de la localidad.

## 7. Contexto del sistema
Detalle en [`contexto.md`](contexto.md) (nivel 1 de C4).

- **Personas:** comprador (estudiante, egresado o público general, sin contraseña) y organizador (credenciales precargadas, S-03), cada uno con su interfaz web sobre el mismo núcleo (RT-05).
- **Sistemas externos:** pasarela de pago (Mercado Pago Colombia o Wompi, con confirmación tardía por webhook), SIA (simulado, S-04) y servicio de mensajería (SMTP o simulado). Todos quedan fuera del núcleo y se conectan por puertos (`ADR-001`, `ADR-006`, `ADR-007`).

## 8. Casos de uso primarios y escenarios
Los casos de uso que más condicionan la arquitectura están en `drivers.md` §4 y sus secuencias en [`vistas/05-escenarios.md`](vistas/05-escenarios.md):

| Caso de uso | Escenarios de calidad | ADR |
|-------------|-----------------------|-----|
| CU-08 Reservar boletas | QA-01, QA-04, QA-05 | `ADR-005`, `ADR-008`, `ADR-011` |
| CU-09 Calcular tarifa diferencial | QA-08, QA-11 | `ADR-007`, `ADR-011` |
| CU-10 Pagar reserva | QA-02, QA-05, QA-06 | `ADR-006`, `ADR-007`, `ADR-008` |
| CU-11 Procesar confirmación tardía de pago | QA-06, QA-07 | `ADR-005`, `ADR-006`, `ADR-008`, `ADR-011` |
| CU-13 Notificar al comprador (con CU-12) | QA-03, QA-10, QA-12 | `ADR-007`, `ADR-009`, `ADR-010` |
| CU-15 Expirar reservas vencidas | QA-04 | `ADR-005`, `ADR-008` |

QA-13 (regla de dependencia) no tiene secuencia: se verifica en la revisión de cada *pull request*.

## 9. Deuda técnica aceptada
- **Simulación del SIA y entorno de pruebas:** Se utiliza un SIA simulado y entornos de prueba de pasarelas/mensajería en lugar de integraciones productivas institucionales, lo cual deberá mantenerse acotado tras su puerto para facilitar pruebas y demostraciones.
- **Descuento académico por documento no verificado (R-05):** como el comprador no se autentica, cualquier persona puede digitar el documento de un estudiante o egresado y obtener el descuento. El sistema solo consulta al SIA por documento; queda como punto a validar con el docente.
- **Arquitectura frontend sin framework SPA:** Usar HTML + CSS + JS directo agiliza la implementación inicial, pero exige disciplina de organización de archivos y estados en el cliente conforme crezcan las vistas en Iteración 2.

Las siguientes provienen de las observaciones de los `validacion.md`:

**Seguridad**

- **Tablas abiertas por la API de datos de Supabase (CU-02, CU-03, CU-15):** `eventos`, `localidades` y `reservas` no tienen RLS, y en `eventos` y `localidades` se comprobó que los roles `anon` y `authenticated` tienen todos los permisos. Con la clave anónima del proyecto se pueden modificar sin pasar por las reglas. Resolver antes de usar datos reales.
- **Sin control de acceso (CU-01 sin construir):** las rutas `/admin` son públicas y una publicación no se puede deshacer. Usar solo en desarrollo.

**Diseño y documentación**

- **Tablas sin ADR:** `localidades` y `reservas` se crearon como excepción declarada en sus planes. `reservas.comprador_id` no tiene llave foránea hasta que exista `compradores`.
- **Vistas desactualizadas:** la vista de desarrollo no lista `Reloj` para Administración (CU-03 y CU-04 lo usan); `ExpirarReservas` no inyecta `RepositorioLocalidad`, al contrario de la vista; la vista lógica indica que un evento tiene `1..*` localidades y los borradores admiten cero.
- **Pasarela simulada:** `specs/015-expirar-reservas/spec.md` la menciona y no está en la vista de desarrollo ni en `ADR-007`. Decidir antes de cerrar CU-10.
- **`RepositorioEvento.guardar` no escribe estados distintos de PUBLICADO:** CU-05 (cancelar) tendrá que ampliar el puerto o el adaptador.

**Funcionamiento**

- **Expiración con una conexión por reserva (CU-15):** vencer 10 reservas tarda unos 10 s, y los casos de uso que expiran antes de responder harán sentir esa espera.
- **Reloj controlable fijo:** solo se establece al arrancar; cambiar la hora exige reiniciar.
- **Lista de eventos sin paginación (CU-02).**
- **Mensajes de formato parcialmente en inglés,** generados por Pydantic.

**Validación pendiente**

- Escenarios que dependen de casos de uso sin construir: CU-02-E03, CU-04-E05 y varios de CU-15 (ver su `validacion.md`).
- El rediseño de la interfaz del organizador se validó con repositorios en memoria; las evidencias de interfaz anteriores de CU-02 a CU-04 corresponden a las pantallas reemplazadas.