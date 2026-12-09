# Drivers de Arquitectura
## Sistema de Boletería para los Eventos Culturales de la Universidad
**Curso:** Arquitectura de Soluciones de Software — Universidad de Caldas
**Autores:** Juan Felipe Clavijo y Alan Nayib Soto
**Fuente:** `docs/vision.md` (objetivos OB, restricciones RT/RN, supuestos S, riesgos R) y enunciado del proyecto final.

Este documento traduce la visión en los *drivers* que guían la arquitectura: casos de uso, escenarios de atributos de calidad, restricciones y preocupaciones arquitectónicas. Los IDs de los casos de uso (CU-NN) se usan igual en `specs/NNN-nombre/`, en los issues de GitHub Projects y en los commits.

---

## 1. Actores

| Actor | Tipo | Descripción |
| :--- | :--- | :--- |
| Comprador | Humano | Estudiante, egresado o público general. Se identifica con documento, correo y celular, sin contraseña. |
| Organizador | Humano | Gestiona eventos y localidades desde el módulo de administración (credenciales precargadas, S-03). |
| Pasarela de pago | Sistema externo | Procesa cobros y reembolsos; responde aprobado, rechazado o pendiente (puede confirmar tarde). |
| SIA | Sistema externo | Informa si un documento corresponde a un estudiante o a un egresado. |
| Servicio de mensajería | Sistema externo | Envía las notificaciones (boletas con QR, reembolsos, cancelaciones). |
| Reloj | Sistema (puerto) | Aporta la hora actual; dispara el vencimiento de reservas y el cierre de la venta. |

---

## 2. Catálogo de casos de uso

La columna **Se especifica en** indica la carpeta de `specs/` donde se detalla el caso (NNN = número del CU). Los casos que no alcancen a construirse en las dos iteraciones se mantienen como ítems del backlog.

### 2.1 Parte de administración (organizador)

| ID | Caso de uso | Actor | Descripción | Objetivos / reglas | Se especifica en |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CU-01** | Iniciar sesión como organizador | Organizador | Accede al módulo de administración con credenciales precargadas en los datos de demostración. | RT-05, S-03 | `specs/001-iniciar-sesion-organizador/` |
| **CU-02** | Registrar y editar evento en borrador | Organizador | Crea un evento con nombre, fecha, hora de inicio y lugar, y lo modifica mientras esté en borrador. | RN-01 | `specs/002-registrar-editar-evento/` |
| **CU-03** | Gestionar localidades del evento en borrador | Organizador | Agrega, modifica o elimina localidades con aforo y precio en COP mientras el evento esté en borrador. | RN-01 | `specs/003-gestionar-localidades/` |
| **CU-04** | Publicar evento | Organizador | Cambia el evento de borrador a publicado: aparece en la cartelera, se habilitan las reservas y sus localidades quedan congeladas. | RN-01 | `specs/004-publicar-evento/` |
| **CU-05** | Cancelar evento | Organizador | Retira el evento de la cartelera, anula sus reservas vigentes, reembolsa las boletas pagadas por el mismo medio de pago y notifica a cada comprador. | OB-01, R-02 | `specs/005-cancelar-evento/` |
| **CU-06** | Consultar ventas y cupos de un evento | Organizador | Muestra por localidad el aforo, las boletas pagadas, las reservas vigentes y el cupo disponible. | Preocupación de Bienestar y organizadores (vision.md §4) | `specs/006-consultar-ventas-evento/` |

### 2.2 Parte de usuario (comprador)

| ID | Caso de uso | Actor | Descripción | Objetivos / reglas | Se especifica en |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CU-07** | Consultar cartelera y disponibilidad | Comprador | Lista los eventos publicados y muestra el cupo disponible por localidad (aforo menos pagadas y reservas vigentes), expirando antes las reservas vencidas. | OB-01, S-05, R-04 | `specs/007-consultar-cartelera/` |
| **CU-08** | Reservar boletas | Comprador | Se identifica (documento, correo, celular), elige una localidad y de 1 a 4 boletas, y aparta el cupo por 10 minutos; valida el límite de 4 boletas por evento y el cierre de venta. | OB-01, OB-02, RN-01, RN-02, RN-03, S-01, S-09, R-01 | `specs/008-reservar-boletas/` |
| **CU-09** | Calcular tarifa diferencial | Sistema (para el comprador) | Consulta el documento en el SIA y aplica 50 % (estudiante) o 30 % (egresado), el mayor, a una sola boleta por evento; el resto paga el precio completo. Si el SIA no responde, el comprador elige tarifa plena o esperar. | OB-03, RN-04, S-02, S-06, S-08, R-05 | `specs/009-calcular-tarifa/` |
| **CU-10** | Pagar reserva | Comprador | Paga la reserva vigente con la pasarela configurada. Aprobado confirma la compra; rechazado deja la reserva vigente para reintentar; pendiente bloquea nuevos intentos hasta recibir respuesta. No acepta pagos desde la hora de inicio. | OB-01, OB-02, OB-04, RN-01, RN-03, R-02 | `specs/010-pagar-reserva/` |
| **CU-11** | Procesar confirmación tardía de pago | Pasarela de pago | Recibe la confirmación de un pago pendiente. Si la reserva ya venció, confirma la compra solo si hay cupo y no se superan las 4 boletas ni se repite el descuento; en caso contrario, o si el evento ya inició o fue cancelado, ordena el reembolso y notifica. | OB-01, OB-05, R-02 | `specs/011-confirmacion-tardia/` |
| **CU-12** | Emitir boletas con QR | Sistema | Al confirmarse el pago, emite una boleta por cupo con código único, aleatorio y no consecutivo, y genera la imagen de su QR. | RN-05 | `specs/012-emitir-boletas/` |
| **CU-13** | Notificar al comprador | Sistema | Envía por el servicio de mensajería las boletas con QR, los reembolsos y las cancelaciones, al correo y celular registrados. | OB-04, S-07, S-09 | `specs/013-notificar-comprador/` |
| **CU-14** | Reenviar boletas emitidas | Comprador | Solicita sus boletas ingresando correo o documento; el reenvío va siempre a los datos registrados. | S-07, S-09 | `specs/014-reenviar-boletas/` |

### 2.3 Casos de uso del sistema

| ID | Caso de uso | Actor | Descripción | Objetivos / reglas | Se especifica en |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CU-15** | Expirar reservas vencidas | Reloj | Libera el cupo de toda reserva cuyo `expira_en <= reloj.ahora()`, aunque tenga pago pendiente; corre de forma periódica y antes de cada consulta de cupo o confirmación. | OB-05, RN-03, S-05, R-04 | `specs/015-expirar-reservas/` |
| **CU-16** | Reembolsar pago automáticamente | Sistema | Solicita a la pasarela el reembolso de un pago por falta de cupo, inicio del evento o cancelación, y notifica al comprador. | OB-01, R-02 | `specs/016-reembolsar-pago/` |

**Reglas transversales** (no son casos de uso propios, se verifican en CU-08, CU-10 y CU-11): desde la hora de inicio del evento no se aceptan reservas nuevas ni pagos (RN-01, OB-05).

---

## 3. Matriz de priorización

Importancia: qué tanto aporta a los objetivos de negocio y a las reglas de la Universidad. Dificultad: complejidad técnica y de integración. El orden sigue la regla de *primero lo importante y difícil* (reduce riesgo arquitectónico), respetando dependencias. La iteración es una propuesta que el gerente de planeación confirma en el acta de planeación.

| Orden | ID | Caso de uso | Importancia | Dificultad | Justificación | Iteración sugerida |
| :---: | :--- | :--- | :---: | :---: | :--- | :---: |
| 1 | CU-02 | Registrar y editar evento en borrador | Alta | Baja | Sin eventos no hay nada que vender; es la base del núcleo. | 1 |
| 2 | CU-03 | Gestionar localidades del evento en borrador | Alta | Baja | Define aforo y precio, de los que dependen cupo y tarifa. | 1 |
| 3 | CU-04 | Publicar evento | Alta | Baja | Habilita cartelera y reservas; congela localidades (RN-01). | 1 |
| 4 | CU-07 | Consultar cartelera y disponibilidad | Alta | Media | Cara pública del sistema; calcula el cupo y obliga a expirar reservas antes (S-05). | 1 |
| 5 | CU-15 | Expirar reservas vencidas | Alta | Media | Primer uso real del puerto de reloj; sostiene OB-01 y OB-05. | 1 |
| 6 | CU-09 | Calcular tarifa diferencial | Alta | Media | Primer puerto hacia un sistema externo (SIA); cumple OB-03. | 1 |
| 7 | CU-08 | Reservar boletas | Alta | Alta | Concentra la concurrencia (R-01), los límites de compra y la tarifa; riesgo técnico mayor. | 1 |
| 8 | CU-10 | Pagar reserva | Alta | Alta | Integra la pasarela con estados aprobado, rechazado y pendiente; exige dos adaptadores (OB-04). | 1 |
| 9 | CU-12 | Emitir boletas con QR | Alta | Media | Cierra la compra; usa los puertos de QR y de generación de códigos. | 2 |
| 10 | CU-13 | Notificar al comprador | Alta | Media | Segundo punto de variación del sistema (mensajería, OB-04). | 2 |
| 11 | CU-16 | Reembolsar pago automáticamente | Alta | Media | Lo reutilizan CU-05 y CU-11; evita cobros sin boleta. | 2 |
| 12 | CU-11 | Procesar confirmación tardía de pago | Alta | Alta | Combina reloj, cupo y reembolso en una sola transacción (R-02). | 2 |
| 13 | CU-05 | Cancelar evento | Alta | Alta | Cascada de anulaciones, reembolsos y notificaciones. | 2 |
| 14 | CU-14 | Reenviar boletas emitidas | Media | Baja | Recuperación de boletas sin cuentas (S-07). | 2 |
| 15 | CU-01 | Iniciar sesión como organizador | Media | Baja | Necesaria para proteger la administración, pero sin reglas de negocio (S-03). | 2 |
| 16 | CU-06 | Consultar ventas y cupos de un evento | Media | Baja | Responde a una preocupación de los interesados; hoy no figura en el alcance de la visión. | 2 (si hay capacidad) |

---

## 4. Casos de uso primarios

Son los casos que más condicionan la arquitectura: tocan los puertos hacia sistemas externos, el reloj o la integridad de los datos. Sus escenarios se detallan en `specs/` y sus secuencias en `docs/vistas/`.

| ID | Caso de uso | Por qué es primario | Drivers que activa | Puertos candidatos* |
| :--- | :--- | :--- | :--- | :--- |
| **CU-08** | Reservar boletas | Es el punto donde nace el riesgo de sobreventa: dos compradores sobre el mismo último cupo. Aplica límites de compra, cierre de venta y tarifa. | QA-01, QA-04, QA-05; OB-01; R-01; RT-03, RT-04 | Repositorios (evento, reserva, comprador), reloj |
| **CU-09** | Calcular tarifa diferencial | Primera dependencia de un sistema externo que puede fallar o no responder; su regla de negocio no puede acoplarse al SIA. | QA-08, QA-11; OB-03; RN-04; S-06; RT-01, RT-02 | Consulta académica (SIA) |
| **CU-10** | Pagar reserva | Es el eje de OB-04: la pasarela debe cambiarse por configuración sin tocar el núcleo, y los estados pendiente y rechazado condicionan el flujo. | QA-02, QA-06; OB-04; R-02, R-03; RT-01, RT-02 | Pasarela de pago, reloj, repositorios |
| **CU-11** | Procesar confirmación tardía de pago | Es el caso más sensible a la consistencia: confirma o reembolsa según cupo, hora de inicio, estado del evento y límites del comprador, en una sola decisión atómica. | QA-07; OB-01, OB-05; R-02 | Pasarela de pago, reloj, repositorios, mensajería |
| **CU-13** | Notificar al comprador | Segundo punto de variación del sistema; debe poder cambiarse por configuración y su falla no debe perder la boleta emitida. | QA-03, QA-12; OB-04; S-07; RT-02 | Servicio de mensajería |
| **CU-15** | Expirar reservas vencidas | Hace del tiempo una dependencia explícita: demuestra el puerto de reloj y la exactitud de los 10 minutos sin esperas reales. | QA-04, QA-05; OB-05; RN-03; S-05; R-04; RT-04 | Reloj, repositorios |

\* Los puertos son candidatos; se confirman en los ADR y en la vista de desarrollo.

---

## 5. Escenarios de atributos de calidad

| ID | Atributo y origen | Estímulo (fuente y entorno) | Respuesta del sistema | Medida de respuesta |
| :--- | :--- | :--- | :--- | :--- |
| **QA-01** | Fiabilidad e integridad de datos. OB-01, R-01 | Dos compradores intentan reservar a la vez los últimos cupos de una localidad, en operación normal. | Solo se acepta la reserva que cabe en el cupo; la otra se rechaza con un mensaje claro. | 0 sobreventas: la suma de boletas pagadas y reservadas nunca supera el aforo, en 100 % de las pruebas concurrentes. |
| **QA-02** | Modificabilidad. OB-04, RT-01, RT-02 | El equipo necesita integrar una nueva pasarela de pago, en tiempo de mantenimiento. | Se agrega un adaptador que implementa el puerto de pasarela y se cambia la configuración. | 0 archivos del dominio o de los casos de uso modificados en el historial de Git; 0 archivos de código editados para activarla. |
| **QA-03** | Modificabilidad. OB-04, RT-01, RT-02 | El equipo necesita integrar un nuevo servicio de mensajería, en tiempo de mantenimiento. | Se agrega un adaptador que implementa el puerto de mensajería y se cambia la configuración. | 0 archivos del dominio o de los casos de uso modificados en Git; 0 archivos de código editados para activarlo. |
| **QA-04** | Fiabilidad y exactitud temporal. OB-05, RN-03, R-04 | Pasan 10 minutos desde una reserva sin pago, o con pago pendiente; en la demostración se avanza el reloj controlable. | La reserva vence y libera el cupo antes de calcular la disponibilidad siguiente. | 100 % de las reservas con `expira_en <= ahora` liberadas; verificable sin esperar el tiempo real. |
| **QA-05** | Fiabilidad y exactitud temporal. OB-05, RN-01 | Llega la hora de inicio del evento y un comprador intenta reservar o pagar. | El sistema rechaza la reserva o el pago de ese evento. | 100 % de los intentos desde la hora de inicio rechazados; ninguno en el instante anterior. |
| **QA-06** | Fiabilidad (consistencia de pagos). R-02 | Una reserva tiene un pago en estado pendiente y el comprador intenta pagarla de nuevo. | El sistema bloquea el nuevo intento hasta que la pasarela responda. | 0 cobros duplicados sobre una misma reserva. |
| **QA-07** | Fiabilidad (consistencia de pagos). R-02, OB-01 | Llega la confirmación de un pago cuando la reserva ya venció, sin cupo, después del inicio, con el evento cancelado o cuando confirmarla superaría las 4 boletas o repetiría el descuento. | Confirma la compra solo si hay cupo, el evento sigue vigente y se respetan el límite de boletas y el descuento único; en otro caso reembolsa y notifica. | 100 % de las confirmaciones tardías resueltas; ningún cobro queda sin boleta ni reembolso. |
| **QA-08** | Adecuación funcional e interoperabilidad. OB-03, RN-04 | Un comprador estudiante, egresado o ambos reserva varias boletas de un evento. | Aplica el mayor descuento a una sola boleta; el resto paga precio completo. | 100 % de las compras elegibles con la tarifa correcta, sin intervención manual; montos enteros en COP. |
| **QA-09** | Capacidad de interacción y desempeño. OB-02 | Un comprador recorre el flujo de compra en la demostración, con pasarela simulada que responde de inmediato. | El comprador completa la compra y ve sus boletas con QR. | Menos de 3 minutos desde la selección de la localidad hasta la recepción del QR. |
| **QA-10** | Seguridad. RN-05 | Se emiten boletas de varios eventos y compradores. | Cada boleta recibe un código aleatorio, no secuencial y único, con su QR. | 0 códigos repetidos; ningún par de códigos consecutivos en una muestra de emisión. |
| **QA-11** | Fiabilidad ante fallas externas. S-06 | El SIA no responde al consultar el documento del comprador. | Ofrece elegir tarifa plena o esperar; si espera, la reserva sigue con el plazo corriendo. | Ninguna compra queda en estado inconsistente; si no hay respuesta en 10 minutos, la reserva vence y libera el cupo. |
| **QA-12** | Fiabilidad ante fallas externas y seguridad. S-07, S-09 | El servicio de mensajería falla al enviar las boletas. | La compra y las boletas quedan registradas; el comprador puede pedir el reenvío por correo o documento. | 0 boletas perdidas por fallas de mensajería; el reenvío va siempre a los datos registrados. |
| **QA-13** | Mantenibilidad y analizabilidad. RT-01, R-03 | Un integrante, o el agente de IA, introduce un cambio en el núcleo durante una revisión de pull request. | La revisión detecta cualquier importación de un adaptador, framework, ORM o librería externa en el núcleo. | 0 archivos del núcleo que importen adaptadores o frameworks en la rama principal. |

---

## 6. Restricciones

Las restricciones RT-01 a RT-05 y RN-01 a RN-05 son las de `docs/vision.md` §5 y no se negocian. Se resumen aquí con su efecto en el diseño; las RT-06 a RT-10 provienen del enunciado y no figuran todavía en la visión.

| ID | Restricción | Efecto en la arquitectura |
| :--- | :--- | :--- |
| **RT-01** | Núcleo aislado por puertos y adaptadores, sin dependencia de frameworks, base de datos ni proveedores. | Regla de dependencia: ningún archivo del núcleo importa un adaptador. |
| **RT-02** | Cambio de adaptadores solo por configuración. | Un único punto de composición que lee la configuración y arma los adaptadores. |
| **RT-03** | Base de datos relacional. | Transacciones y bloqueo de filas para cupos, reservas, pagos y boletas. |
| **RT-04** | Tiempo como puerto con reloj del sistema y reloj controlable. | Ningún caso de uso lee la hora directamente. |
| **RT-05** | Interfaz web funcional para organizador y comprador sobre el mismo núcleo. | Dos interfaces web que usan los mismos casos de uso. |
| **RN-01** a **RN-05** | Reglas de negocio de la Universidad (vision.md §5). | Se implementan en el dominio y los casos de uso, sin depender del exterior. |
| **RT-06** | El estilo arquitectónico (hexagonal o Clean Architecture) se elige y justifica en un ADR que compara ambas. | ADR-001, en estado propuesto en la semana 0 y aceptado en la iteración 1. |
| **RT-07** | Tecnologías libres para backend, frontend y base de datos, cada una justificada en un ADR frente a los drivers. | ADR-002, ADR-003 y ADR-004. |
| **RT-08** | Desarrollo con SDD y agente de IA: una carpeta por caso de uso en `specs/`, una sesión por tarea, un commit por tarea y revisión humana de todo lo que produce el agente. | `AGENTS.md` y `prompts/` en la raíz; `plan.md` cita ADR, puertos y adaptadores existentes. |
| **RT-09** | Proceso de equipo con roles TSPi, GitHub Projects, pull requests revisados y actas por iteración. | Un issue por caso de uso de este catálogo. |
| **RT-10** | Clean Code y SOLID, script de datos de demostración (organizador, eventos con localidades, compradores de prueba, estudiantes y egresados en el SIA simulado) y README para ejecutar desde cero. No se piden pruebas automatizadas; la validación va en `validacion.md`. | Datos de demostración y adaptadores simulados desde el inicio. |

---

## 7. Preocupaciones arquitectónicas y ADR que las resuelven

| ID | Preocupación | Drivers relacionados | Se decide en |
| :--- | :--- | :--- | :--- |
| **AC-01** | Estilo arquitectónico: hexagonal frente a Clean Architecture. | RT-01, RT-02, QA-02, QA-03, QA-13 | ADR-001 |
| **AC-02** | Tecnología de backend. | RT-07, QA-01, QA-09 | ADR-002 |
| **AC-03** | Tecnología de frontend para las dos interfaces web. | RT-05, RT-07, QA-09 | ADR-003 |
| **AC-04** | Motor de base de datos relacional. | RT-03, RT-07, QA-01 | ADR-004 |
| **AC-05** | Modelo de integración con las pasarelas: puerto, estados aprobado, rechazado y pendiente, confirmación tardía, reembolso y al menos dos adaptadores intercambiables. | OB-04, R-02, QA-02, QA-06, QA-07 | ADR-006 (modelo) y ADR-007 (adaptadores concretos) |
| **AC-06** | Persistencia y concurrencia: modelo relacional, transacciones y bloqueo para no vender sobre el cupo. | OB-01, R-01, RT-03, QA-01 | ADR-005, ADR-011 |
| **AC-07** | Tiempo y expiración: puerto de reloj con dos implementaciones y expiración al consultar y de forma periódica. | OB-05, RT-04, S-05, R-04, QA-04, QA-05 | ADR-008 |
| **AC-08** | Selección de adaptadores por configuración (pasarela, mensajería, SIA, reloj) en un punto de composición. | RT-02, QA-02, QA-03 | ADR-009 y vista de desarrollo |
| **AC-09** | Servicios externos detrás de puertos: SIA, mensajería, generación de QR y de códigos aleatorios. | RT-01, R-03, QA-10, QA-13 | ADR-001, ADR-007, ADR-010 y vista de desarrollo |
| **AC-10** | Tolerancia a fallas de sistemas externos: SIA sin respuesta y falla de mensajería. | S-06, S-07, QA-11, QA-12 | `plan.md` de CU-09 y CU-13 |
| **AC-11** | Identificación del comprador por documento y conservación de sus datos de contacto. | RN-02, S-09 | ADR-005, ADR-011 |
| **AC-12** | Control de acceso del organizador. | S-03, RT-05 | `plan.md` de CU-01 |
| **AC-13** | Trazabilidad: mismos IDs en drivers, specs, issues y commits, y regla de dependencia en cada pull request. | RT-08, RT-09, QA-13 | `AGENTS.md` y lista de verificación de revisión |

---

## 8. Trazabilidad entre objetivos y casos de uso

| Objetivo | Casos de uso que lo sostienen | Escenarios de calidad |
| :--- | :--- | :--- |
| **OB-01** Cero sobreventas | CU-05, CU-07, CU-08, CU-10, CU-11, CU-15, CU-16 | QA-01, QA-07 |
| **OB-02** Compra en menos de 3 minutos | CU-07, CU-08, CU-09, CU-10, CU-12, CU-13 | QA-09 |
| **OB-03** Tarifas automáticas | CU-08, CU-09 | QA-08 |
| **OB-04** Cambiar pasarela o mensajería sin tocar el núcleo | CU-10, CU-13 | QA-02, QA-03, QA-13 |
| **OB-05** Liberación a los 10 minutos y cierre al inicio | CU-08, CU-10, CU-11, CU-15 | QA-04, QA-05 |

---

## 9. Puntos abiertos

- **CU-06** responde a la preocupación de monitorear ventas (vision.md §4), pero el alcance de la visión no lo incluye. Hay que decidir si se agrega al alcance o se retira del catálogo.
- **RT-06 a RT-10** vienen del enunciado y no están en vision.md §5; conviene agregarlas allí para mantener ambos documentos coherentes.
- **Iteración sugerida** de la matriz: se confirma o ajusta en el acta de planeación de la iteración correspondiente.