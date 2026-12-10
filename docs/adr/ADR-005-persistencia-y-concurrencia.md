# ADR-005: Persistencia y concurrencia — Transacciones relacionales, bloqueo de cupos y comprador por documento

## Estado
Aceptado. Complementado por [ADR-011](ADR-011-limite-boletas-y-descuento-por-comprador.md): además de la localidad se bloquea al comprador para garantizar el límite de boletas y el descuento único.

## Contexto
El sistema de boletería para eventos culturales de la Universidad de Caldas debe evitar la sobreventa de boletas cuando múltiples compradores reservan o pagan al mismo tiempo, garantizando que el cupo disponible por localidad respete el aforo congelado al publicar, las boletas pagadas, las reservas vigentes (de 10 minutos) y el límite máximo de 4 boletas por evento y documento de identidad, sin exigir contraseña al comprador y conservando sus datos de contacto y el historial de reservas/pagos/boletas (**OB-01**, **RN-01**, **RN-02**, **RN-03**, **R-01**, **RT-03**, **QA-01**, **CU-08**).

Esta decisión aborda las preocupaciones arquitectónicas **AC-06** y **AC-11** sobre el esquema/transacciones y la identificación del comprador, apoyando el caso de uso primario **CU-08** y manteniendo la regla de dependencia de Clean Architecture (**RT-01**, **QA-13**).

## Alternativas consideradas

### 1. Transacciones ACID con bloqueo pesimista a nivel de fila/localidad en PostgreSQL (Supabase)
- **Descripción:** Ejecutar las operaciones críticas de reserva, expiración previa a consulta/reserva/confirmación y confirmación de pago dentro de transacciones relacionales explícitas, bloqueando de forma exclusiva la fila de la localidad (o registros asociados) antes de verificar cupos, validar el tope de 4 boletas por documento y evento y registrar la reserva o emisión. El comprador se identifica mediante su documento (sin contraseña) y conserva su correo y celular registrados.
- **Ventajas:** Serializa el acceso concurrente sobre el mismo cupo en la base de datos relacional (**RT-03**, **QA-01**), previene condiciones de carrera y sobreventa bajo picos de demanda (**OB-01**, **R-01**), hace cumplir con exactitud el límite de 4 boletas por documento y evento (**RN-02**) y mantiene una traza consistente del comprador (**AC-11**).
- **Desventajas:** Contender sobre la misma fila de localidad bajo alta concurrencia puede serializar peticiones y aumentar tiempos de espera si las transacciones se mantienen abiertas durante llamadas externas lentas (como pasarelas o SIA).

### 2. Control optimista por versión (optimistic locking) sin bloqueo explícito de fila
- **Descripción:** Leer el cupo y las reservas actuales, validar en memoria/aplicación y guardar condicionando por un número de versión o estado previo, reintentando la operación completa si otra transacción modificó primero los datos.
- **Ventajas:** Evita bloqueos explícitos prolongados en lecturas y puede funcionar bien cuando hay baja colisión sobre el mismo recurso.
- **Desventajas:** En un evento cultural con alta demanda concentrada sobre las mismas localidades y el límite de 4 boletas por documento, los reintentos masivos ante colisiones frecuentes aumentan la probabilidad de fallos o esperas repetidas en el flujo de compra (**QA-01**, **QA-09**), exigiendo manejar múltiples reintentos en la capa de aplicación.

### 3. Cálculo de disponibilidad sin bloqueo o solo a nivel de aplicación
- **Descripción:** Consultar cupos disponibles y validar el tope de boletas en la aplicación sin bloquear la localidad en la transacción de reserva/confirmación.
- **Ventajas:** Menor complejidad inicial de consultas SQL y manejo transaccional.
- **Desventajas:** Permite condiciones de carrera entre dos compradores que leen el mismo cupo simultáneamente y reservan o confirman por encima del aforo o del límite de 4 boletas, incumpliendo **OB-01**, **R-01**, **RT-03** y **QA-01**.

## Decisión
Se adopta el uso de **transacciones ACID con bloqueo pesimista sobre la localidad** en la base de datos relacional (Supabase / PostgreSQL) a través de los adaptadores de repositorio, junto con la identificación del comprador por **documento de identidad (sin contraseña)** y la conservación de sus datos de contacto (**AC-06**, **AC-11**, **OB-01**, **RN-02**, **RN-03**, **R-01**, **RT-03**, **QA-01**, **CU-08**). Las llamadas a servicios externos (pasarela de pago, SIA o mensajería) se realizan fuera de bloqueos prolongados de fila para no retener recursos de base de datos durante esperas de red.

## Consecuencias

### Consecuencias positivas
- **Prevención de sobreventa y consistencia de cupos (**OB-01**, **R-01**, **QA-01**):** Garantiza que no se superen el aforo ni el límite de 4 boletas por evento y documento (**RN-02**) incluso ante solicitudes simultáneas.
- **Identidad y trazabilidad del comprador (**AC-11**):** Permite vincular reservas, pagos y boletas al documento del comprador sin requerir contraseña y conservar correo y celular para notificaciones y reenvíos.
- **Aislamiento de la persistencia (**RT-01**, **QA-13**):** Las transacciones y bloqueos viven en el adaptador de repositorio, sin exponer SQL, cursores ni detalles de Supabase al dominio ni a los casos de uso.

### Consecuencias negativas (costos aceptados)
- **Posible espera ante alta concurrencia en una misma localidad:** Dos o más compradores apuntando a la misma localidad esperarán el turno de bloqueo transaccional, lo que exige mantener las transacciones cortas y enfocadas en lectura/validación/escritura local.
- **Mayor cuidado al separar transacciones de llamadas externas:** Si se invoca una pasarela o servicio externo dentro de una transacción con bloqueo, se pueden generar bloqueos lentos o inconsistencias ante timeouts.

## Riesgos
- **Bloqueos prolongados o deadlocks por transacciones mal acotadas:** Abrir transacciones extensas o tocar tablas en órdenes inconsistentes podría degradar tiempos de respuesta o provocar interbloqueos. *Mitigación:* Mantener las transacciones de reserva y confirmación acotadas a los datos locales, ordenar los accesos de forma consistente y probar escenarios concurrentes en **CU-08** (**QA-01**, **RT-08**).
- **Inconsistencia entre datos de contacto o documento del comprador:** Registrar formatos ambiguos de documento o perder la relación con el comprador al reservar/pagar. *Mitigación:* Normalizar la clave de identificación del comprador y validar la integridad referencial en el modelo relacional (**AC-11**, **RT-03**).