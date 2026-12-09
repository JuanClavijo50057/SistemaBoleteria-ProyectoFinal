# Vista lógica: modelo de dominio

> Las abstracciones clave del Sistema de Boletería. Diagrama: [01-logica.puml](../diagramas/01-logica.puml). Para usuarios finales, analistas y programadores. Notación: UML (C4 no tiene un diagrama para esta vista).

## 1. Presentación principal

Muestra los conceptos del negocio (eventos, localidades, compradores, reservas, pagos y boletas) y cómo se relacionan. Estas clases viven en `domain/`, el centro de Clean Architecture (ADR-001), y no dependen de FastAPI, de Supabase ni de ningún proveedor. Las multiplicidades guardan reglas del negocio: `1..4` boletas por reserva (RN-02), `1..*` localidades por evento y `0..*` pagos por reserva, porque un pago rechazado permite reintentar. Los casos de uso y los puertos no están aquí: se ven en la [vista de desarrollo](03-desarrollo.md).

Diagrama: [diagramas/01-logica.puml](../diagramas/01-logica.puml)

## 2. Catálogo de elementos

| Entidad | Qué representa | Atributos clave | Regla del negocio |
|---------|----------------|-----------------|-------------------|
| Evento (abstracta) | Concierto, obra de teatro o conferencia | nombre, fecha, hora de inicio, lugar, estado | Solo publicado aparece en la cartelera; desde la hora de inicio se cierra la venta (`ventaCerrada(ahora)`, RN-01) |
| Concierto, ObraTeatro, Conferencia | Tipos de evento | (heredan de Evento) | Comparten las mismas reglas de Evento |
| Localidad | Zona del escenario con aforo y precio propios | nombre, aforo, cupo disponible, precio en COP | Se modifica solo con el evento en borrador; cupo = aforo − pagadas − reservas vigentes; nunca se aparta más que el cupo (OB-01) |
| Comprador (abstracta) | Persona que compra, identificada por documento | documento, correo, celular | Sin contraseña; el documento es su llave única y se conservan el correo y el celular de la primera compra (RN-02, S-09) |
| Estudiante, Egresado, General | Clasificación según el SIA | porcentaje de descuento | 50 %, 30 % y 0 %; si es estudiante y egresado, se clasifica como Estudiante (RN-04) |
| Tarifa (interfaz) | Contrato de cálculo del precio | — | Descuento a una sola boleta por evento, la del comprador; montos enteros redondeados al peso (RN-04, S-02, S-08) |
| Reserva | Cupos apartados de una localidad de un evento | cantidad, total, descuento aplicado, creadaEn, expiraEn, estado | De 1 a 4 boletas; dura 10 minutos aunque el pago esté pendiente (RN-03); máximo 4 boletas por evento sumando vigentes y pagadas (RN-02) |
| Pago | Intento de cobro de una reserva | monto, pasarela, referencia externa, estado, creadoEn | Con un pago pendiente no se permite otro intento (QA-06, ADR-006) |
| Boleta | Entrada emitida por cada cupo pagado | código, imagen QR, valor, con descuento, estado | Código único, aleatorio y no consecutivo con su QR (RN-05, ADR-010) |

Ciclo de vida del Evento (`EstadoEvento`):

| Estado | Significado | Transiciones válidas |
|--------|-------------|----------------------|
| BORRADOR | Se registra y se editan sus datos y localidades (CU-02, CU-03) | PUBLICADO, ELIMINADO |
| PUBLICADO | Está en la cartelera y acepta reservas; sus localidades quedan congeladas (CU-04) | CANCELADO, FINALIZADO |
| CANCELADO | El organizador lo canceló: sale de la cartelera, se anulan reservas y se reembolsan pagos (CU-05) | (final) |
| FINALIZADO | Ya ocurrió | (final) |
| ELIMINADO | Se descartó estando en borrador | (final) |

Ciclo de vida de la Reserva (`EstadoReserva`):

| Estado | Significado | Transiciones válidas |
|--------|-------------|----------------------|
| VIGENTE | Cupo apartado por 10 minutos (CU-08) | PAGADA, VENCIDA, ANULADA, CANCELADA |
| PAGADA | El pago fue aprobado y se emitieron las boletas (CU-10, CU-11) | (final) |
| VENCIDA | Pasaron 10 minutos sin pago aprobado; el cupo se libera (CU-15) | PAGADA, si llega una confirmación tardía, hay cupo y no se superan las 4 boletas ni se repite el descuento (CU-11, ADR-011) |
| ANULADA | El evento se canceló (CU-05) | (final) |
| CANCELADA | El comprador la canceló porque el SIA no respondió; libera el cupo (S-06) | (final) |

Ciclo de vida del Pago (`EstadoPago`):

| Estado | Significado | Transiciones válidas |
|--------|-------------|----------------------|
| PENDIENTE | La pasarela aún no responde; bloquea otros intentos sobre la reserva | APROBADO, RECHAZADO |
| APROBADO | Cobro confirmado | REEMBOLSADO |
| RECHAZADO | Cobro negado; la reserva sigue vigente para reintentar | (final) |
| REEMBOLSADO | Se devolvió el dinero por falta de cupo, inicio del evento o cancelación (CU-16) | (final) |

## 3. Justificación

- CU-02 a CU-05: de ellos salen Evento, Localidad y `EstadoEvento`, incluido CANCELADO.
- CU-08, CU-10 y CU-11: de ellos salen Reserva, Pago y sus estados.
- CU-09 y RN-04: la jerarquía de Comprador con la interfaz Tarifa deja el descuento en el dominio, sin depender del SIA.
- CU-12, RN-05 y QA-10: Boleta guarda el código y la imagen QR; cómo se generan queda detrás de un puerto (ADR-010).
- RN-03 y RT-04: Reserva y Evento reciben `ahora` como parámetro, nunca leen la hora del sistema (ADR-008).
- OB-01 y QA-01: Localidad aparta y libera cupo; el bloqueo que evita la sobreventa lo pone el adaptador de persistencia (ADR-005), que también bloquea al comprador para proteger el límite de boletas y el descuento único (ADR-011).
- RT-01 y QA-13: ninguna clase de esta vista importa frameworks, base de datos ni proveedores.

## 4. Comportamiento

Los diagramas de secuencia cambian el estado de los conceptos. [CU-08](../diagramas/secuencias/cu08-reservar-boletas.puml) crea una Reserva VIGENTE y aparta cupo. [CU-09](../diagramas/secuencias/cu09-calcular-tarifa.puml) clasifica al Comprador y fija el total de la Reserva; si el SIA no responde y el comprador desiste, la Reserva pasa a CANCELADA. [CU-10](../diagramas/secuencias/cu10-pagar-reserva.puml) crea el Pago y, si se aprueba, pasa la Reserva a PAGADA. [CU-11](../diagramas/secuencias/cu11-confirmacion-tardia.puml) confirma o reembolsa un Pago PENDIENTE. [CU-13](../diagramas/secuencias/cu13-notificar-comprador.puml) muestra la emisión de las Boletas. [CU-15](../diagramas/secuencias/cu15-expirar-reservas.puml) pasa las Reservas a VENCIDA.

## 5. Vistas relacionadas

- [Desarrollo](03-desarrollo.md): estas entidades viven en `domain/` y los casos de uso las usan.
- [Procesos](02-procesos.md): se guardan en Supabase (PostgreSQL).
