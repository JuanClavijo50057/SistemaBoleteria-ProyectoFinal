# language: es
# Traza: CU-12, CU-05, CU-10, CU-11, CU-13, CU-14, CU-16, OB-01, OB-02, OB-04, RN-04, RN-05, S-04, S-07, S-08, S-09, RT-01, RT-02, RT-04, QA-09, QA-10, QA-12, QA-13, ADR-001, ADR-007, ADR-009, ADR-010
Característica: Emitir boletas con QR
  Como comprador de eventos culturales de la Universidad de Caldas
  quiero recibir, al confirmarse mi pago, una boleta con código único y QR por cada cupo que compré
  para poder demostrar mi entrada sin que otra persona pueda adivinarla o falsificarla.

  # Reglas tomadas de las fuentes:
  # - Al confirmarse el pago se emite una boleta por cupo, con código único, aleatorio
  #   y no consecutivo, y la imagen de su QR (drivers.md §2, RN-05, ADR-010).
  # - La emisión la piden el pago de la reserva (CU-10) o la confirmación tardía
  #   aceptada (CU-11), y las boletas emitidas se entregan a CU-13 para notificarlas.
  # - Cada boleta tiene código, imagen QR, valor, marca de descuento y estado
  #   (vista lógica).
  # - El descuento lo lleva una sola boleta y los montos son enteros en pesos
  #   (RN-04, S-08). El total y el descuento los fija CU-09; CU-12 no los recalcula.
  # - Una falla de mensajería no puede hacer perder boletas (QA-12, S-07).
  #
  # Reglas aclaradas y aprobadas por el equipo:
  # - El QR codifica únicamente el código de la boleta.
  # - Una boleta nace en estado EMITIDA y pasa a ANULADA, que es final, cuando se anula
  #   por reembolso (CU-16) o por cancelación del evento (CU-05). No hay estado de
  #   boleta usada: el control de acceso está fuera del alcance (vision.md §3).
  # - La emisión de una reserva es de todas sus boletas o de ninguna.
  # - Se hacen máximo 3 intentos para generar un código libre para cada boleta; si los
  #   3 están repetidos, la emisión falla.
  # - Una emisión que falló la reintenta el sistema de forma periódica, sin que nadie
  #   tenga que pedirlo: cada 60 segundos reales si no se indica otro intervalo. El
  #   intervalo se cambia por configuración, sin editar código, y debe ser un número
  #   entero de segundos, mínimo 1 (RT-02, ADR-009).
  # - Se informa por separado si las boletas quedaron emitidas y si se pudieron enviar.
  # - Repetir la orden de emisión de una reserva ya emitida no vuelve a enviar nada.
  # - Dos códigos son consecutivos si son incrementales, como 1, 2, 3 o BOLETA-001,
  #   BOLETA-002; eso es lo que no se permite (RN-05).

  Antecedentes:
    Dado que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado PUBLICADO, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Y que el evento tiene la localidad "Balcón" con aforo 40 y precio 33333 COP
    Y que el evento tiene la localidad "Gradería" con aforo 50 y precio 0 COP
    Y que el comprador con documento 1053000001 tiene registrados el correo "comprador1@example.com" y el celular "3000000001"
    Y que la pasarela y la mensajería son simuladas

  Escenario: CU-12-E01 - Emitir las boletas al confirmarse el pago
    Dado que el comprador con documento 1053000001 reservó 2 boletas en "Platea" a las 10:00 por un total de 100000 COP
    Y que la pasarela simulada respondió APROBADO a su pago a las 10:01, por lo que la reserva está PAGADA
    Cuando se emiten las boletas de la reserva
    Entonces se emiten exactamente 2 boletas en estado EMITIDA
    Y cada boleta tiene un código distinto y su propia imagen QR
    Y el QR de cada boleta codifica únicamente el código de esa boleta
    Y cada boleta tiene un valor de 50000 COP y no está marcada con descuento
    Y las 2 boletas quedan registradas y asociadas a la reserva
    Y las 2 boletas se entregan a CU-13 para enviarlas a "comprador1@example.com" y "3000000001"

  Esquema del escenario: CU-12-E02 - Emitir una boleta por cada cupo pagado
    Dado que el comprador con documento 1053000001 tiene una reserva PAGADA de <cantidad> boletas en "Platea"
    Cuando se emiten las boletas de la reserva
    Entonces se emiten exactamente <cantidad> boletas
    Y hay <cantidad> códigos distintos y <cantidad> imágenes QR
    Y el cupo disponible de "Platea" es <cupo>, sin descontar dos veces los cupos pagados

    Ejemplos:
      | cantidad | cupo |
      | 1        | 99   |
      | 2        | 98   |
      | 3        | 97   |
      | 4        | 96   |

  Esquema del escenario: CU-12-E03 - Registrar en cada boleta su valor y el descuento
    Dado que el comprador con documento 1053000001 tiene una reserva PAGADA de 2 boletas en "<localidad>"
    Y que la reserva tiene <descuento> y un total pagado de <total> COP
    Cuando se emiten las boletas de la reserva
    Entonces <con descuento> boletas quedan marcadas con descuento
    Y los valores de las 2 boletas son <valores> COP
    Y la suma de los valores es <total> COP

    Ejemplos:
      | localidad | descuento                              | total  | con descuento | valores       |
      | Platea    | descuento de estudiante en una boleta  | 75000  | 1             | 25000 y 50000 |
      | Platea    | descuento de egresado en una boleta    | 85000  | 1             | 35000 y 50000 |
      | Platea    | ningún descuento                       | 100000 | 0             | 50000 y 50000 |
      | Balcón    | descuento de egresado en una boleta    | 56666  | 1             | 23333 y 33333 |

  Escenario: CU-12-E04 - Emitir tras una confirmación tardía aceptada
    Dado que el comprador con documento 1053000001 reservó 2 boletas en "Platea" a las 10:00
    Y que la pasarela simulada respondió PENDIENTE a su pago a las 10:02
    Y que el reloj controlable indica las 10:12 y la reserva está VENCIDA
    Y que hay cupo en "Platea"
    Cuando la pasarela simulada confirma el pago como APROBADO y CU-11 acepta la compra
    Entonces la reserva queda en estado PAGADA
    Y se emiten exactamente 2 boletas con código y QR
    Y las 2 boletas se entregan a CU-13

  Escenario: CU-12-E05 - Emitir las boletas de una reserva gratuita
    Dado que el comprador con documento 1053000001 reservó 2 boletas en "Gradería" por un total de 0 COP
    Y que la reserva quedó PAGADA sin ningún cobro en la pasarela simulada
    Cuando se emiten las boletas de la reserva
    Entonces se emiten exactamente 2 boletas con código y QR
    Y cada boleta tiene un valor de 0 COP
    Y las 2 boletas se entregan a CU-13

  Esquema del escenario: CU-12-E06 - No emitir boletas sin una compra confirmada
    Dado que el comprador con documento 1053000001 tiene una reserva de 2 boletas en "Platea"
    Y que <situación>
    Cuando <suceso>
    Entonces se emiten 0 boletas
    Y no se entrega ninguna boleta a CU-13

    Ejemplos:
      | situación                                                                    | suceso                                                 |
      | la reserva está VIGENTE y su pago está PENDIENTE                             | la pasarela simulada responde PENDIENTE                |
      | la reserva está VIGENTE y su pago fue RECHAZADO                              | la pasarela simulada responde RECHAZADO                |
      | la reserva está VENCIDA y no tiene ningún pago aprobado                      | se pide emitir sus boletas                             |
      | la reserva está ANULADA porque el evento se canceló                          | se pide emitir sus boletas                             |
      | la reserva está VENCIDA, tiene el pago PENDIENTE y ya no hay cupo en "Platea" | la pasarela simulada confirma APROBADO y CU-11 reembolsa |

  Escenario: CU-12-E07 - No duplicar boletas al repetir la emisión
    Dado que la reserva PAGADA de 2 boletas del comprador 1053000001 ya tiene sus 2 boletas emitidas
    Cuando se vuelve a pedir la emisión de esa reserva
    Entonces la reserva sigue teniendo exactamente 2 boletas
    Y las boletas conservan los mismos códigos, imágenes QR y valores
    Y se informa que las boletas de la reserva están emitidas
    Y no se vuelve a entregar ninguna boleta a CU-13

  Escenario: CU-12-E08 - No duplicar boletas con dos emisiones simultáneas
    Dado que existe una reserva PAGADA de 4 boletas en "Platea" que todavía no tiene boletas
    Cuando se piden 2 emisiones de esa reserva al mismo tiempo
    Entonces la reserva queda con exactamente 4 boletas
    Y hay 0 códigos repetidos
    Y las 4 boletas se entregan a CU-13 una sola vez

  Escenario: CU-12-E09 - Generar otro código cuando el código ya existe
    Dado que ya existe una boleta emitida con el código "C-REPETIDO"
    Y que el comprador con documento 1053000001 tiene una reserva PAGADA de 1 boleta en "Platea"
    Y que el generador entrega primero "C-REPETIDO" y después "C-NUEVO"
    Cuando se emiten las boletas de la reserva
    Entonces la nueva boleta queda con el código "C-NUEVO" y el QR de ese código
    Y la boleta que ya tenía "C-REPETIDO" no cambia
    Y no existen dos boletas con el mismo código

  Escenario: CU-12-E10 - No registrar ninguna boleta si la emisión falla a medias
    Dado que el comprador con documento 1053000001 tiene una reserva PAGADA de 4 boletas en "Platea" con un pago APROBADO de 200000 COP
    Y que el generador falla al producir la imagen QR de la tercera boleta
    Cuando se emiten las boletas de la reserva
    Entonces la reserva queda con 0 boletas
    Y no se entrega ninguna boleta a CU-13
    Y el pago permanece APROBADO y la reserva permanece PAGADA
    Y se realizan 0 cobros nuevos y 0 reembolsos
    Y el cupo disponible de "Platea" sigue siendo 96
    Y se informa que las boletas no quedaron emitidas, sin decir al comprador que fueron enviadas

  Escenario: CU-12-E11 - QA-12 - No perder boletas si falla la mensajería
    Dado que la mensajería simulada responde con error al enviar
    Y que el comprador con documento 1053000001 tiene una reserva PAGADA de 2 boletas en "Platea"
    Cuando se emiten las boletas de la reserva
    Entonces las 2 boletas quedan registradas en estado EMITIDA, con su código y su QR
    Y el pago permanece APROBADO y la reserva permanece PAGADA
    Y 0 boletas se pierden por la falla de mensajería
    Y las boletas quedan disponibles para reenviarlas (CU-14) a "comprador1@example.com" y "3000000001"
    Y se informa que las boletas quedaron emitidas y que no se pudieron enviar
    Y la pantalla de pago muestra "Pago aprobado. Sus boletas quedaron emitidas, pero no se pudieron enviar. Reinténtelo en Reenviar boletas."

  Escenario: CU-12-E12 - QA-10 - Emitir códigos únicos y no consecutivos
    Dado que existe además el evento "Obra de teatro" en estado PUBLICADO, con la localidad "Sala" de aforo 60 y precio 20000 COP
    Y que 15 compradores distintos tienen cada uno una reserva PAGADA de 4 boletas en "Platea"
    Y que otros 10 compradores distintos tienen cada uno una reserva PAGADA de 4 boletas en "Sala"
    Cuando se emiten las boletas de las 25 reservas
    Entonces se emiten 100 boletas, cada una con su código y su QR
    Y hay 0 códigos repetidos
    Y 0 pares de códigos emitidos uno después del otro son incrementales, como 1 y 2 o BOLETA-001 y BOLETA-002

  # Se comprueba cuando estén disponibles CU-07, CU-08, CU-09, CU-10 y CU-13.
  Escenario: CU-12-E13 - QA-09 - Recibir las boletas en menos de 3 minutos
    Dado que la pasarela simulada responde APROBADO de inmediato
    Y que la mensajería simulada registra cada envío
    Cuando el comprador con documento 1053000001 selecciona 2 boletas en "Platea" y completa la compra
    Entonces recibe por mensajería sus 2 boletas con QR
    Y pasan menos de 3 minutos desde la selección de la localidad hasta la recepción del QR

  # QA-13: restricción transversal verificable en la revisión del cambio.
  Escenario: CU-12-E14 - QA-13 - Preservar la independencia del núcleo
    Dado que se han realizado cambios para construir CU-12
    Cuando se revisan las dependencias del núcleo antes de integrar los cambios
    Entonces se comprueba que 0 archivos del núcleo importan adaptadores, frameworks, ORM, la librería de QR o librerías externas de generación de códigos
    Y no se integra ningún cambio que incumpla la regla de dependencia

  Esquema del escenario: CU-12-E15 - Intentar máximo 3 veces generar un código libre
    Dado que ya existe una boleta emitida con el código "C-REPETIDO"
    Y que el comprador con documento 1053000001 tiene una reserva PAGADA de 1 boleta en "Platea"
    Y que el generador entrega "C-REPETIDO" <repetidos> veces seguidas y después "C-NUEVO"
    Cuando se emiten las boletas de la reserva
    Entonces se hacen 3 intentos de generar el código
    Y la reserva queda con <boletas> boletas
    Y el pago permanece APROBADO y la reserva permanece PAGADA

    Ejemplos:
      | repetidos | boletas |
      | 2         | 1       |
      | 3         | 0       |

  Escenario: CU-12-E16 - Reintentar automáticamente una emisión que falló
    Dado que la emisión de una reserva PAGADA de 2 boletas del comprador 1053000001 falló y la reserva tiene 0 boletas
    Y que el generador sigue fallando
    Y que la configuración no indica el intervalo de reintento
    Cuando pasan 60 segundos reales y el sistema reintenta la emisión
    Entonces la reserva sigue con 0 boletas y en estado PAGADA
    Cuando el generador vuelve a funcionar y nadie pide la emisión
    Entonces en máximo 60 segundos reales, más lo que tarde la ejecución, la reserva queda con exactamente 2 boletas, con códigos distintos y sus QR
    Y las 2 boletas se entregan a CU-13 una sola vez
    Y se realizan 0 cobros nuevos

  Escenario: CU-12-E17 - Reintentar con el intervalo configurado
    Dado que la configuración fija el intervalo de reintento en 10 segundos
    Y que la emisión de una reserva PAGADA de 2 boletas del comprador 1053000001 falló y la reserva tiene 0 boletas
    Cuando el generador vuelve a funcionar y nadie pide la emisión
    Entonces en máximo 10 segundos reales, más lo que tarde la ejecución, la reserva queda con exactamente 2 boletas
    Y para cambiar el intervalo se editaron 0 archivos de código

  Esquema del escenario: CU-12-E18 - No arrancar con un intervalo de reintento inválido
    Dado que la configuración fija el intervalo de reintento en "<valor>"
    Cuando se inicia el sistema
    Entonces el sistema no arranca
    Y muestra un mensaje que indica que el intervalo no es válido

    Ejemplos:
      | valor |
      | 0     |
      | -5    |
      | 1.5   |
      | abc   |

  # Límites de CU-12: el cobro se verifica en CU-10, la decisión de aceptar o reembolsar
  # una confirmación tardía en CU-11, el contenido y envío del mensaje en CU-13, el
  # reenvío en CU-14, y la anulación de boletas por reembolso o cancelación en CU-16 y
  # CU-05. Las partes de E04, E06, E11 y E13 que dependen de esos casos se comprueban
  # al disponer de ellos.
