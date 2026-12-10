# language: es
# Traza: CU-15, RN-01, RN-02, RN-03, S-02, S-04, S-05, S-06, RT-02, RT-04, QA-04, QA-05, QA-11, QA-13, ADR-001, ADR-005, ADR-006, ADR-008, ADR-009, ADR-011
Característica: Expirar reservas vencidas
  Como organizador de eventos culturales de la Universidad de Caldas
  quiero que el sistema venza las reservas que cumplieron su plazo sin un pago aprobado
  para que su cupo vuelva a estar disponible para otros compradores.

  # Reglas tomadas de las fuentes:
  # - La reserva dura exactamente 10 minutos, aunque tenga un pago PENDIENTE (RN-03).
  # - Una reserva está vencida cuando su hora de expiración es menor o igual que
  #   la hora del reloj (drivers.md §2, QA-04).
  # - Solo una reserva VIGENTE pasa a VENCIDA (vista lógica, ciclo de vida de la Reserva).
  # - La expiración se ejecuta de forma periódica y bajo demanda, antes de consultar
  #   cupo, reservar o confirmar un pago (S-05, ADR-008).
  # - Cupo disponible = aforo − boletas pagadas − boletas en reservas vigentes.
  #
  # Reglas aclaradas y aprobadas por el equipo:
  # - La expiración periódica se ejecuta cada 60 segundos reales si no se indica otro
  #   intervalo. El intervalo se cambia por configuración, sin editar código, y debe
  #   ser un número entero de segundos, mínimo 1 (RT-02, ADR-009).
  # - Sin que nadie consulte, reserve ni pague, una reserva vencida queda VENCIDA en
  #   máximo el intervalo más lo que tarde la ejecución de la expiración.
  # - Toda consulta de cupo expira antes las reservas vencidas, incluida la consulta
  #   de ventas del organizador (CU-06, S-05).
  # - La confirmación tardía (CU-11) ejecuta la expiración antes de revisar el cupo y
  #   vuelve a comprobar el vencimiento al resolver el pago (S-05, ADR-008).
  # - La hora de inicio del evento no adelanta el vencimiento: desde esa hora se
  #   rechazan reservas y pagos (RN-01) y cada reserva vigente vence a sus 10 minutos
  #   (RN-03).

  Antecedentes:
    Dado que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado PUBLICADO, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP

  Escenario: CU-15-E01 - Vencer de forma periódica una reserva que cumplió 10 minutos
    Dado que el comprador con documento 1053000001 reservó 2 boletas en "Platea" a las 10:00
    Y que el cupo disponible de "Platea" es 98
    Cuando el reloj controlable se adelanta a las 10:10
    Y se ejecuta la expiración periódica
    Entonces la reserva queda en estado VENCIDA
    Y el cupo disponible de "Platea" es 100

  Esquema del escenario: CU-15-E02 - Vencer exactamente al cumplirse el plazo
    Dado que el comprador con documento 1053000001 reservó 2 boletas en "Platea" a las 10:00:00
    Y que el reloj controlable indica las <hora>
    Cuando se ejecuta la expiración
    Entonces la reserva queda en estado <estado>
    Y el cupo disponible de "Platea" es <cupo>

    Ejemplos:
      | hora     | estado  | cupo |
      | 10:09:59 | VIGENTE | 98   |
      | 10:10:00 | VENCIDA | 100  |
      | 10:10:01 | VENCIDA | 100  |

  Escenario: CU-15-E03 - Vencer solo las reservas que cumplieron el plazo en varias localidades
    Dado que el evento tiene además la localidad "Balcón" con aforo 40 y precio 30000 COP
    Y que existen las siguientes reservas:
      | documento  | localidad | boletas | creada a las |
      | 1053000001 | Platea    | 2       | 10:00        |
      | 1053000002 | Balcón    | 4       | 10:00        |
      | 1053000003 | Platea    | 1       | 10:05        |
    Cuando el reloj controlable se adelanta a las 10:10
    Y se ejecuta la expiración
    Entonces las reservas de 1053000001 y 1053000002 quedan en estado VENCIDA
    Y la reserva de 1053000003 permanece en estado VIGENTE
    Y el cupo disponible de "Platea" es 99
    Y el cupo disponible de "Balcón" es 40

  Esquema del escenario: CU-15-E04 - Vencer la reserva sin importar el estado de su pago no aprobado
    Dado que el comprador con documento 1053000001 reservó 2 boletas en "Platea" a las 10:00
    Y que la reserva tiene <intento de pago>
    Cuando el reloj controlable se adelanta a las 10:10
    Y se ejecuta la expiración
    Entonces la reserva queda en estado VENCIDA
    Y el cupo disponible de "Platea" es 100
    Y <resultado del pago>

    Ejemplos:
      | intento de pago                                                                | resultado del pago               |
      | ningún intento de pago                                                         | no se registra ningún pago       |
      | un pago PENDIENTE porque la pasarela simulada respondió pendiente a las 10:02  | el pago permanece en PENDIENTE   |
      | un pago RECHAZADO porque la pasarela simulada respondió rechazado a las 10:02  | el pago permanece en RECHAZADO   |

  Esquema del escenario: CU-15-E05 - No modificar las reservas que ya no están vigentes
    Dado que existe una reserva de 2 boletas en "Platea", creada a las 10:00, en estado <estado>
    Y que el cupo disponible de "Platea" es <cupo>
    Cuando el reloj controlable se adelanta a las 10:10
    Y se ejecuta la expiración
    Entonces la reserva permanece en estado <estado>
    Y el cupo disponible de "Platea" sigue siendo <cupo>

    Ejemplos:
      | estado    | cupo |
      | PAGADA    | 98   |
      | VENCIDA   | 100  |
      | ANULADA   | 100  |
      | CANCELADA | 100  |

  Escenario: CU-15-E06 - Liberar el cupo una sola vez aunque la expiración se repita
    Dado que el comprador con documento 1053000001 reservó 2 boletas en "Platea" a las 10:00
    Y que el reloj controlable indica las 10:10
    Cuando coinciden la expiración periódica y la expiración bajo demanda
    Y la expiración periódica se ejecuta una vez más
    Entonces la reserva queda en estado VENCIDA
    Y el cupo disponible de "Platea" es 100

  Esquema del escenario: CU-15-E07 - Expirar bajo demanda antes de consultar el cupo
    Dado que el comprador con documento 1053000001 reservó 2 boletas en "Platea" a las 10:00
    Y que el reloj controlable indica las 10:10
    Y que la expiración periódica no se ha ejecutado
    Cuando <consulta>
    Entonces se muestra que el cupo disponible de "Platea" es 100
    Y la reserva de 1053000001 queda en estado VENCIDA

    Ejemplos:
      | consulta                                               |
      | otro comprador consulta la disponibilidad del evento   |
      | el organizador consulta las ventas y cupos del evento  |

  Escenario: CU-15-E08 - Expirar bajo demanda antes de reservar el cupo liberado
    Dado que el evento tiene además la localidad "Palco" con aforo 2 y precio 80000 COP
    Y que el comprador con documento 1053000001 reservó 2 boletas en "Palco" a las 10:00
    Y que el reloj controlable indica las 10:10
    Y que la expiración periódica no se ha ejecutado
    Cuando el comprador con documento 1053000002 reserva 2 boletas en "Palco"
    Entonces la nueva reserva es aceptada en estado VIGENTE
    Y la reserva de 1053000001 queda en estado VENCIDA
    Y el cupo disponible de "Palco" es 0

  Escenario: CU-15-E09 - Expirar bajo demanda antes de pagar
    Dado que el comprador con documento 1053000001 reservó 2 boletas en "Platea" a las 10:00
    Y que el reloj controlable indica las 10:10
    Y que la expiración periódica no se ha ejecutado
    Cuando el comprador intenta pagar la reserva
    Entonces el pago es rechazado porque la reserva venció
    Y no se envía ningún cobro a la pasarela simulada
    Y la reserva queda en estado VENCIDA
    Y el cupo disponible de "Platea" es 100

  Escenario: CU-15-E10 - Expirar bajo demanda antes de resolver una confirmación tardía
    Dado que el evento tiene además la localidad "Palco" con aforo 2 y precio 80000 COP
    Y que el comprador con documento 1053000001 reservó 2 boletas en "Palco" a las 10:00
    Y que la pasarela simulada respondió pendiente a su pago a las 10:02
    Y que el comprador con documento 1053000002 reservó 2 boletas en "Palco" a las 10:11
    Y que el reloj controlable indica las 10:22
    Y que la expiración periódica no se ha ejecutado desde las 10:11
    Cuando la pasarela simulada confirma como aprobado el pago de 1053000001
    Entonces la reserva de 1053000002 queda en estado VENCIDA
    Y la reserva de 1053000001 pasa de VENCIDA a PAGADA
    Y no se solicita ningún reembolso a la pasarela simulada
    Y el cupo disponible de "Palco" es 0

  Escenario: CU-15-E11 - Dejar de contar la reserva vencida para el límite de 4 boletas
    Dado que el comprador con documento 1053000001 reservó 4 boletas en "Platea" a las 10:00
    Y que el reloj controlable indica las 10:10
    Cuando el mismo comprador reserva 4 boletas en "Platea"
    Entonces la nueva reserva es aceptada en estado VIGENTE
    Y la reserva anterior queda en estado VENCIDA
    Y el cupo disponible de "Platea" es 96

  Escenario: CU-15-E12 - Recuperar el descuento al vencer la reserva que lo tenía
    Dado que el SIA simulado responde que el documento 1053000002 es de un estudiante
    Y que ese comprador reservó 2 boletas en "Platea" a las 10:00 con un total de 75000 COP
    Cuando el reloj controlable se adelanta a las 10:10
    Y se ejecuta la expiración
    Y el mismo comprador reserva de nuevo 2 boletas en "Platea"
    Entonces la nueva reserva aplica el descuento a una sola boleta
    Y su total es 75000 COP

  Escenario: CU-15-E13 - QA-04 - Liberar el 100 % de las reservas vencidas sin esperas reales
    Dado que 10 compradores distintos reservaron 1 boleta cada uno en "Platea" a las 10:00
    Y que 5 de esas reservas tienen un pago PENDIENTE en la pasarela simulada
    Y que otros 3 compradores reservaron 1 boleta cada uno en "Platea" a las 10:05
    Y que el cupo disponible de "Platea" es 87
    Cuando el reloj controlable se adelanta a las 10:10, sin esperar 10 minutos reales
    Y se consulta la disponibilidad del evento
    Entonces las 10 reservas de las 10:00 están en estado VENCIDA
    Y las 3 reservas de las 10:05 permanecen en estado VIGENTE
    Y el cupo disponible de "Platea" es 97

  Escenario: CU-15-E14 - QA-11 - Vencer la reserva que quedó esperando al SIA
    Dado que el SIA simulado no responde para el documento 1053000002
    Y que ese comprador reservó 2 boletas en "Platea" a las 10:00 y decidió esperar la respuesta
    Cuando el reloj controlable se adelanta a las 10:10 sin que el comprador elija otra opción
    Y se ejecuta la expiración
    Entonces la reserva queda en estado VENCIDA
    Y el cupo disponible de "Platea" es 100
    Y no se realiza ningún cobro

  Esquema del escenario: CU-15-E15 - QA-05 - Cerrar la venta a la hora de inicio con reservas vigentes
    Dado que el comprador con documento 1053000001 reservó 2 boletas en "Platea" el 18/12/2026 a las 18:55
    Y que el reloj controlable indica el 18/12/2026 a las <hora>
    Cuando el comprador intenta pagar la reserva
    Entonces el intento de pago es <resultado>

    Ejemplos:
      | hora     | resultado |
      | 18:59:59 | aceptado  |
      | 19:00:00 | rechazado |
      | 19:00:01 | rechazado |

  # QA-13: restricción transversal verificable en la revisión del cambio.
  Escenario: CU-15-E16 - QA-13 - Preservar la independencia del núcleo
    Dado que se han realizado cambios para construir CU-15
    Cuando se revisan las dependencias del núcleo antes de integrar los cambios
    Entonces se comprueba que 0 archivos del núcleo importan adaptadores, frameworks, ORM o librerías externas
    Y que ningún caso de uso ni entidad lee la hora del sistema
    Y no se integra ningún cambio que incumpla la regla de dependencia

  Esquema del escenario: CU-15-E17 - Ejecutar la expiración periódica con el intervalo configurado
    Dado que la configuración <configuración>
    Y que el comprador con documento 1053000001 reservó 2 boletas en "Platea" a las 10:00
    Cuando el reloj controlable se adelanta a las 10:10
    Y nadie consulta, reserva ni paga
    Entonces en máximo <segundos> segundos reales, más lo que tarde la ejecución, la reserva queda en estado VENCIDA
    Y el cupo disponible de "Platea" es 100

    Ejemplos:
      | configuración                        | segundos |
      | no indica el intervalo               | 60       |
      | fija el intervalo en 10 segundos     | 10       |

  Esquema del escenario: CU-15-E18 - No arrancar con un intervalo de expiración inválido
    Dado que la configuración fija el intervalo de expiración en "<valor>"
    Cuando se inicia el sistema
    Entonces el sistema no arranca
    Y muestra un mensaje que indica que el intervalo no es válido

    Ejemplos:
      | valor |
      | 0     |
      | -5    |
      | 1.5   |
      | abc   |

  Escenario: CU-15-E19 - No adelantar el vencimiento al iniciar el evento
    Dado que el comprador con documento 1053000001 reservó 2 boletas en "Platea" el 18/12/2026 a las 18:55
    Cuando el reloj controlable indica el 18/12/2026 a las 19:00
    Y se ejecuta la expiración
    Entonces la reserva permanece en estado VIGENTE
    Cuando el reloj controlable se adelanta a las 19:05
    Y se ejecuta la expiración
    Entonces la reserva queda en estado VENCIDA
    Y el cupo disponible de "Platea" es 100

  # Límites de CU-15: la consulta de ventas se verifica en CU-06, la de disponibilidad
  # en CU-07, las reservas y el límite de 4 boletas en CU-08, el descuento en CU-09,
  # los pagos en CU-10 y la resolución de la confirmación tardía (confirmar o
  # reembolsar) en CU-11.
  # CU-15 se construye antes que esos casos: las partes de E07 a E15 que dependen de
  # ellos se comprueban al disponer de ellos.
  # La cancelación de reservas por el comprador (S-06) y la anulación por cancelación
  # del evento (CU-05) no son parte de CU-15.
