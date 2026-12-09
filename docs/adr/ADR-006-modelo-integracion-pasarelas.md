# ADR-006: Modelo de integración con pasarelas de pago — Puerto único, estados y concurrencia/idempotencia

## Estado
Aceptado. Complementado por [ADR-011](ADR-011-limite-boletas-y-descuento-por-comprador.md): una confirmación tardía también se reembolsa si confirmarla superaría el límite de 4 boletas o repetiría el descuento.

## Contexto
El sistema de boletería para eventos culturales de la Universidad de Caldas debe integrar pasarelas de pago de forma desacoplada del núcleo mediante un puerto y adaptadores intercambiables por configuración (**OB-04**, **RT-01**, **RT-02**, **AC-05**, **QA-02**). Durante el pago de una reserva (**CU-10**) y la llegada de confirmaciones tardías (**CU-11**), el sistema debe manejar los estados **APROBADO**, **RECHAZADO** y **PENDIENTE**, impedir que un pago pendiente o aprobado genere duplicados o reintentos conflictivos, rechazar pagos de reservas vencidas o canceladas y, cuando una confirmación aprobada llegue después del vencimiento de la reserva, confirmar la compra si todavía hay cupo o ejecutar el reembolso automático si no lo hay, si el evento ya inició o si fue cancelado (**RN-01**, **RN-03**, **R-02**, **QA-06**, **QA-07**).

Esta decisión aborda la preocupación arquitectónica **AC-05** y los casos de uso primarios **CU-10** y **CU-11**, apoyando también la agilidad del flujo de compra (**QA-09**) y el trabajo bajo SDD con revisión de pull requests (**RT-08**, **QA-13**).

## Alternativas consideradas

### 1. Puerto de pasarela de pago en el núcleo + máquina de estados con idempotencia y reembolso automático
- **Descripción:** Definir una interfaz/puerto de pasarela en la capa de aplicación/dominio con operaciones normalizadas de inicio, consulta y confirmación de pago que devuelvan un resultado canónico mapeado a **APROBADO**, **RECHAZADO** o **PENDIENTE**. Cada intento de pago exige una clave/referencia idempotente; mientras exista un pago **PENDIENTE** o **APROBADO** sobre una reserva vigente, se bloquean nuevos intentos duplicados. Si una notificación/confirmación **APROBADA** llega cuando la reserva ya venció (**CU-11**), la compra se confirma si todavía hay cupo; si no lo hay, si el evento ya inició o si fue cancelado, no se emite boleta y se dispara el reembolso automático a través del adaptador correspondiente (**QA-07**).
- **Ventajas:** Aísla por completo el núcleo de los SDKs, payloads y webhooks específicos de las pasarelas (**RT-01**, **QA-02**), evita cobros o emisiones duplicadas ante reintentos o notificaciones repetidas (**QA-06**) y protege al comprador frente a confirmaciones tardías (**QA-07**, **RN-03**).
- **Desventajas:** Exige un mapeo explícito de estados y errores desde cada pasarela hacia el modelo del dominio, además de manejar con cuidado los casos borde de concurrencia entre expiración de reserva y confirmación tardía.

### 2. Invocación directa a la pasarela desde los endpoints o casos de uso sin puerto ni normalización de estados
- **Descripción:** Llamar directamente a las APIs o clientes de cada pasarela desde rutas web o casos de uso y reaccionar a los estados nativos de cada proveedor sin una abstracción común ni control de idempotencia/reembolso centralizado.
- **Ventajas:** Menor cantidad de clases e interfaces iniciales para arrancar rápido un flujo básico de pago.
- **Desventajas:** Acopla la aplicación a proveedores externos (**RT-01**, **QA-02**), dificulta cambiar o añadir pasarelas sin tocar el núcleo y expone el sistema a dobles cobros, emisión de boletas sobre reservas vencidas o falta de reembolso ante confirmaciones tardías (**QA-06**, **QA-07**).

### 3. Permitir reintentos libres mientras un pago está PENDIENTE y emitir boletas en confirmaciones tardías sin validar cupo
- **Descripción:** Habilitar nuevos intentos de pago aunque exista un pago en estado **PENDIENTE** y aceptar confirmaciones tardías **APROBADAS** emitiendo boletas aunque la reserva haya expirado, sin validar el cupo, el inicio del evento ni su cancelación.
- **Ventajas:** Simplifica la lógica de validación previa al intento de pago y evita implementar flujo de reembolso.
- **Desventajas:** Puede generar múltiples cobros activos sobre la misma reserva, sobreventa o inconsistencia de cupos al expirar los 10 minutos, incumpliendo **RN-01**, **RN-03**, **R-02**, **QA-06** y **QA-07**.

## Decisión
Se adopta un **puerto único de pasarela de pago** en el núcleo del sistema con normalización a los estados **APROBADO**, **RECHAZADO** y **PENDIENTE**, **idempotencia por intento/referencia**, **bloqueo de reintentos mientras haya un pago PENDIENTE o APROBADO** sobre la reserva, y, ante una confirmación **APROBADA** sobre una reserva vencida, **confirmación de la compra si todavía hay cupo** o **reembolso automático** si no lo hay, si el evento ya inició o si fue cancelado (**AC-05**, **OB-04**, **RN-01**, **RN-03**, **R-02**, **RT-01**, **RT-02**, **QA-02**, **QA-06**, **QA-07**, **CU-10**, **CU-11**).

## Consecuencias

### Consecuencias positivas
- **Intercambiabilidad y aislamiento (**RT-01**, **RT-02**, **QA-02**):** El núcleo trabaja siempre con el puerto y los estados canónicos; los adaptadores concretos de pasarela viven fuera del núcleo.
- **Integridad financiera y de cupos (**QA-06**, **QA-07**):** Se evitan pagos duplicados o reintentos conflictivos en estado **PENDIENTE** y toda confirmación tardía termina en compra confirmada (si hay cupo y el evento sigue vigente) o en reembolso automático.
- **Claridad para pruebas y SDD (**RT-08**):** Cada transición de estado (**CU-10**, **CU-11**) y caso borde puede especificarse y probarse de forma determinista contra el puerto.

### Consecuencias negativas (costos aceptados)
- **Mayor lógica de coordinación de estados:** Debe validarse en cada transición el estado actual de la reserva (vigente, vencida, anulada, pagada) y del pago (**PENDIENTE**, **APROBADO**, **RECHAZADO**).
- **Dependencia de la capacidad de reembolso del adaptador:** El reembolso automático requiere que el adaptador de la pasarela soporte la operación de reverso/reembolso y registre su resultado.

## Riesgos
- **Condición de carrera entre expiración de reserva (10 min) y llegada de confirmación tardía:** Una confirmación **APROBADA** puede arribar justo cuando la reserva está venciendo. *Mitigación:* Evaluar el estado de la reserva contra el reloj del sistema/puerto de reloj dentro de una operación transaccional consistente y validar cupo, hora de inicio y estado del evento antes de emitir boleta o disparar el reembolso automático (**QA-04**, **QA-05**, **QA-07**).
- **Notificaciones duplicadas de la pasarela:** Un proveedor puede reenviar el mismo evento de confirmación. *Mitigación:* Aplicar clave de idempotencia por referencia/evento de pago para que el procesamiento repetido no duplique boletas ni reembolsos (**QA-06**).