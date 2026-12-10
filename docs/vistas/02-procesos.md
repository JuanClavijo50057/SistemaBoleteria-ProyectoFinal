# Vista de procesos: diagrama de contenedores

> Nivel 2 de C4: se abre la caja y se hace zoom, qué se ejecuta y cómo se comunica. Diagrama: [02-procesos.puml](../diagramas/02-procesos.puml). Para integradores del sistema. En este contexto un contenedor no es Docker: es cualquier cosa que se ejecuta o guarda datos por separado.

## 1. Presentación principal

Diagrama de contenedores del Sistema de Boletería: dos interfaces web, la API de boletería con su tarea periódica de expiración y la base de datos en Supabase, junto con los sistemas externos que consume la API.

Diagrama: [diagramas/02-procesos.puml](../diagramas/02-procesos.puml)

## 2. Catálogo de elementos

| Elemento | Responsabilidad | Tecnología | Se comunica con |
|----------|-----------------|------------|-----------------|
| Interfaz web del comprador | Cartelera, reserva, elección de tarifa si el SIA no responde, pago y reenvío de boletas. Solo captura y muestra; no decide reglas (ADR-003) | HTML + CSS + JavaScript | API de boletería (JSON / HTTPS) |
| Interfaz web del organizador | Eventos, localidades, publicación, cancelación y consulta de ventas (ADR-003) | HTML + CSS + JavaScript | API de boletería (JSON / HTTPS) |
| API de boletería | Núcleo de Clean Architecture (dominio y casos de uso) con sus adaptadores web, de persistencia y externos; arma los adaptadores según `.env` (ADR-001, ADR-002, ADR-009) | Python, FastAPI | Interfaces web, Supabase, pasarela, SIA simulado y mensajería |
| Tarea periódica de expiración | Ejecuta CU-15 cada cierto tiempo para vencer reservas aunque nadie consulte (ADR-008) | Python, dentro del proceso de la API | Caso de uso ExpirarReservas |
| Supabase | Eventos, localidades, compradores, reservas, pagos y boletas; transacciones y bloqueo de filas (ADR-004, ADR-005) | PostgreSQL (DBaaS) | API de boletería (SQL) |
| Pasarela de pago | Cobro, consulta, reembolso y confirmación tardía (ADR-006) | Mercado Pago Colombia o Wompi, sandbox (ADR-007) | API (HTTPS); webhook hacia la API |
| SIA simulado | Responde el vínculo académico de un documento; puede simular que no responde (ADR-007) | Datos de prueba en el adaptador | API (puerto ConsultaAcademica) |
| Servicio de mensajería | Envía boletas con QR, reembolsos y cancelaciones (ADR-007) | Correo SMTP o adaptador simulado | API (SMTP) |

### Concurrencia

- **Reserva y confirmación:** cada operación que aparta o libera cupo abre una transacción corta y bloquea la fila de la localidad. Dos compradores sobre el mismo último cupo se atienden en turno (ADR-005). Al reservar, asignar el descuento o confirmar tarde se bloquea antes la fila del comprador, para respetar el límite de boletas y el descuento único (ADR-011).
- **Llamadas externas:** la pasarela, el SIA y la mensajería se llaman fuera de la transacción, para no retener bloqueos mientras se espera la red (ADR-005).
- **Tiempo:** las reservas vencen de dos formas: con la tarea periódica y bajo demanda, antes de consultar cupo, reservar o confirmar un pago. Las dos usan el puerto Reloj (ADR-008).
- **Webhook:** la confirmación tardía puede llegar repetida; se procesa una sola vez por referencia externa (idempotencia, ADR-006).

## 3. Justificación

- RT-05: dos interfaces web sobre una sola API, es decir, el mismo núcleo (ADR-001, ADR-003).
- RT-03, OB-01 y QA-01: Supabase (PostgreSQL) con transacciones y bloqueo pesimista sobre la localidad y el comprador (ADR-004, ADR-005, ADR-011).
- OB-04, QA-02 y QA-03: la API solo conoce puertos; la pasarela activa y el canal de mensajería se eligen con variables de entorno (ADR-007, ADR-009).
- OB-05, RT-04 y QA-04: tarea periódica más expiración bajo demanda (ADR-008).
- R-02, QA-06 y QA-07: el pago pendiente bloquea reintentos y el webhook es idempotente (ADR-006).
- S-04: el SIA es simulado y corre como un adaptador dentro de la API (ADR-007).

## 4. Comportamiento

- [cu08-reservar-boletas.puml](../diagramas/secuencias/cu08-reservar-boletas.puml): transacción con bloqueo de la localidad en Supabase.
- [cu09-calcular-tarifa.puml](../diagramas/secuencias/cu09-calcular-tarifa.puml): consulta al SIA fuera de la transacción.
- [cu10-pagar-reserva.puml](../diagramas/secuencias/cu10-pagar-reserva.puml): llamada a la pasarela con clave de idempotencia.
- [cu11-confirmacion-tardia.puml](../diagramas/secuencias/cu11-confirmacion-tardia.puml): webhook de la pasarela hacia la API.
- [cu13-notificar-comprador.puml](../diagramas/secuencias/cu13-notificar-comprador.puml): envío por SMTP sin perder las boletas si falla.
- [cu15-expirar-reservas.puml](../diagramas/secuencias/cu15-expirar-reservas.puml): disparo periódico o bajo demanda.

## 5. Vistas relacionadas

- [Contexto](../contexto.md): de dónde vienen los actores y los sistemas externos.
- [Física](04-fisica.md): en qué nodo corre cada contenedor.
- [Desarrollo](03-desarrollo.md): cómo se organiza por dentro la API.
