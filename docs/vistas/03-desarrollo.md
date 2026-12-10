# Vista de desarrollo: diagrama de componentes

> Nivel 3 de C4 (componentes): se abre la API de boletería y se hace zoom, sus bloques internos y sus responsabilidades. Se dibuja como diagrama UML de paquetes, un paquete por capa, para que las dependencias se lean de izquierda a derecha, de afuera hacia adentro. Diagrama: [03-desarrollo.puml](../diagramas/03-desarrollo.puml). Para programadores. Muestra la estructura del estilo elegido, Clean Architecture (ADR-001): núcleo, puertos y adaptadores.

## 1. Presentación principal

Diagrama de componentes del contenedor API de boletería. De izquierda a derecha muestra:

- el Composition Root, que lee `.env`;
- los adaptadores de entrada de FastAPI;
- los casos de uso, agrupados en Administración, Compra y Sistema;
- los puertos de `application/puertos`;
- el dominio;
- los adaptadores de salida que implementan los puertos.

La dependencia de los casos de uso hacia los puertos se dibuja una sola vez, desde el paquete; el detalle por caso de uso está en el catálogo.

Diagrama: [diagramas/03-desarrollo.puml](../diagramas/03-desarrollo.puml)

### Vista de usos (quién necesita a quién)

```text
ConsultarCartelera (CU-07)  ──usa──> ExpirarReservas (CU-15)
ReservarBoletas (CU-08)     ──usa──> ExpirarReservas (CU-15) y CalcularTarifa (CU-09)
PagarReserva (CU-10)        ──usa──> ExpirarReservas (CU-15) y EmitirBoletas (CU-12)
ProcesarConfirmacionTardia (CU-11) ──usa──> ExpirarReservas (CU-15), EmitirBoletas (CU-12) y ReembolsarPago (CU-16)
CancelarEvento (CU-05)      ──usa──> ReembolsarPago (CU-16) y NotificarComprador (CU-13)
ConsultarVentasEvento (CU-06) ──usa──> ExpirarReservas (CU-15)
EmitirBoletas (CU-12)       ──usa──> NotificarComprador (CU-13)
ReembolsarPago (CU-16)      ──usa──> NotificarComprador (CU-13)
ReenviarBoletas (CU-14)     ──usa──> NotificarComprador (CU-13)
Todos los casos de uso      ──usan──> domain
Prohibido: cualquier ciclo (por ejemplo, NotificarComprador usando EmitirBoletas,
o ExpirarReservas usando otro caso de uso)
```

- Incrementos: CU-02, CU-03 y CU-04 se entregan primero; luego CU-15, CU-07, CU-09, CU-08 y CU-10 (iteración 1). CU-12, CU-13 y CU-16 deben existir antes que CU-11 y CU-05 (iteración 2), según la matriz de drivers.md §3.
- Impacto: un cambio en NotificarComprador obliga a revisar CU-05, CU-12, CU-14 y CU-16. Por eso su contrato (el puerto ServicioMensajeria) cambia poco.
- Los ciclos están prohibidos: son deuda técnica arquitectónica.

### Vista de capas (solo hacia adentro)

| Capa | Contenido | Puede usar |
|------|-----------|------------|
| infraestructura | Routers de FastAPI, webhook de la pasarela, tareas periódicas, repositorios Supabase, adaptadores de Mercado Pago y Wompi, mensajería SMTP y simulada, SIA simulado, relojes y generador de código y QR | application y domain (implementa los puertos) |
| application | Casos de uso CU-01 a CU-16 y puertos en `application/puertos` | domain |
| domain | Entidades y reglas: Evento, Localidad, Comprador, Tarifa, Reserva, Pago, Boleta y sus estados ([vista lógica](01-logica.md)) | nada externo |

El Composition Root es lo único que conoce todas las capas. Lee las variables de entorno, valida que el adaptador pedido exista y lo inyecta en los casos de uso (ADR-009). Si `domain/` o `application/` importa algo de infraestructura, de FastAPI, de Supabase o lee `os.environ`, la arquitectura está rota (QA-13).

## 2. Catálogo de elementos

| Componente | Tipo | Responsabilidad | Depende de |
|------------|------|-----------------|------------|
| Composition Root | Composición | Lee `.env`, elige los adaptadores (pasarela, mensajería, reloj, SIA, base de datos) y los inyecta (ADR-009) | Todos los adaptadores y casos de uso |
| RouterAdministracion | Adaptador de entrada | Endpoints de la interfaz del organizador; traduce HTTP a casos de uso (ADR-002) | CU-01 a CU-06 |
| RouterComprador | Adaptador de entrada | Endpoints de la interfaz del comprador (ADR-002) | CU-07 a CU-10 y CU-14 |
| WebhookPasarela | Adaptador de entrada | Recibe la confirmación tardía y la traduce a referencia y EstadoPago (ADR-006) | CU-11 |
| TareaExpiracion | Adaptador de entrada | Dispara la expiración de forma periódica (ADR-008) | CU-15 |
| TareaEmision | Adaptador de entrada | Reintenta de forma periódica las emisiones de boletas que fallaron | CU-12 |
| Administración (CU-01 a CU-06) | Casos de uso | Sesión del organizador, eventos, localidades, publicación, cancelación y ventas | RepositorioEvento, RepositorioLocalidad, RepositorioReserva, RepositorioBoleta, RepositorioPago; CU-13, CU-16 y, para las ventas (CU-06), CU-15 |
| ConsultarCartelera (CU-07) | Caso de uso | Eventos publicados y cupo por localidad | RepositorioEvento, RepositorioLocalidad; CU-15 |
| ReservarBoletas (CU-08) | Caso de uso | Aparta cupo con límite de 4 boletas y cierre de venta | RepositorioEvento, RepositorioLocalidad, RepositorioReserva, Reloj; CU-09 y CU-15 |
| CalcularTarifa (CU-09) | Caso de uso | Clasifica al comprador y calcula el total | RepositorioComprador, RepositorioReserva, ConsultaAcademica, Reloj |
| PagarReserva (CU-10) | Caso de uso | Cobra con la pasarela activa y procesa el resultado | RepositorioReserva, RepositorioPago, RepositorioEvento, PasarelaPago, Reloj; CU-12 y CU-15 |
| ProcesarConfirmacionTardia (CU-11) | Caso de uso | Confirma o reembolsa un pago pendiente | RepositorioPago, RepositorioReserva, RepositorioLocalidad, RepositorioEvento, Reloj; CU-12, CU-15 y CU-16 |
| EmitirBoletas (CU-12) | Caso de uso | Una boleta por cupo, con código y QR | RepositorioBoleta, RepositorioLocalidad, RepositorioPago, RepositorioReserva, GeneradorBoleta; CU-13 |
| NotificarComprador (CU-13) | Caso de uso | Envía boletas, reembolsos y cancelaciones | RepositorioComprador, ServicioMensajeria |
| ReenviarBoletas (CU-14) | Caso de uso | Reenvía las boletas a los datos registrados | RepositorioComprador, RepositorioReserva, RepositorioBoleta; CU-13 |
| ExpirarReservas (CU-15) | Caso de uso | Vence reservas con `expiraEn <= ahora` y libera cupo | RepositorioReserva, RepositorioLocalidad, Reloj |
| ReembolsarPago (CU-16) | Caso de uso | Pide el reembolso y anula las boletas | RepositorioPago, RepositorioBoleta, PasarelaPago; CU-13 |
| Repositorio\* (6 puertos) | Puerto | Guardar y consultar Evento, Localidad, Comprador, Reserva, Boleta y Pago | domain |
| PasarelaPago | Puerto | `cobrar`, `consultar` y `reembolsar` con estados canónicos e idempotencia (ADR-006) | domain |
| ServicioMensajeria | Puerto | `enviar` al correo y celular registrados (ADR-007) | — |
| ConsultaAcademica | Puerto | `consultarVinculo(documento)` en el SIA (ADR-007) | — |
| Reloj | Puerto | `ahora()` (ADR-008) | — |
| GeneradorBoleta | Puerto | `generarCodigo()` y `generarImagenQR(codigo)` (ADR-010) | — |
| Repositorios Supabase | Adaptador | Implementan los 6 repositorios; abren las transacciones y bloquean el comprador y la localidad (ADR-004, ADR-005, ADR-011) | Supabase (SQL) |
| AdaptadorMercadoPago / AdaptadorWompi | Adaptador | Implementan PasarelaPago y traducen las respuestas a APROBADO, RECHAZADO o PENDIENTE (ADR-007) | Sandbox del proveedor (HTTPS) |
| MensajeriaSMTP / MensajeriaSimulada | Adaptador | Implementan ServicioMensajeria; el simulado escribe en consola o en un archivo de registro (ADR-007) | Servidor SMTP / consola |
| SIASimulado | Adaptador | Implementa ConsultaAcademica con datos de prueba; puede simular que no responde (ADR-007) | Datos de prueba |
| RelojSistema / RelojControlable | Adaptador | Implementan Reloj; el controlable permite fijar o adelantar la hora en la demostración (ADR-008) | — |
| GeneradorBoletaQR | Adaptador | Implementa GeneradorBoleta con un token aleatorio seguro y la librería `qrcode` (ADR-010) | Librería `qrcode` |

## 3. Justificación

- ADR-001, RT-01 y QA-13: tres capas con dependencias solo hacia adentro; los puertos se definen en `application` y los adaptadores viven afuera.
- OB-04, QA-02 y QA-03: una pasarela o una mensajería nueva es un adaptador nuevo más una variable de entorno, sin tocar `domain` ni `application` (ADR-006, ADR-007, ADR-009).
- RT-02 y AC-08: un único Composition Root lee la configuración (ADR-009).
- RT-04 y AC-07: Reloj es un puerto con dos adaptadores; ningún caso de uso lee la hora directamente (ADR-008).
- AC-09, RN-05 y QA-10: la generación de código y de QR queda detrás de GeneradorBoleta (ADR-010).
- QA-01: el bloqueo y las transacciones son un detalle del adaptador de Supabase, no del caso de uso (ADR-005, ADR-011).
- ADR-002: FastAPI solo aparece en los adaptadores de entrada y en la composición.

## 4. Comportamiento

- CU-08 dentro de la API: RouterComprador, ReservarBoletas, ExpirarReservas, Reloj y los repositorios ([cu08-reservar-boletas.puml](../diagramas/secuencias/cu08-reservar-boletas.puml)).
- CU-10 dentro de la API: PagarReserva, PasarelaPago y EmitirBoletas ([cu10-pagar-reserva.puml](../diagramas/secuencias/cu10-pagar-reserva.puml)).
- CU-11 dentro de la API: WebhookPasarela, ProcesarConfirmacionTardia, ExpirarReservas y ReembolsarPago ([cu11-confirmacion-tardia.puml](../diagramas/secuencias/cu11-confirmacion-tardia.puml)).

## 5. Vistas relacionadas

- [Procesos](02-procesos.md): es el interior del contenedor API de boletería.
- [Lógica](01-logica.md): los casos de uso operan sobre las entidades del modelo de dominio.
- [Escenarios](05-escenarios.md): las secuencias recorren estos componentes.
