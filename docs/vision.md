# Documento de Visión
## Sistema de Boletería para los Eventos Culturales de la Universidad
**Curso:** Arquitectura de Soluciones de Software — Universidad de Caldas  
**Autores:** Juan Felipe Clavijo y Alan Nayib Soto

---

## 1. Problema u oportunidad
Actualmente, la Universidad organiza conciertos, obras de teatro y conferencias abiertos a estudiantes, egresados y público general, gestionando la venta de boletas en efectivo desde taquilla física y controlando los cupos mediante listas impresas. Este esquema manual provoca filas extensas en puntos de venta, demoras en la atención y sobreventa de boletas por encima de la capacidad real de las localidades del escenario.

La Universidad requiere digitalizar la gestión de eventos y la venta de boletas mediante una plataforma web con cobro electrónico, control estricto de cupos, tarifas diferenciadas según el vínculo académico con la institución y emisión automática de boletas digitales con código QR. Además, dado que los proveedores externos de pago y notificación pueden cambiar en el futuro, la solución debe estructurarse de forma desacoplada para sustituir o integrar pasarelas de pago y servicios de mensajería sin modificar la lógica central del negocio.

---

## 2. Objetivos de negocio

| ID | Objetivo de negocio (medible) | Atributo de calidad que implica |
| :--- | :--- | :--- |
| **OB-01** | Eliminar el 100% de las sobreventas de boletas por localidad desde la puesta en marcha del sistema, garantizando control estricto del aforo en tiempo real. | Seguridad (integridad de datos) y fiabilidad |
| **OB-02** | Permitir que al menos el 90% de las compras de boletas se completen en línea en menos de 3 minutos desde la selección de localidad hasta la recepción del QR, durante el primer periodo de operación. | Capacidad de interacción y desempeño |
| **OB-03** | Aplicar automáticamente las tarifas en el 100% de las compras elegibles sin intervención manual en taquilla. | Interoperabilidad |
| **OB-04** | Sustituir o integrar una nueva pasarela de pago o un nuevo servicio de mensajería agregando únicamente adaptadores y cambiando la configuración: 0 archivos del dominio o de los casos de uso modificados en el historial de Git. | Mantenibilidad (modificabilidad) |
| **OB-05** | Garantizar la liberación automática del 100% de las reservas no pagadas al cumplirse los 10 minutos de plazo y el cierre inmediato de ventas desde la hora de inicio del evento. | Fiabilidad y exactitud temporal |

---

## 3. Alcance

| Qué SÍ incluye la solución | Qué NO incluye la solución |
| :--- | :--- |
| Registro, edición (en estado borrador), publicación y cancelación de eventos culturales con sus localidades, aforos y precios en pesos colombianos (COP). | Asignación numerada de sillas o mapas interactivos de asientos por localidad (el control es por aforo general de localidad). |
| Cartelera pública web de eventos publicados y consulta de disponibilidad de cupos por localidad. | Venta presencial en efectivo o manejo de caja física en taquilla. |
| Reserva temporal de 1 a 4 boletas por evento/comprador (identificado por documento, correo y celular, sin contraseña) con vigencia de 10 minutos. | Creación y gestión de cuentas con contraseña o perfiles de usuario para compradores. |
| Cálculo automático de tarifa diferencial (50% estudiante, 30% egresado, máximo 1 boleta con descuento por evento) mediante consulta al SIA. | Modificación de datos académicos o administrativos dentro del Sistema de Información Académica. |
| Gestión de pagos electrónicos (aprobado, rechazado, pendiente), manejo de confirmaciones tardías y reembolsos automáticos por falta de cupo, inicio del evento o cancelación. | Procesamiento financiero directo de tarjetas o fondos fuera de las pasarelas de pago configuradas. |
| Emisión de boletas individuales con código único, aleatorio y no consecutivo, generación de imagen de código QR y envío por notificación al comprador, con reenvío de las boletas ya emitidas a solicitud del comprador. | Aplicación móvil nativa para escaneo y control de acceso físico en puertas el día del evento. |

---

## 4. Stakeholders

| Nombre / Rol | Tipo | Preocupaciones (y atributo de calidad que implican) | Poder / Interés |
| :--- | :--- | :--- | :--- |
| **Dirección de Bienestar / Cultura Universitaria (Patrocinador)** | Negocio | Modernizar la venta, evitar filas y garantizar transparencia en aforos y recaudos (adecuación funcional, fiabilidad). | Alto / Alto: gestionar de cerca |
| **Organizadores de eventos** | Negocio | Crear eventos y localidades fácilmente, publicarlos, monitorear ventas y cancelarlos con reembolso automático si es necesario (capacidad de interacción). | Alto / Alto: gestionar de cerca |
| **Compradores (estudiantes, egresados y público general)** | Negocio | Comprar rápido sin crear cuentas, recibir su descuento académico automáticamente y obtener sus boletas con QR sin cobros duplicados (capacidad de interacción, seguridad). | Bajo / Alto: mantener informado |
| **Docente / Evaluador de Arquitectura (Cliente académico)** | Técnico / Negocio | Cumplimiento estricto del desacoplamiento del núcleo, regla de dependencia, puerto de reloj, persistencia relacional y trazabilidad SDD (mantenibilidad, testabilidad). | Alto / Alto: gestionar de cerca |
| **Administrador del SIA** | Técnico | Integración limpia mediante interfaz/puerto sin acoplar el sistema a la base de datos interna del SIA (interoperabilidad, seguridad). | Alto / Bajo: mantener satisfecho |
| **Proveedores externos (Pasarelas de pago y Servicio de mensajería)** | Técnico (externo) | Contratos de comunicación claros para procesar pagos, reembolsos, estados pendientes/tardíos y envío de notificaciones con QR (interoperabilidad). | Bajo / Bajo: monitorear |
| **Equipo de desarrollo y mantenimiento** | Técnico | Arquitectura limpia (Hexagonal / Clean), cambio de adaptadores por configuración sin tocar el núcleo y facilidad para validar escenarios (mantenibilidad, analizabilidad). | Alto / Alto: gestionar de cerca |

---

## 5. Restricciones
Las siguientes restricciones provienen de las reglas de negocio establecidas por la Universidad y de las exigencias arquitectónicas obligatorias:

| ID | Restricción (decisión ya tomada) | Quién la impone | Por qué |
| :--- | :--- | :--- | :--- |
| **RT-01** | El núcleo (dominio y casos de uso) debe aislarse mediante puertos y adaptadores, sin depender de frameworks, base de datos ni proveedores externos. | Docente / Arquitectura del curso | Permitir cambiar pasarela de pago o servicio de mensajería agregando adaptadores y cambiando configuración, sin modificar el núcleo. |
| **RT-02** | El cambio entre adaptadores (pasarelas, mensajería, SIA, reloj) debe realizarse exclusivamente mediante configuración (variables de entorno o archivo de configuración), sin editar código fuente. | Docente / Arquitectura del curso | Garantizar flexibilidad operativa y cumplimiento de la regla de dependencia. |
| **RT-03** | La persistencia de datos debe implementarse sobre un motor de base de datos relacional. | Docente / Arquitectura del curso | Asegurar integridad transaccional en reservas, cupos, pagos y emisión de boletas. |
| **RT-04** | El tiempo debe modelarse como un puerto con dos implementaciones: un reloj del sistema y un reloj controlable. | Docente / Arquitectura del curso | Permitir demostrar el vencimiento de reservas (10 min) y el cierre de ventas al inicio del evento sin esperas reales. |
| **RT-05** | El sistema debe contar con interfaz web funcional tanto para el organizador como para el comprador, conectadas al mismo núcleo. | Docente / Arquitectura del curso | Entregar un producto usable de principio a fin y no solo endpoints de API. |
| **RN-01** | Un evento publicado no permite modificar sus localidades; desde su hora de inicio se cierran nuevas reservas y pagos. | Universidad (Regla de negocio) | Evitar inconsistencias entre boletas ya emitidas y cambios de aforo/precio, y controlar el cierre de taquilla. |
| **RN-02** | El comprador se identifica únicamente con número de documento, correo y celular (sin contraseña) y puede tener máximo 4 boletas por evento (sumando reservas vigentes y pagadas). | Universidad (Regla de negocio) | Agilizar la compra para todo público y evitar acaparamiento de boletas. |
| **RN-03** | Las reservas duran exactamente 10 minutos (incluso con pago pendiente); si vencen, liberan el cupo. | Universidad (Regla de negocio) | Evitar bloqueo indefinido de cupos por compras abandonadas. |
| **RN-04** | El descuento académico (50% estudiante, 30% egresado; prevalece el mayor) aplica máximo a 1 boleta por evento para el titular del documento consultado en el SIA. | Universidad (Regla de negocio) | Garantizar que el beneficio institucional sea personal e intransferible a acompañantes. |
| **RN-05** | Cada boleta emitida debe tener un código único, aleatorio y no consecutivo acompañado de su imagen QR. | Universidad (Regla de negocio) | Prevenir falsificación o predicción de códigos de entrada. |

---

## 6. Supuestos y riesgos iniciales

### 6.1 Supuestos

| ID | Lo que el enunciado no dice | Supuesto adoptado | Validar con |
| :--- | :--- | :--- | :--- |
| **S-01** | Si un comprador puede tener más de una reserva vigente simultánea para el mismo evento. | Puede realizar varias reservas siempre que la suma total de boletas en reservas vigentes y boletas pagadas para ese evento no supere el límite de 4. | Docente / Reglas de negocio |
| **S-02** | Si el descuento de estudiante/egresado ya fue usado en una primera compra del evento, si aplica en una segunda compra. | El sistema verifica si el comprador ya tiene una boleta pagada o reservada con descuento para ese evento; si ya la usó, las siguientes boletas se cobran a tarifa plena. Con varias reservas o localidades, el descuento lo lleva una sola boleta: la de la reserva vigente o pagada más antigua. Si la reserva con descuento vence, el descuento vuelve a estar disponible. | Docente / Reglas de negocio |
| **S-03** | Cómo se autentica el organizador de eventos frente al comprador. | El organizador accede a un módulo administrativo (con credenciales precargadas en datos de demostración), mientras que el comprador opera sin registro ni contraseña. | Docente / Arquitectura |
| **S-04** | Cómo operan los sistemas externos (SIA, pasarela de pago, mensajería) en el entorno de entrega. | Se implementan adaptadores simulados configurables (con datos de prueba en archivos/código y salida en consola/logs), incluyendo al menos dos adaptadores de pasarela de pago intercambiables por configuración. | Docente / Arquitectura |
| **S-05** | Qué ocurre con el vencimiento de reservas si no hay peticiones activas en ese segundo. | Además de procesos periódicos, toda consulta de cupo o intento de confirmación evalúa el reloj (puerto de tiempo) para expirar reservas vencidas antes de calcular disponibilidad. | Gerente de desarrollo |
| **S-06** | Qué ocurre si el SIA no responde al consultar el documento del comprador. | Se le ofrece al comprador elegir entre continuar con tarifa plena o esperar la respuesta del SIA. Si decide esperar, la reserva se mantiene con el plazo de 10 minutos corriendo, la compra queda bloqueada y la consulta se reintenta sola cada 10 segundos, máximo 6 veces. Si ningún reintento tiene respuesta, el comprador elige entre aceptar la tarifa sin descuento o cancelar la reserva, que libera el cupo. Si no elige antes de vencer el plazo, la reserva vence y libera el cupo. | Docente / Reglas de negocio |
| **S-07** | Cómo recupera sus boletas el comprador si falla la mensajería, dado que no tiene cuenta. | El sistema ofrece una opción de solicitar boletas, en la que el comprador ingresa su correo o su documento. El reenvío se hace siempre al correo y celular registrados, nunca a un dato digitado en la solicitud. | Docente / Reglas de negocio |
| **S-08** | Cómo se manejan los decimales al aplicar descuentos del 30% o 50% sobre precios en COP. | Todos los montos son enteros en pesos y el valor con descuento se redondea al peso, de modo que el monto cobrado coincida exactamente con el monto reembolsado. | Docente / Reglas de negocio |
| **S-09** | Qué dato identifica de forma única al comprador entre compras. | El número de documento es la llave única del comprador: el límite de boletas, el descuento y la consulta al SIA se resuelven por documento. Los datos de contacto (correo y celular) se conservan los de la primera compra y las boletas se envían siempre a ellos; el cambio de estos datos queda fuera del alcance. | Docente / Reglas de negocio |

### 6.2 Riesgos iniciales y mitigación

| ID | Riesgo inicial | Objetivo afectado | Mitigación |
| :--- | :--- | :--- | :--- |
| **R-01** | **Condiciones de carrera en compra concurrente:** dos compradores intentan reservar los últimos cupos disponibles al mismo tiempo, provocando sobreventa. | OB-01 | Utilizar transacciones ACID y bloqueo a nivel de fila o control de concurrencia en la base de datos relacional al validar y descontar el cupo disponible. |
| **R-02** | **Cobros duplicados o estados inconsistentes en pagos pendientes/tardíos:** el comprador reintenta el pago mientras la pasarela sigue en estado pendiente, o llega una confirmación tardía cuando ya no hay cupo o el evento fue cancelado. | OB-01, OB-02 | Bloquear nuevos intentos de pago sobre una reserva que tenga una transacción en estado `PENDIENTE` y ejecutar validación atómica de cupo, hora de inicio y estado del evento al recibir confirmación tardía, disparando reembolso automático si no procede. |
| **R-03** | **Acoplamiento accidental del núcleo con frameworks o librerías externas:** el agente de IA o el código importan librerías web, de ORM o de QR dentro del dominio o casos de uso. | OB-04 | Definir reglas estrictas en `AGENTS.md`, modelar la generación de QR, reloj, SIA, pasarela y mensajería detrás de puertos en el núcleo y verificar importaciones en cada Pull Request. |
| **R-04** | **Desfase entre reservas vencidas y cupo real:** una reserva supera los 10 minutos pero sigue reteniendo cupos porque no se ha ejecutado limpieza. | OB-01, OB-05 | Inyectar el puerto de reloj en los casos de uso de consulta, reserva y confirmación de pago para expirar al instante cualquier reserva cuyo `expira_en <= reloj.ahora()`. |
| **R-05** | **Descuento académico por documento no verificado:** como el comprador no se autentica, cualquier persona puede digitar el documento de un estudiante o egresado y obtener el descuento sin serlo. | OB-03 | Riesgo aceptado: el sistema solo consulta al SIA por documento, sin verificar la identidad de quien compra. Queda registrado como deuda técnica y como punto a validar con el docente. |
