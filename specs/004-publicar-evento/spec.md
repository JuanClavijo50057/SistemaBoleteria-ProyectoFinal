# language: es
# Traza: CU-04, RN-01, S-03, RT-01, RT-03, RT-04, RT-05, QA-13, ADR-001, ADR-002, ADR-003, ADR-004, ADR-008
Característica: Publicar evento
  Como organizador de eventos culturales de la Universidad de Caldas
  quiero publicar un evento que está en BORRADOR
  para que aparezca en la cartelera y los compradores puedan reservar boletas.

  # Reglas tomadas de las fuentes:
  # - Solo un evento en BORRADOR pasa a PUBLICADO (vista lógica, ciclo de vida del Evento).
  # - Para publicar, el evento debe tener al menos una localidad (spec de CU-02).
  # - Al publicarse, el evento aparece en la cartelera, se habilitan las reservas
  #   y sus localidades quedan congeladas (RN-01, drivers.md §2).
  # - Un evento publicado no vuelve a BORRADOR: solo pasa a CANCELADO o FINALIZADO.
  #
  # Reglas aclaradas y aprobadas por el equipo:
  # - Desde la hora de inicio del evento no se puede publicar; el evento sigue
  #   en BORRADOR.

  Escenario: CU-04-E01 - Publicar un evento en borrador con una localidad
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, de tipo Concierto, con inicio el 18/12/2026 a las 19:00 en "Auditorio de la Universidad de Caldas"
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Cuando publica el evento
    Entonces el evento queda en estado PUBLICADO
    Y conserva su tipo, nombre, fecha, hora de inicio y lugar
    Y conserva la localidad "Platea" con aforo 100 y precio 50000 COP

  Escenario: CU-04-E02 - Publicar un evento con varias localidades, incluida una gratuita
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene las siguientes localidades:
      | nombre  | aforo | precio |
      | Platea  | 100   | 50000  |
      | Balcón  | 40    | 30000  |
      | General | 200   | 0      |
    Cuando publica el evento
    Entonces el evento queda en estado PUBLICADO
    Y conserva las 3 localidades con sus nombres, aforos y precios

  Escenario: CU-04-E03 - Rechazar la publicación de un evento sin localidades
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00 y 0 localidades
    Cuando intenta publicar el evento
    Entonces la publicación es rechazada
    Y el evento permanece en estado BORRADOR
    Y no aparece en la cartelera pública

  Esquema del escenario: CU-04-E04 - Rechazar la publicación de un evento que no está en borrador
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado <estado>, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Cuando intenta publicar el evento
    Entonces la publicación es rechazada
    Y el evento permanece en estado <estado>

    Ejemplos:
      | estado     |
      | PUBLICADO  |
      | CANCELADO  |
      | FINALIZADO |
      | ELIMINADO  |

  Escenario: CU-04-E05 - Habilitar la cartelera y las reservas al publicar
    Dado que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Y que el evento no aparece en la cartelera pública
    Cuando el organizador publica el evento
    Y un comprador consulta la cartelera pública
    Entonces el evento aparece en la cartelera
    Y se encuentra habilitado para reservar boletas en "Platea"

  Escenario: CU-04-E06 - Congelar las localidades y los datos del evento publicado
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Y que el organizador publica el evento
    Cuando intenta agregar la localidad "Balcón" con aforo 40 y precio 30000 COP
    Y intenta cambiar el aforo de "Platea" a 80 y su precio a 65000 COP
    Y intenta eliminar la localidad "Platea"
    Y intenta cambiar el nombre del evento a "Concierto modificado"
    Entonces las cuatro operaciones son rechazadas
    Y el evento sigue llamándose "Concierto de fin de año" y en estado PUBLICADO
    Y tiene únicamente la localidad "Platea" con aforo 100 y precio 50000 COP

  # QA-13: restricción transversal verificable en la revisión del cambio.
  Escenario: CU-04-E07 - QA-13 - Preservar la independencia del núcleo
    Dado que se han realizado cambios para construir CU-04
    Cuando se revisan las dependencias del núcleo antes de integrar los cambios
    Entonces se comprueba que 0 archivos del núcleo importan adaptadores, frameworks, ORM o librerías externas
    Y no se integra ningún cambio que incumpla la regla de dependencia

  Esquema del escenario: CU-04-E08 - No publicar un evento desde su hora de inicio
    Dado que un organizador tiene acceso al módulo de administración
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Y que el reloj controlable indica el <fecha> a las <hora>
    Cuando intenta publicar el evento
    Entonces la publicación es <resultado>
    Y el evento queda en estado <estado>

    Ejemplos:
      | fecha      | hora  | resultado | estado    |
      | 18/12/2026 | 18:59 | aceptada  | PUBLICADO |
      | 18/12/2026 | 19:00 | rechazada | BORRADOR  |
      | 18/12/2026 | 19:01 | rechazada | BORRADOR  |
      | 19/12/2026 | 10:00 | rechazada | BORRADOR  |

  # Límites de CU-04: los datos del evento se gestionan en CU-02 y las localidades en CU-03.
  # La cartelera y el cupo disponible se verifican en CU-07, y las reservas en CU-08;
  # la parte de E05 sobre cartelera y reservas se comprueba al disponer de ellos.
  # La cancelación de un evento publicado corresponde a CU-05.
  # QA-05 (rechazo desde la hora de inicio) trata de reservas y pagos; se verifica en CU-08, CU-10 y CU-11.
