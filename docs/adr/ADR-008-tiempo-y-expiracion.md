# ADR-008: Tiempo y expiración — Puerto de reloj, expiración al consultar/periódica y cierre al inicio del evento

## Estado
Aceptado

## Contexto
El sistema de boletería para eventos culturales de la Universidad de Caldas debe tratar el tiempo como un puerto con un adaptador de reloj del sistema y un adaptador de reloj controlable (**RT-04**), asegurando que las reservas duren 10 minutos y liberen cupo al expirar (**RN-01**, **RN-03**, **QA-04**, **QA-05**), que los pagos no se acepten sobre reservas vencidas o canceladas y que las ventas cierren al alcanzarse la hora de inicio del evento (**CU-15**). Además, todo esto debe mantenerse desacoplado del núcleo mediante puertos y adaptadores (**RT-01**, **RT-02**).

Esta decisión atiende la preocupación arquitectónica **AC-07** y apoya **CU-15** (junto con el control temporal de reservas y pagos en **CU-08**, **CU-10** y **CU-11**), facilitando pruebas deterministas y el trabajo con SDD en un equipo de dos integrantes (**RT-08**).

## Alternativas consideradas

### 1. Puerto de reloj (reloj del sistema + reloj controlable) + expiración al consultar y de forma periódica
- **Descripción:** Definir un puerto de reloj en el núcleo que exponga la hora/instante actual (`ahora`), implementado por un adaptador de reloj del sistema para ejecución normal y un adaptador de reloj controlable (en memoria/pruebas) para avanzar o fijar el tiempo de forma determinista. La expiración de reservas vencidas se ejecuta **tanto bajo demanda al consultar/reservar/confirmar pago** como **mediante un proceso periódico** que revisa reservas vencidas y el cierre de venta al inicio del evento (**CU-15**).
- **Ventajas:** Permite probar de forma reproducible el vencimiento de 10 minutos, el cierre al inicio del evento y las confirmaciones tardías sin esperas reales (**RT-04**, **QA-04**, **QA-05**), y garantiza que el cupo se libere oportunamente incluso si nadie consulta en ese instante o si llega una operación justo al límite del tiempo.
- **Desventajas:** Requiere coordinar el proceso periódico con las validaciones síncronas al consultar o confirmar para evitar condiciones de carrera sobre el estado de una reserva o evento.

### 2. Uso directo de la hora del sistema (`datetime.now()` / `time`) dentro del dominio y casos de uso
- **Descripción:** Invocar directamente las funciones de hora del lenguaje o del sistema operativo dentro de las entidades o casos de uso.
- **Ventajas:** Evita crear un puerto y adaptadores de reloj, reduciendo código inicial.
- **Desventajas:** Viola la regla de aislamiento del núcleo (**RT-01**, **RT-04**), dificulta o vuelve frágiles las pruebas automáticas de expiración a los 10 minutos y cierre al inicio del evento (**QA-04**, **QA-05**), y acopla la lógica de negocio al reloj del entorno.

### 3. Expiración únicamente por tarea periódica (sin validar al consultar/reservar/pagar)
- **Descripción:** Depender exclusivamente de un job o tarea periódica en segundo plano para marcar reservas como vencidas y liberar cupo.
- **Ventajas:** Concentra la lógica de expiración en un único lugar de ejecución periódica.
- **Desventajas:** Si la tarea periódica aún no ha corrido en el intervalo de tiempo configurado, una consulta de disponibilidad, una nueva reserva o una confirmación de pago podrían leer una reserva ya vencida como si siguiera activa (**QA-04**, **QA-05**).

## Decisión
Se adopta un **puerto de reloj** en el núcleo con dos adaptadores —**reloj del sistema** y **reloj controlable**— y se combina la **expiración bajo demanda (al consultar, reservar o confirmar)** con un **proceso periódico** para vencer reservas de 10 minutos y aplicar el cierre de venta al inicio del evento (**AC-07**, **RN-01**, **RN-03**, **RT-01**, **RT-04**, **QA-04**, **QA-05**, **CU-15**).

## Consecuencias

### Consecuencias positivas
- **Pruebas deterministas y rápidas (**RT-04**, **QA-04**, **QA-05**):** Con el reloj controlable se puede simular el paso de 10 minutos o la llegada de la hora de inicio del evento sin depender de esperas reales ni alterar el reloj del sistema operativo.
- **Consistencia temporal en consultas y cierres (**CU-15**):** Combinar el chequeo periódico con la evaluación al consultar/operar reduce la ventana de inconsistencia sobre cupos y vencimientos.
- **Núcleo limpio (**RT-01**):** Ninguna entidad o caso de uso consulta directamente el reloj del sistema ni el temporizador en segundo plano.

### Consecuencias negativas (costos aceptados)
- **Gestión de dos adaptadores de reloj y de la tarea periódica:** Hay que mantener el adaptador real, el controlable y la ejecución periódica configurada en el punto de composición.
- **Sincronización cuidadosa de estados:** El paso de una reserva a vencida o el cierre de venta al inicio del evento debe ser idempotente frente a ejecuciones periódicas y consultas concurrentes.

## Riesgos
- **Desfase de zona horaria entre fecha, hora de inicio del evento y marcas de tiempo:** Comparar fechas/horas sin un criterio uniforme podría adelantar o retrasar la expiración o el cierre del evento. *Mitigación:* Estandarizar el manejo de instantes/zonas horarias en el puerto de reloj y cubrir el caso límite de inicio del evento con pruebas (**QA-05**, **CU-15**).
- **Fallo silencioso o detención del proceso periódico:** Si el ciclo periódico se detiene, las reservas podrían tardar en marcarse hasta la siguiente consulta. *Mitigación:* Mantener siempre la validación de vigencia al consultar, reservar o confirmar pago como red de seguridad (**QA-04**).