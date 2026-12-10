# language: es
# Traza: CU-10, CU-08, CU-09, CU-11, CU-12, CU-13, CU-15, OB-01, OB-02, OB-04, OB-05, RN-01, RN-02, RN-03, RN-04, RN-05, S-04, S-05, S-06, S-08, R-02, QA-02, QA-04, QA-05, QA-06, QA-07, QA-09, QA-13, ADR-001, ADR-005, ADR-006, ADR-007, ADR-008, ADR-009, ADR-011
Característica: Pagar reserva
  Como comprador quiero pagar el total de mi reserva vigente mediante la pasarela configurada,
  conocer su resultado y recibir mis boletas si el pago se confirma, sin cobros duplicados.

  Antecedentes:
    Dado un reloj controlable fijado en "2026-12-10T15:00:00Z" (10:00 en Colombia)
    Y el evento publicado "Concierto universitario" inicia el "2026-12-10T17:00:00Z"
    Y su localidad General tiene aforo de 10 y precio de 30000 COP por boleta
    Y el comprador con documento "1000000010" tiene la reserva R1 de 2 boletas en General
    Y R1 fue creada a las "2026-12-10T15:00:00Z" y vence a las "2026-12-10T15:10:00Z"
    Y R1 está VIGENTE, tiene total definitivo de 45000 COP por descuento de estudiante en una boleta y no tiene pagos previos
    Y hay 0 boletas pagadas y 8 cupos disponibles en General después de reservar R1

  Escenario: CU-10-E01 — Pago aprobado de una reserva vigente
    Dado que el reloj marca "2026-12-10T15:01:00Z"
    Y la pasarela simulada responde APROBADO con referencia "P-001"
    Cuando el comprador solicita pagar R1
    Entonces se cobra una sola vez el total definitivo de 45000 COP
    Y el pago queda APROBADO con referencia "P-001" y R1 queda PAGADA
    Y se solicita emitir exactamente 2 boletas con QR mediante CU-12
    Y quedan 8 cupos disponibles, sin descontar dos veces los cupos reservados
    Y el comprador recibe el resultado aprobado
    Y se informa por separado si las boletas quedaron emitidas y si se pudieron enviar

  Escenario: CU-10-E02 — Pago rechazado y reintento dentro del plazo
    Dado que el reloj marca "2026-12-10T15:01:00Z"
    Y la pasarela simulada responde RECHAZADO con referencia "P-002"
    Cuando el comprador solicita pagar R1
    Entonces el intento queda RECHAZADO y R1 permanece VIGENTE con vencimiento a las "2026-12-10T15:10:00Z"
    Y no se emiten boletas ni se libera su cupo por el rechazo
    Cuando el reloj marca "2026-12-10T15:02:00Z" y solicita pagar nuevamente R1 con respuesta simulada APROBADO de referencia "P-003"
    Entonces existe un nuevo intento por 45000 COP, distinto del rechazado
    Y solo el segundo intento queda APROBADO y R1 queda PAGADA
    Y se solicita emitir exactamente 2 boletas una sola vez

  Escenario: CU-10-E03 — Pago pendiente
    Dado que el reloj marca "2026-12-10T15:01:00Z"
    Y la pasarela simulada responde PENDIENTE con referencia "P-004"
    Cuando el comprador solicita pagar R1
    Entonces el pago queda PENDIENTE con referencia "P-004"
    Y R1 continúa VIGENTE hasta su vencimiento original a las "2026-12-10T15:10:00Z"
    Y no se emiten boletas
    Y se informa al comprador que el pago está en verificación

  Escenario: CU-10-E04 — QA-06: bloquear otro intento mientras existe un pago pendiente
    Dado que R1 tiene un intento PENDIENTE por 45000 COP con referencia "P-004"
    Y el reloj marca "2026-12-10T15:02:00Z"
    Cuando el comprador solicita pagar R1 otras 2 veces
    Entonces se rechazan los 2 intentos nuevos y se informa que debe esperar la respuesta de la pasarela
    Y se realizan 0 llamadas adicionales de cobro y se crean 0 pagos adicionales

  Escenario: CU-10-E05 — No volver a cobrar una reserva pagada
    Dado que R1 está PAGADA y tiene un pago APROBADO de 45000 COP
    Cuando el comprador solicita pagar R1 nuevamente a las "2026-12-10T15:03:00Z"
    Entonces se rechaza el nuevo intento
    Y se realizan 0 nuevos cobros y se emiten 0 boletas adicionales

  Escenario: CU-10-E06 — QA-04: vencimiento exacto aunque exista pago pendiente
    Dado que R1 tiene un pago PENDIENTE de referencia "P-004"
    Cuando se fija el reloj en "2026-12-10T15:10:00Z" y el comprador intenta pagar R1
    Entonces se expira R1 mediante CU-15 y queda VENCIDA
    Y se liberan sus 2 cupos, quedando 10 cupos disponibles
    Y se rechaza la solicitud sin realizar un nuevo cobro
    Y el intento original continúa registrado para que CU-11 resuelva su confirmación posterior
    Y se liberan el 100 % de las reservas vencidas de la prueba sin esperar 10 minutos reales

  Escenario: CU-10-E07 — QA-05: cierre en el instante de inicio del evento
    Dado que el evento inicia a las "2026-12-10T17:00:00Z"
    Y R1 fue creada a las "2026-12-10T16:55:00Z" y vence a las "2026-12-10T17:05:00Z"
    Y la pasarela simulada responde PENDIENTE a cualquier solicitud válida
    Cuando se intenta pagar R1 a las "2026-12-10T16:59:59Z"
    Entonces el intento no se rechaza por cierre de ventas y se registra PENDIENTE
    Dado que se restablece el mismo escenario inicial sin pagos previos
    Cuando se intenta pagar R1 a las "2026-12-10T17:00:00Z" y a las "2026-12-10T17:00:01Z"
    Entonces se rechazan el 100 % de esos intentos por cierre de ventas
    Y se realizan 0 llamadas de cobro después del cierre

  Escenario: CU-10-E08 — Rechazar una reserva sin total definitivo
    Dado que R1 no tiene total definitivo porque está esperando la respuesta del SIA
    Y el reloj marca "2026-12-10T15:02:00Z"
    Cuando el comprador solicita pagar R1
    Entonces se informa que debe resolver la tarifa mediante CU-09
    Y no se registra un intento de pago ni se llama a la pasarela
    Y R1 conserva su vencimiento original

  Escenario: CU-10-E09 — Rechazar reserva inexistente
    Cuando el comprador solicita pagar una reserva inexistente "R-X"
    Entonces se informa que la reserva no existe
    Y se realizan 0 cobros y 0 emisiones

  Esquema del escenario: CU-10-E10 — Rechazar reservas o eventos no habilitados
    Dado que R1 tiene estado <reserva> y el evento tiene estado <evento>
    Y el reloj marca "2026-12-10T15:02:00Z"
    Cuando el comprador solicita pagar R1
    Entonces se rechaza el intento y se informa el motivo
    Y se realizan 0 llamadas de cobro y 0 emisiones
    Ejemplos:
      | reserva  | evento    |
      | ANULADA  | CANCELADO |
      | CANCELADA| PUBLICADO |
      | VENCIDA  | PUBLICADO |
      | VIGENTE  | CANCELADO |
      | VIGENTE  | BORRADOR  |
      | VIGENTE  | FINALIZADO|

  Escenario: CU-10-E11 — QA-06: solicitudes simultáneas e idempotencia del intento
    Dado que la pasarela simulada registra las solicitudes y mantiene PENDIENTE su respuesta
    Y el reloj marca "2026-12-10T15:01:00Z"
    Cuando se envían 2 solicitudes concurrentes de pago para R1
    Entonces solo una inicia el cobro por 45000 COP
    Y existe exactamente un pago PENDIENTE para R1
    Y no se producen cobros duplicados
    Cuando se repite el mismo intento por su clave de idempotencia ante una respuesta incierta
    Entonces no se genera otro cobro efectivo ni se crea otro intento

  Escenario: CU-10-E12 — QA-02: intercambiar pasarelas por configuración
    Dado que el sistema dispone de los adaptadores Mercado Pago y Wompi en modo de demostración simulado
    Y ambos están preparados para responder APROBADO a un intento por 45000 COP
    Cuando se ejecuta el flujo E01 con Mercado Pago y después con Wompi, usando reservas independientes equivalentes y cambiando solo la configuración
    Entonces ambas compras presentan los mismos estados canónicos y montos
    Y el historial de Git muestra 0 archivos del dominio o de los casos de uso modificados para incorporar el segundo adaptador
    Y se editan 0 archivos de código para activar el otro adaptador

  Escenario: CU-10-E13 — QA-13: regla de dependencia
    Dado que están implementados el caso de uso, sus puertos y adaptadores
    Cuando se revisan las importaciones y lecturas de configuración de los archivos del núcleo en la revisión del PR y en main
    Entonces existen 0 archivos del núcleo que importan infraestructura, frameworks, ORM o SDK de proveedores
    Y existen 0 lecturas directas de variables de entorno o del reloj del sistema en el núcleo

  Escenario: CU-10-E14 — QA-09: recorrido de compra integrado
    Dado un comprador de prueba con documento "1000000010" que selecciona 2 boletas de General
    Y el SIA simulado confirma que es estudiante y la pasarela simulada aprueba de inmediato los 45000 COP
    Y están disponibles CU-07, CU-08, CU-09, CU-12 y CU-13, con mensajería de demostración
    Cuando completa el recorrido desde la selección de localidad hasta el pago
    Entonces recibe las 2 boletas con QR en menos de 3 minutos medidos de extremo a extremo

  Escenario: CU-10-E15 — Mantener la referencia y la reserva ante una respuesta incierta
    Dado que el reloj marca "2026-12-10T15:01:00Z"
    Y la pasarela simulada recibe el intento por 45000 COP pero se pierde la respuesta de red
    Cuando el sistema no puede determinar si el proveedor cobró
    Entonces no considera rechazado el intento sin confirmación de la pasarela
    Y mantiene el intento PENDIENTE con su identidad y clave de idempotencia
    Y bloquea nuevos cobros para R1 mientras se verifica el intento original
    Y no emite boletas ni extiende el plazo de la reserva

  Escenario: CU-10-E16 — Confirmar una reserva gratuita sin cobro externo
    Dado que R1 tiene total definitivo de 0 COP porque el precio de General es 0 COP
    Y el reloj marca "2026-12-10T15:01:00Z"
    Cuando el comprador solicita pagar R1
    Entonces se registra una única operación aprobada de 0 COP y R1 queda PAGADA
    Y se realizan 0 llamadas a la pasarela de pago
    Y se solicita emitir exactamente 2 boletas mediante CU-12
    Y quedan 8 cupos disponibles, sin descontar dos veces los cupos reservados
    Cuando el comprador solicita pagar R1 nuevamente
    Entonces se rechaza la solicitud sin crear otra operación ni emitir otras boletas

  Esquema del escenario: CU-10-E17 — Conservar una aprobación recibida fuera de las condiciones de confirmación normal
    Dado que R1 tiene total definitivo de 45000 COP
    Y el reloj marca "<solicitud>"
    Y R1 vence en "<vence>" y el evento inicia en "<inicio>"
    Y se admite un único intento de pago de R1 antes de que cambien las condiciones
    Cuando la pasarela simulada responde APROBADO con referencia "P-TARDIO" en "<respuesta>" y la reserva y el evento se encuentran en los estados <reserva> y <evento>
    Entonces se conserva de forma persistente la aprobación recibida, su referencia y la identidad del intento original
    Y el intento permanece pendiente de resolución por CU-11, sin registrar un rechazo ficticio
    Y CU-10 no confirma la reserva ni solicita emisión de boletas ni inicia otro cobro
    Y el comprador recibe un resultado pendiente de resolución
    Cuando el sistema reinicia y recupera el resultado pendiente
    Entonces la aprobación permanece disponible para CU-11 desde infraestructura
    Y la resolución posterior no requiere efectuar un nuevo cobro
    Ejemplos:
      | solicitud            | vence                | inicio               | respuesta            | reserva | evento    |
      | 2026-12-10T15:01:00Z | 2026-12-10T15:10:00Z | 2026-12-10T17:00:00Z | 2026-12-10T15:10:00Z | VENCIDA | PUBLICADO |
      | 2026-12-10T15:01:00Z | 2026-12-10T15:10:00Z | 2026-12-10T15:05:00Z | 2026-12-10T15:05:00Z | VIGENTE | PUBLICADO |
      | 2026-12-10T15:01:00Z | 2026-12-10T15:10:00Z | 2026-12-10T17:00:00Z | 2026-12-10T15:02:00Z | ANULADA | CANCELADO |

  # Emisión y envío (CU-12) se informan por separado. Con el pago aprobado, el mensaje es:
  #   - emitidas y enviadas: "Pago aprobado. Sus boletas fueron enviadas."
  #   - emitidas y no enviadas: "Pago aprobado. Sus boletas quedaron emitidas, pero no se
  #     pudieron enviar. Reinténtelo en Reenviar boletas."
  #   - emitidas sin intento de envío en esta solicitud, porque otra ejecución las emitió:
  #     "Pago aprobado. Sus boletas quedaron emitidas."
  #   - no emitidas: "Pago aprobado. Sus boletas todavía no se han emitido; el sistema lo
  #     reintentará."
  # Los escenarios son independientes; los datos específicos de cada escenario sustituyen los del antecedente cuando corresponda.
  # Aclaraciones resueltas y aprobadas: total cero sin cargo externo; aprobación fuera de las condiciones normales conservada para CU-11 desde infraestructura.
  # La demostración inicial usa Mercado Pago y Wompi simulados (S-04); no acredita una integración sandbox real.
  # No quedan marcas de aclaración abiertas. Los escenarios integrados requieren los CU indicados en la traza.
