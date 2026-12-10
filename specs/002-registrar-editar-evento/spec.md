# language: es
# Traza: CU-02, RN-01, S-03, RT-01, RT-03, RT-04, RT-05, QA-13, ADR-001, ADR-002, ADR-003, ADR-004, ADR-008
Característica: Registrar y editar evento en borrador
  Como organizador de eventos culturales de la Universidad de Caldas
  quiero registrar un evento y modificar sus datos mientras esté en BORRADOR
  para preparar su oferta antes de publicarlo y habilitar la venta de boletas.

  # Reglas aclaradas y aprobadas por el equipo:
  # - Un evento en BORRADOR puede tener cero localidades; CU-03 las agrega.
  #   CU-04 exige al menos una localidad para publicar el evento.
  # - El tipo es obligatorio: concierto, obra de teatro o conferencia.
  #   Puede cambiarse mientras el evento esté en BORRADOR.
  # - La fecha y hora de inicio deben ser estrictamente posteriores a la
  #   hora actual, tanto al registrar como al guardar una edición.
  # - Nombre y lugar son obligatorios y no pueden estar vacíos ni contener
  #   únicamente espacios. No se establecen límites de longitud adicionales.
  #   La fecha y la hora son obligatorias y deben ser válidas.

  Esquema del escenario: CU-02-E01 - Registrar un evento en borrador sin localidades
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Cuando registra un evento con los siguientes datos:
      | tipo           | <tipo>                              |
      | nombre         | <nombre>                            |
      | fecha          | 18/12/2026                          |
      | hora de inicio | 19:00                               |
      | lugar          | Auditorio de la Universidad de Caldas |
    Entonces el evento queda registrado en estado BORRADOR
    Y al consultar sus datos se conservan los cinco datos registrados
    Y el evento tiene 0 localidades

    Ejemplos:
      | tipo          | nombre                      |
      | Concierto     | Concierto de fin de año      |
      | Obra de teatro | Obra de cierre cultural      |
      | Conferencia   | Conferencia de fin de año    |

  Escenario: CU-02-E02 - Editar los datos y el tipo de un evento en borrador
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe un evento en estado BORRADOR con los siguientes datos:
      | tipo           | Concierto                            |
      | nombre         | Concierto de fin de año               |
      | fecha          | 18/12/2026                           |
      | hora de inicio | 19:00                                |
      | lugar          | Auditorio de la Universidad de Caldas |
    Cuando modifica los datos del evento de la siguiente manera:
      | tipo           | Obra de teatro                       |
      | nombre         | Obra de cierre cultural              |
      | fecha          | 19/12/2026                           |
      | hora de inicio | 18:00                                |
      | lugar          | Teatro de la Universidad de Caldas    |
    Entonces al consultar el mismo evento se muestran los cinco datos actualizados
    Y el evento permanece en estado BORRADOR
    Y no se crea un segundo evento como resultado de la edición

  Escenario: CU-02-E03 - Mantener un evento en borrador fuera de la cartelera pública
    Dado que existe el evento "Concierto de fin de año" en estado BORRADOR
    Cuando un comprador consulta la cartelera pública
    Entonces el evento no aparece en la cartelera
    Y no se encuentra habilitado para reservar boletas

  Esquema del escenario: CU-02-E04 - Rechazar la edición de un evento que no está en borrador
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe el evento "Concierto de fin de año" de tipo Concierto en estado <estado>
    Cuando intenta cambiar su nombre a "Concierto modificado" y su tipo a Conferencia
    Entonces la modificación no se permite
    Y se conservan el nombre y el tipo originales del evento
    Y su estado permanece en <estado>

    Ejemplos:
      | estado     |
      | PUBLICADO  |
      | CANCELADO  |
      | FINALIZADO |
      | ELIMINADO  |

  Esquema del escenario: CU-02-E05 - Rechazar el registro con datos básicos ausentes o inválidos
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Cuando intenta registrar un evento con los siguientes datos:
      | tipo           | <tipo>   |
      | nombre         | <nombre> |
      | fecha          | <fecha>  |
      | hora de inicio | <hora>   |
      | lugar          | <lugar>  |
    Entonces el registro es rechazado
    Y no queda registrado un nuevo evento

    # Una celda vacía representa un dato ausente o vacío; ESPACIOS representa dos espacios.
    Ejemplos:
      | tipo      | nombre     | fecha      | hora  | lugar     |
      |           | Festival   | 18/12/2026 | 19:00 | Auditorio |
      | Exposición | Festival  | 18/12/2026 | 19:00 | Auditorio |
      | Concierto |            | 18/12/2026 | 19:00 | Auditorio |
      | Concierto | ESPACIOS       | 18/12/2026 | 19:00 | Auditorio |
      | Concierto | Festival   |            | 19:00 | Auditorio |
      | Concierto | Festival   | 31/02/2027 | 19:00 | Auditorio |
      | Concierto | Festival   | 18/12/2026 |       | Auditorio |
      | Concierto | Festival   | 18/12/2026 | 25:00 | Auditorio |
      | Concierto | Festival   | 18/12/2026 | 19:00 |           |
      | Concierto | Festival   | 18/12/2026 | 19:00 | ESPACIOS      |

  # QA-13: restricción transversal verificable en la revisión del cambio.
  Escenario: CU-02-E06 - QA-13 - Preservar la independencia del núcleo
    Dado que se han realizado cambios para construir CU-02
    Cuando se revisan las dependencias del núcleo antes de integrar los cambios
    Entonces se comprueba que 0 archivos del núcleo importan adaptadores, frameworks, ORM o librerías externas
    Y no se integra ningún cambio que incumpla la regla de dependencia

  Esquema del escenario: CU-02-E07 - Validar el límite temporal al registrar un evento
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Cuando intenta registrar un concierto llamado "Festival cultural" en el lugar "Auditorio"
    Y selecciona como inicio el <fecha> a las <hora>
    Entonces el resultado del registro es <resultado>

    Ejemplos:
      | fecha      | hora  | resultado                          |
      | 08/12/2026 | 19:00 | rechazado; no se crea el evento     |
      | 09/12/2026 | 09:59 | rechazado; no se crea el evento     |
      | 09/12/2026 | 10:00 | rechazado; no se crea el evento     |
      | 09/12/2026 | 10:01 | aceptado; se crea en BORRADOR       |

  Esquema del escenario: CU-02-E08 - Rechazar una edición con inicio no futuro
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe un concierto en estado BORRADOR con inicio el 18/12/2026 a las 19:00
    Cuando intenta modificar su inicio al <fecha> a las <hora>
    Entonces la edición es rechazada
    Y el inicio del evento se conserva en el 18/12/2026 a las 19:00
    Y el evento permanece en estado BORRADOR

    Ejemplos:
      | fecha      | hora  |
      | 08/12/2026 | 19:00 |
      | 09/12/2026 | 09:59 |
      | 09/12/2026 | 10:00 |

  Esquema del escenario: CU-02-E09 - Rechazar una edición con datos ausentes o inválidos
    Dado que un organizador tiene acceso al módulo de administración
    Y que el reloj controlable indica el 09/12/2026 a las 10:00
    Y que existe un evento en estado BORRADOR con los siguientes datos:
      | tipo           | Concierto  |
      | nombre         | Festival   |
      | fecha          | 18/12/2026 |
      | hora de inicio | 19:00      |
      | lugar          | Auditorio  |
    Cuando intenta guardar el evento cambiando el dato <dato> por <valor>
    Entonces la edición es rechazada
    Y se conservan los cinco datos originales del evento
    Y el evento permanece en estado BORRADOR

    # VACIO representa una cadena vacía o un dato ausente; ESPACIOS representa dos espacios.
    Ejemplos:
      | dato           | valor      |
      | tipo           | VACIO      |
      | tipo           | Exposición |
      | nombre         | VACIO      |
      | nombre         | ESPACIOS   |
      | fecha          | VACIO      |
      | fecha          | 31/02/2027 |
      | hora de inicio | VACIO      |
      | hora de inicio | 25:00      |
      | lugar          | VACIO      |
      | lugar          | ESPACIOS   |

  # Consulta de eventos desde la administración (aprobado con el rediseño de la interfaz):
  # - La lista muestra los eventos en cualquier estado, salvo los ELIMINADO (descartados),
  #   ordenados por fecha y hora de inicio.
  # - El filtro por estado solo cambia lo que se muestra; no modifica ningún evento.
  # - Solo los eventos en BORRADOR se abren para editar; los demás, solo para consulta.

  Escenario: CU-02-E10 - Consultar todos los eventos con su estado
    Dado que un organizador tiene acceso al módulo de administración
    Y que existen los siguientes eventos:
      | nombre                  | fecha      | estado    |
      | Obra de cierre cultural | 19/12/2026 | BORRADOR  |
      | Concierto de fin de año | 18/12/2026 | PUBLICADO |
      | Evento descartado       | 20/12/2026 | ELIMINADO |
    Cuando consulta la lista de eventos
    Entonces ve "Concierto de fin de año" y "Obra de cierre cultural", en ese orden
    Y de cada uno ve el tipo, el nombre, la fecha, la hora de inicio, el lugar y el estado
    Y "Evento descartado" no aparece

  Esquema del escenario: CU-02-E11 - Filtrar los eventos por estado
    Dado que un organizador tiene acceso al módulo de administración
    Y que existen el evento "Obra de cierre cultural" en BORRADOR y "Concierto de fin de año" en PUBLICADO
    Cuando filtra la lista por <filtro>
    Entonces la lista muestra <eventos>

    Ejemplos:
      | filtro     | eventos                      |
      | Todos      | los dos eventos              |
      | Borrador   | solo "Obra de cierre cultural" |
      | Publicado  | solo "Concierto de fin de año" |
      | Cancelado  | ningún evento y lo informa   |
      | Finalizado | ningún evento y lo informa   |

  Esquema del escenario: CU-02-E12 - Abrir un evento desde la lista
    Dado que un organizador tiene acceso al módulo de administración
    Y que la lista muestra un evento en estado <estado>
    Cuando lo abre desde la lista
    Entonces ve los datos y las localidades del evento
    Y el evento se abre <modo>

    Ejemplos:
      | estado    | modo                                        |
      | BORRADOR  | para editar sus datos                       |
      | PUBLICADO | solo para consulta, sin acciones de cambio  |

  # Límites de CU-02: las localidades se gestionan en CU-03 y la publicación en CU-04.
  # E03 comprueba el efecto observable de BORRADOR; la integración con cartelera y reservas se verifica al disponer de CU-07 y CU-08.
  # QA-05 (cierre de ventas al inicio) se verifica en CU-08, CU-10 y CU-11, según drivers.md §2; no es una operación de CU-02.
