# ADR-011: Límite de boletas y descuento por comprador — Bloqueo del comprador además de la localidad

## Estado
Aceptado. Complementa a ADR-005 (persistencia y concurrencia) y a ADR-006 (confirmación tardía).

## Contexto
Un comprador puede tener máximo 4 boletas por evento, sumando reservas vigentes y boletas pagadas (**RN-02**, **S-01**), y el descuento académico se aplica a una sola de ellas (**RN-04**, **S-02**). Ambas reglas se miden por **documento y evento**, no por localidad.

ADR-005 serializa las operaciones bloqueando la fila de la **localidad**. Eso evita la sobreventa (**OB-01**, **QA-01**), pero deja dos huecos en las reglas del comprador:

1. **Solicitudes simultáneas en localidades distintas:** el mismo documento reserva a la vez en Platea y en Balcón. Cada transacción bloquea una fila diferente, ninguna ve la reserva de la otra, y juntas pueden superar las 4 boletas o recibir dos descuentos. La revisión del descuento (**CU-09**), que ocurre después de consultar el SIA, quedaba además sin protección.
2. **Confirmación tardía:** una reserva vence con el pago pendiente, el comprador reserva de nuevo y después la pasarela aprueba el primer pago (**CU-11**). Con la regla anterior (confirmar si hay cupo) podría terminar con 8 boletas o con dos descuentos.

La decisión atiende **AC-06** y **AC-11** y mantiene la regla de dependencia (**RT-01**, **QA-13**).

## Alternativas consideradas

### 1. Bloquear la fila del comprador además de la de la localidad
- **Descripción:** Dentro de la transacción, bloquear primero la fila del comprador (identificado por documento) y después la de la localidad.
- **Ventajas:** Serializa todas las operaciones de un mismo documento sin importar la localidad, usa el mismo mecanismo de ADR-005 (bloqueo pesimista de filas en PostgreSQL) y no frena a otros compradores.
- **Desventajas:** Exige que la fila del comprador exista antes de bloquearla y respetar siempre el mismo orden de bloqueo.

### 2. Bloqueo consultivo (*advisory lock*) por documento y evento
- **Descripción:** Pedir a PostgreSQL un bloqueo identificado por la pareja documento y evento.
- **Ventajas:** Es más fino (solo serializa el mismo evento) y no necesita que exista una fila.
- **Desventajas:** Es un mecanismo propio de PostgreSQL, separado de los datos; la clave suele ser un resumen numérico que puede colisionar y nada en el esquema recuerda que hay que pedirlo.

### 3. Bloquear la fila del evento
- **Descripción:** Reemplazar el bloqueo de la localidad por el del evento.
- **Ventajas:** Un solo bloqueo cubre cupo, límite y descuento.
- **Desventajas:** Todos los compradores de un evento hacen fila entre sí, aunque compren localidades distintas (**QA-09**).

### 4. Aislamiento `SERIALIZABLE` con reintentos
- **Descripción:** Dejar que la base de datos detecte los conflictos y reintentar la transacción abortada.
- **Ventajas:** No requiere decidir qué filas bloquear.
- **Desventajas:** Con alta demanda sobre un mismo evento obliga a programar reintentos y aumenta las fallas visibles, el mismo motivo por el que ADR-005 descartó el control optimista.

## Decisión
Se adopta el **bloqueo pesimista de la fila del comprador**, adicional al de la localidad de ADR-005, **siempre en el orden comprador → localidad**. Si el documento no está registrado, el comprador se crea antes de bloquearlo; el documento es único y se conservan el correo y el celular de la primera compra (**S-09**).

| Operación | Qué bloquea | Qué ocurre bajo el bloqueo |
|---|---|---|
| Reservar (**CU-08**) | comprador y localidad | contar las boletas pagadas y vigentes del evento, revisar el cupo y guardar la reserva |
| Asignar el descuento (**CU-09**) | comprador | revisar si ya hay una boleta con descuento y guardar el total, en una transacción corta posterior a la consulta al SIA |
| Confirmación tardía de una reserva vencida (**CU-11**) | comprador y localidad | revalidar cupo, estado y hora del evento, **límite de 4 boletas y descuento único**; si algo falla, reembolsar y notificar |
| Expirar o cancelar una reserva | localidad | solo libera cupo, por lo que no puede romper ninguna de las dos reglas |

Las llamadas a la pasarela, al SIA y a la mensajería siguen fuera de los bloqueos (**ADR-005**). El bloqueo es un detalle de los adaptadores de repositorio; ni el dominio ni los casos de uso conocen SQL.

## Consecuencias

### Consecuencias positivas
- **Límite y descuento garantizados (**RN-02**, **RN-04**):** se cumplen también con solicitudes simultáneas y con aprobaciones tardías.
- **Sin pérdida de concurrencia entre compradores:** solo esperan entre sí las operaciones del mismo documento.
- **Núcleo sin cambios de dependencia (**RT-01**, **QA-13**):** todo el mecanismo vive en la persistencia.

### Consecuencias negativas (costos aceptados)
- **Un bloqueo más por reserva** y las operaciones de un mismo documento se atienden en turno, incluso entre eventos distintos.
- **Un comprador que sí pagó puede recibir un reembolso** aunque haya cupo, si entre tanto reservó de nuevo y la confirmación rompería el límite o repetiría el descuento (amplía **QA-07**).

## Riesgos
- **Interbloqueo (*deadlock*) si alguna operación invierte el orden:** *Mitigación:* ninguna transacción bloquea el comprador después de la localidad; se revisa en cada *pull request*.
- **Un adaptador que cuente boletas sin bloquear al comprador reabre el hueco:** *Mitigación:* validar los escenarios de solicitudes simultáneas de **CU-08** en `validacion.md`.
