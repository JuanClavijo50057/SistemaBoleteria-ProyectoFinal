# Vista de escenarios (+1): diagramas de secuencia

> El +1 de 4+1: los escenarios recorren las otras cuatro vistas y las validan. Diagramas: [diagramas/secuencias/](../diagramas/secuencias/). Para todos los interesados. Notación: diagrama UML de secuencia.

## 1. Presentación principal

Hay un diagrama de secuencia por cada caso de uso primario de drivers.md §4. Cada uno muestra el camino normal y las alternativas que más condicionan la arquitectura: sobreventa, cierre de venta, falla del SIA, pago pendiente, confirmación tardía, falla de mensajería y vencimiento de reservas. Los participantes son los componentes de la [vista de desarrollo](03-desarrollo.md): interfaz web, router, caso de uso, puertos y repositorios en Supabase.

## 2. Catálogo de elementos

| Escenario | Caso de uso | Diagrama | Escenarios de calidad | ADR |
|-----------|-------------|----------|-----------------------|-----|
| Dos compradores sobre el último cupo; reserva desde la hora de inicio | CU-08 Reservar boletas | [cu08-reservar-boletas.puml](../diagramas/secuencias/cu08-reservar-boletas.puml) | QA-01, QA-04, QA-05 | ADR-005, ADR-008, ADR-011 |
| Estudiante, egresado o ambos; el SIA no responde | CU-09 Calcular tarifa diferencial | [cu09-calcular-tarifa.puml](../diagramas/secuencias/cu09-calcular-tarifa.puml) | QA-08, QA-11 | ADR-007, ADR-011 |
| Pago aprobado, rechazado o pendiente; reintento con pago pendiente | CU-10 Pagar reserva | [cu10-pagar-reserva.puml](../diagramas/secuencias/cu10-pagar-reserva.puml) | QA-02, QA-05, QA-06 | ADR-006, ADR-007, ADR-008 |
| La confirmación llega con la reserva vencida, sin cupo, después del inicio o con el evento cancelado | CU-11 Procesar confirmación tardía | [cu11-confirmacion-tardia.puml](../diagramas/secuencias/cu11-confirmacion-tardia.puml) | QA-06, QA-07 | ADR-005, ADR-006, ADR-008, ADR-011 |
| Emisión de boletas y falla del servicio de mensajería | CU-13 Notificar al comprador (con CU-12) | [cu13-notificar-comprador.puml](../diagramas/secuencias/cu13-notificar-comprador.puml) | QA-03, QA-10, QA-12 | ADR-007, ADR-009, ADR-010 |
| Pasan 10 minutos sin pago; se adelanta el reloj controlable | CU-15 Expirar reservas vencidas | [cu15-expirar-reservas.puml](../diagramas/secuencias/cu15-expirar-reservas.puml) | QA-04 | ADR-005, ADR-008 |

## 3. Justificación

- drivers.md §4: CU-08, CU-09, CU-10, CU-11, CU-13 y CU-15 son los casos que tocan los puertos externos, el reloj o la integridad de los datos.
- Cada escenario de QA-01 a QA-12 tiene al menos una secuencia donde se ve su medida de respuesta, en las notas `note across`. La excepción es QA-09 (compra en menos de 3 minutos), que se mide sobre el recorrido completo CU-08 → CU-09 → CU-10 → CU-13.
- QA-13 (regla de dependencia) no tiene secuencia: se verifica en la revisión de cada pull request.

## 4. Comportamiento

Orden sugerido de lectura, siguiendo el flujo de compra: CU-08 → CU-09 → CU-10 → CU-13. Después, los caminos del tiempo y de los pagos tardíos: CU-15 → CU-11.

## 5. Vistas relacionadas

- [Lógica](01-logica.md): qué estados cambia cada secuencia.
- [Procesos](02-procesos.md): qué contenedores participan.
- [Desarrollo](03-desarrollo.md): qué componentes y puertos participan.
- [Física](04-fisica.md): por qué nodos pasa cada secuencia.
