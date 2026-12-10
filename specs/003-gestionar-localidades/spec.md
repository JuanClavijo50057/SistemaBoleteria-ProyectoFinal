# language: es
# Traza: CU-03, RN-01, S-03, S-08, RT-01, RT-03, RT-04, RT-05, QA-13, ADR-001, ADR-002, ADR-003, ADR-004, ADR-008
Característica: Gestionar localidades del evento en borrador
  Como organizador de eventos culturales de la Universidad de Caldas
  quiero agregar, modificar y eliminar las localidades de un evento mientras esté en BORRADOR
  para definir el aforo y el precio de cada una antes de publicarlo.

  # Reglas tomadas de las fuentes:
  # - Cada localidad tiene nombre, aforo y precio en pesos colombianos (COP).
  #   El control es por aforo general, sin sillas numeradas.
  # - Los precios son montos enteros en pesos (S-08).
  # - Un evento en BORRADOR puede tener cero localidades (spec de CU-02).
  # - Solo se gestionan localidades de eventos en BORRADOR (RN-01).
  #
  # Reglas aclaradas y aprobadas por el equipo:
  # - El nombre es obligatorio y no se repite dentro de un mismo evento. Al
  #   compararlo se ignoran las mayúsculas y los espacios al inicio y al final.
  # - El aforo es un número entero, con mínimo 1 y sin máximo.
  # - El precio es un número entero de pesos, con mínimo 0 (entrada gratuita)
  #   y sin máximo.
  # - Desde la hora de inicio del evento no se agregan, modifican ni eliminan
  #   localidades, aunque el evento siga en BORRADOR.

  Escenario: CU-03-E01 - Agregar una localidad a un evento en borrador
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00 y 0 localidades
    Cuando agrega una localidad con los siguientes datos:
      | nombre | Platea |
      | aforo  | 100    |
      | precio | 50000  |
    Entonces el evento tiene 1 localidad
    Y al consultarla se muestran el nombre "Platea", aforo 100 y precio 50000 COP
    Y el evento permanece en estado BORRADOR

  Escenario: CU-03-E02 - Agregar varias localidades con aforo y precio propios
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Cuando agrega la localidad "Balcón" con aforo 40 y precio 30000 COP
    Entonces el evento tiene 2 localidades
    Y "Platea" conserva aforo 100 y precio 50000 COP
    Y "Balcón" queda con aforo 40 y precio 30000 COP

  Escenario: CU-03-E03 - Modificar una localidad de un evento en borrador
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Cuando modifica la localidad de la siguiente manera:
      | nombre | Platea preferencial |
      | aforo  | 80                  |
      | precio | 65000               |
    Entonces al consultar la misma localidad se muestran los tres datos actualizados
    Y el evento sigue teniendo 1 localidad
    Y el evento permanece en estado BORRADOR

  Esquema del escenario: CU-03-E04 - Eliminar una localidad de un evento en borrador
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene las localidades <iniciales>
    Cuando elimina la localidad "Platea"
    Entonces "Platea" ya no aparece entre las localidades del evento
    Y el evento queda con <cantidad> localidades
    Y las demás localidades conservan sus datos
    Y el evento permanece en estado BORRADOR

    Ejemplos:
      | iniciales          | cantidad |
      | "Platea" y "Balcón" | 1       |
      | solo "Platea"      | 0        |

  Esquema del escenario: CU-03-E05 - Rechazar cambios de localidades en un evento que no está en borrador
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado <estado>
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Cuando intenta agregar la localidad "Balcón" con aforo 40 y precio 30000 COP
    Y intenta cambiar el aforo de "Platea" a 80 y su precio a 65000 COP
    Y intenta eliminar la localidad "Platea"
    Entonces ninguna de las tres operaciones se permite
    Y el evento sigue teniendo únicamente la localidad "Platea" con aforo 100 y precio 50000 COP
    Y el evento permanece en estado <estado>

    Ejemplos:
      | estado     |
      | PUBLICADO  |
      | CANCELADO  |
      | FINALIZADO |
      | ELIMINADO  |

  Esquema del escenario: CU-03-E06 - Rechazar el alta de una localidad con datos ausentes o inválidos
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00 y 0 localidades
    Cuando intenta agregar una localidad con los siguientes datos:
      | nombre | <nombre> |
      | aforo  | <aforo>  |
      | precio | <precio> |
    Entonces el alta es rechazada
    Y el evento sigue con 0 localidades

    # VACIO representa una cadena vacía o un dato ausente; ESPACIOS representa dos espacios.
    Ejemplos:
      | nombre   | aforo | precio  |
      | VACIO    | 100   | 50000   |
      | ESPACIOS | 100   | 50000   |
      | Platea   | VACIO | 50000   |
      | Platea   | 0     | 50000   |
      | Platea   | -1    | 50000   |
      | Platea   | 10.5  | 50000   |
      | Platea   | cien  | 50000   |
      | Platea   | 100   | VACIO   |
      | Platea   | 100   | -1      |
      | Platea   | 100   | 50000.5 |
      | Platea   | 100   | gratis  |

  Esquema del escenario: CU-03-E07 - Rechazar una modificación con datos ausentes o inválidos
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Cuando intenta guardar la localidad cambiando el dato <dato> por <valor>
    Entonces la modificación es rechazada
    Y "Platea" conserva aforo 100 y precio 50000 COP
    Y el evento permanece en estado BORRADOR

    # VACIO representa una cadena vacía o un dato ausente; ESPACIOS representa dos espacios.
    Ejemplos:
      | dato   | valor    |
      | nombre | VACIO    |
      | nombre | ESPACIOS |
      | aforo  | VACIO    |
      | aforo  | 0        |
      | aforo  | -1       |
      | aforo  | 10.5     |
      | precio | VACIO    |
      | precio | -1       |
      | precio | 50000.5  |

  # QA-13: restricción transversal verificable en la revisión del cambio.
  Escenario: CU-03-E08 - QA-13 - Preservar la independencia del núcleo
    Dado que se han realizado cambios para construir CU-03
    Cuando se revisan las dependencias del núcleo antes de integrar los cambios
    Entonces se comprueba que 0 archivos del núcleo importan adaptadores, frameworks, ORM o librerías externas
    Y no se integra ningún cambio que incumpla la regla de dependencia

  Escenario: CU-03-E09 - Rechazar nombres de localidad repetidos en un mismo evento
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Y que el evento tiene la localidad "Balcón" con aforo 40 y precio 30000 COP
    Cuando intenta agregar una localidad llamada "Platea" con aforo 20 y precio 10000 COP
    Y intenta agregar una localidad llamada "platea" con aforo 20 y precio 10000 COP
    Y intenta agregar una localidad llamada "  Platea  " con aforo 20 y precio 10000 COP
    Y intenta cambiar el nombre de "Balcón" a "PLATEA"
    Entonces las cuatro operaciones son rechazadas
    Y el evento sigue teniendo 2 localidades con sus nombres, aforos y precios originales
    # Una localidad puede guardarse conservando su propio nombre.
    Cuando cambia el aforo de "Platea" a 80 sin cambiar su nombre
    Entonces la modificación se acepta
    Y "Platea" queda con aforo 80 y precio 50000 COP

  Esquema del escenario: CU-03-E10 - Aceptar los valores límite de aforo y precio
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00 y 0 localidades
    Cuando agrega la localidad "Platea" con aforo <aforo> y precio <precio> COP
    Entonces el alta se acepta
    Y al consultarla se muestran aforo <aforo> y precio <precio> COP

    Ejemplos:
      | aforo  | precio  |
      | 1      | 50000   |
      | 100    | 0       |
      | 100000 | 50000   |
      | 100    | 5000000 |

  Esquema del escenario: CU-03-E11 - No gestionar localidades desde la hora de inicio del evento
    Dado que un organizador tiene acceso al módulo de administración
    Y que existe el evento "Concierto de fin de año" en estado BORRADOR, con inicio el 18/12/2026 a las 19:00
    Y que el evento tiene la localidad "Platea" con aforo 100 y precio 50000 COP
    Y que el reloj controlable indica el <fecha> a las <hora>
    Cuando intenta agregar la localidad "Balcón" con aforo 40 y precio 30000 COP
    Y intenta cambiar el aforo de "Platea" a 80
    Y intenta eliminar la localidad "Platea"
    Entonces las tres operaciones son <resultado>
    Y el evento queda <localidades>
    Y el evento permanece en estado BORRADOR

    Ejemplos:
      | fecha      | hora  | resultado  | localidades                                                |
      | 18/12/2026 | 18:59 | aceptadas  | solo con "Balcón", aforo 40 y precio 30000 COP             |
      | 18/12/2026 | 19:00 | rechazadas | solo con "Platea", aforo 100 y precio 50000 COP            |
      | 18/12/2026 | 19:01 | rechazadas | solo con "Platea", aforo 100 y precio 50000 COP            |
      | 19/12/2026 | 10:00 | rechazadas | solo con "Platea", aforo 100 y precio 50000 COP            |

  # Límites de CU-03: los datos del evento se gestionan en CU-02 y la publicación en CU-04,
  # que exige al menos una localidad (spec de CU-02).
  # El cupo disponible, las reservas y las ventas se verifican en CU-06, CU-07 y CU-08.
