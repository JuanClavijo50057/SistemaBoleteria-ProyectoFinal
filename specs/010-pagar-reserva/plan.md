# Plan: 010 Pagar reserva (CU-10)

**Estado:** aclaraciones de comportamiento y decisiones pragmáticas aprobadas por el desarrollador (09/12/2026). Plan actualizado para revisión del gerente de desarrollo; T-01 a T-04 pueden comenzar con los contratos propios aquí definidos. La integración sigue condicionada a los contratos compartidos y dependencias indicadas. No declarar aprobaciones de integración sin evidencia. Referencia: main `2db1d1b5919f93764baf38e52dc6116a4a362cdb` (09/12/2026).

## Decisiones que aplican

| Fuente | Aplicación |
|---|---|
| ADR-001, QA-13 | Clean Architecture. Núcleo sin FastAPI, Pydantic, Psycopg, SDK ni configuración. |
| ADR-002, ADR-003 | FastAPI y pantalla comprador HTML/CSS/JS; HTTP únicamente en infraestructura. |
| ADR-004, ADR-005 | PostgreSQL Supabase; Psycopg 3 y SQL parametrizado como en CU-02/03; transacciones cortas. |
| ADR-006, QA-02, QA-06 | Puerto único PasarelaPago; persistir intento antes de cobrar; idempotencia; bloqueo de intentos pendientes/aprobados; confirmación atómica. |
| ADR-007, S-04 | Dos adaptadores Mercado Pago y Wompi; demostración determinista con simulación. El sandbox real es objetivo del ADR, no se declara verificado mediante simulación. |
| ADR-008, QA-04, QA-05 | Reloj existente en UTC; ejecutar CU-15 y evaluar vencimiento y cierre, incluso en los límites exactos. |
| ADR-009 | Un solo Composition Root; selección por .env. |
| ADR-010 | Emisión de boletas por CU-12, no desde PagarReserva. |
| ADR-011 | Bloqueo comprador → localidad cuando corresponde; confirmación tardía y límites por documento/evento se resuelven en CU-11. |
| Vista lógica y desarrollo, secuencia cu10 | Usar las clases, puertos y relaciones documentadas. |

### Precisiones pragmáticas aprobadas para esta etapa

- Reutilizar el estilo y convenciones de CU-02/03. No agregar dependencias Python: para el modo simulado basta la biblioteca estándar. No se crean ADR adicionales en esta entrega (excepción al procedimiento de planeación; registrar deuda y regularizar).
- Identificadores UUID textuales en dominio y UUID en SQL. Dinero como entero COP; `None` representa tarifa no resuelta, nunca `0`. No recalcular tarifa ni aceptar monto enviado por el navegador. Total cero se confirma sin cargo externo (E16). Tras validar las mismas condiciones de vigencia, cierre y ausencia de pago activo, persistir una operación de 0 COP identificada con `pasarela="sin_cobro"` y referencia externa nula; marcar Pago APROBADO y Reserva PAGADA en una sola transacción. No construir un adaptador adicional ni llamar a cobrar/consultar/reembolsar a un proveedor por esa operación. CU-16 deberá tratar la devolución de 0 COP sin operación financiera externa; coordinar al integrarlo.
- `EstadoPago`: PENDIENTE, APROBADO, RECHAZADO, REEMBOLSADO. `Pago`: id, reservaId, monto, pasarela, referenciaExterna (opcional antes de respuesta), estado, creadoEn y claveIdempotencia. La clave puede ser el UUID del intento, estable y única; no usar el id de reserva como clave de todos los intentos, pues debe poder reintentarse un rechazo confirmado. No permitir regresar un pago terminal a PENDIENTE. Registrar proveedor original para futuras consultas/reembolsos, incluso si cambia la pasarela activa. `sin_cobro` solo identifica operaciones gratuitas, no es una pasarela seleccionable. `Pago` permite monto 0 (entero, no bool), requiere UUID de intento/reserva y clave estable, instante con zona horaria, estado canónico y nombre de proveedor no vacío. Crear PENDIENTE; reconstruir estados históricos; permitir PENDIENTE → APROBADO/RECHAZADO y APROBADO → REEMBOLSADO, sin retrocesos; repetir el mismo resultado no cambia el pago ni genera otro efecto, y rechazar transiciones incompatibles. No exigir referencia externa a un PENDIENTE incierto o a un APROBADO gratuito; una aprobación monetaria se identifica por referencia externa, o permanece pendiente de reconciliación si falta.
- El diagrama del puerto devuelve EstadoPago pero la secuencia requiere referencia externa. Precisar con DTO inmutable `ResultadoPago` (estado: EstadoPago, referenciaExterna: str | None; resultados de proveedor APROBADO/RECHAZADO/PENDIENTE; REEMBOLSADO es estado interno, no resultado de cobrar), sin SDK ni nuevos puertos. `cobrar(reservaId, monto, claveIdempotencia)` devuelve ResultadoPago; `consultar(referenciaExterna)` devuelve ResultadoPago; `reembolsar(referenciaExterna, monto)` conserva el contrato previsto. Un error de red ambiguo no equivale a RECHAZADO. La recuperación por clave cuando no hay referencia requiere verificar capacidades del proveedor en sandbox; no afirmar que todos permiten buscar por clave. En simulación, la referencia se deriva de la clave y es reproducible entre reinicios; no emitir cobros reales.
- Operaciones transaccionales de coordinación se ubican en el puerto existente `RepositorioPago` y su adaptador (no un nuevo puerto). Contrato a coordinar con CU-08/15: `iniciarIntento(pago, ahora)` devuelve intento persistido (PENDIENTE monetario o APROBADO gratuito, este último junto con Reserva PAGADA) o conflicto; `aplicarResultado(pagoId, resultado, ahora)` devuelve el resultado de la transición (confirmado/rechazado/pendiente/derivar tardío o ya aplicado). Usar los contratos de `RepositorioReserva` y `RepositorioEvento` para lectura; la decisión de escritura se vuelve a comprobar en una sola transacción SQL, no mediante dos `guardar` independientes. Los métodos son precisiones del contrato genérico de repositorio de la vista, no nuevas clases arquitectónicas.
- Los dos adaptadores concretos empiezan con modo simulado (S-04); cada uno normaliza respuestas propias y usa referencias diferenciadas. Configuración determinista APROBADO/RECHAZADO/PENDIENTE, respuesta incierta y consulta por referencia. No fingir una integración sandbox ni solicitar datos reales de tarjeta. Integración real pendiente de contratos de tokenización, credenciales, idempotencia y API del proveedor: revisar documentación oficial, ajustar plan y aprobar antes de activarla. Nunca cobrar dinero real en validación. Si el docente exige sandbox real, E12 simulado por sí solo no lo demuestra.
- Emisión: `PagarReserva` acepta la operación real de CU-12 como callable que recibe la Reserva. Solo un retorno explícito `True` permite informar emisión verificada y limpiar `emision_pendiente`; `False` informa que no se emitieron boletas y otros valores o excepciones dejan la emisión sin verificar para recuperación idempotente. Mientras CU-12 no exista, Composition Root no registra la ruta ni monta la pantalla de pago; no se inyecta un emisor ficticio.

## Componentes

### Estado de los componentes compartidos y coordinación

En el main consultado existen `Evento`, `EstadoEvento`, `Localidad`, `RepositorioEvento`, `RepositorioLocalidad`, adaptadores de ambos, `Reloj`, sus dos adaptadores, `composicion.py`, `requirements.txt`, `.env.example`, router/pantallas de organizador. No se encontraron `Reserva`, `Pago`, sus repositorios, `PagarReserva`, `ExpirarReservas`, `EmitirBoletas`, ni router comprador. No asumir que Alan no los tiene localmente. Antes de cada bloque hacer `git fetch origin`, revisar ramas y acordar propietario de archivos compartidos. No sobrescribir ni duplicar.

| Ruta compartida (reutilizar, no crear por CU-10) | Responsable funcional / contrato mínimo requerido |
|---|---|
| `src/domain/reserva.py`, `src/domain/estado_reserva.py` | CU-08/CU-15. IDs UUID textuales; total entero nullable (`None` tarifa no resuelta, `0` tarifa gratuita); cantidad (1–4), descuentoAplicado, creadaEn, expiraEn, estado; estaVigente(ahora), estaPagada(), ocupaCupo(ahora), vencer(ahora), marcarPagada(ahora) y marcarPagadaTrasConfirmacionTardia(ahora). |
| `src/application/puertos/repositorio_reserva.py` y `src/infraestructura/repositorios/repositorio_reserva_supabase.py` | CU-08/CU-10. buscarPorId; obtenerTodos; guardar condicionado por estado; reconstrucción con total nullable. El cambio PAGADA coordinado con Pago se confirma en la transacción de `RepositorioPago`, no mediante dos guardados separados. |
| `src/infraestructura/repositorios/esquema_reservas.sql` | CU-08. Tabla `public.reservas`: id UUID PK, comprador_id, evento_id, localidad_id UUID FK, cantidad, total entero nullable, descuento_aplicado, creada_en/expira_en TIMESTAMPTZ, estado. Nombres propuestos para acordar con propietario; no crear aquí otra tabla de reservas. |
| `src/application/expirar_reservas.py` | CU-15: ejecutar() antes de validar pago; no duplicar vencimiento ni liberar cupos manualmente en CU-10. |
| `src/application/emitir_boletas.py` | CU-12: ejecutar(reserva) idempotente por reserva; emite una por cupo y delega CU-13. |
| `src/application/puertos/repositorio_evento.py`, `src/application/puertos/reloj.py`, `src/domain/evento.py` | Ya existen: buscarPorId, ahora(), estaPublicado(), ventaCerrada(ahora). |

### Archivos de CU-10 (crear o ampliar)

| Ruta | Responsabilidad |
|---|---|
| `src/domain/estado_pago.py` | EstadoPago, enumeración canónica. |
| `src/domain/pago.py` | Pago, invariantes de identidad/monto/estado, transiciones de respuesta, reconstrucción; no acceder al reloj. |
| `src/application/dto/resultado_pago.py` | DTO ResultadoPago: estado, referenciaExterna. |
| `src/application/puertos/pasarela_pago.py` | PasarelaPago con cobrar, consultar, reembolsar; documentar identidad del intento y proveedor. |
| `src/application/puertos/repositorio_pago.py` | RepositorioPago: buscar por id/reserva/referencia, obtenerTodos, guardar, eliminar interno, iniciarIntento(pago, ahora), aplicarResultado(pagoId, resultado, ahora), recuperarAprobacionesPendientes, recuperarAprobacionesPendientesDeEmision y marcarEmisionVerificada. La aplicación del resultado devuelve `(Pago, transición)` con transición confirmada, rechazada, pendiente, derivar_tardio o ya_aplicado. No exponer conexión SQL. |
| `src/application/dto/pago_entrada.py` | PagoEntrada: reservaId, sin monto ni estado. |
| `src/application/dto/pago_salida.py` | PagoSalida: pagoId, reservaId, estado, monto, mensaje, indicación de emisión cuando sea verificable. |
| `src/application/pagar_reserva.py` | PagarReserva.ejecutar(reservaId): coordina dependencias, inicio, respuesta, y llama CU-12 tras confirmación. Puede probarse inicialmente con dobles temporales de CU-15/CU-12, sin archivos de casos de uso ficticios. |
| `src/infraestructura/repositorios/esquema_pagos.sql` | DDL pagos con FK real a reservas; restricciones, índices e RLS. Solo ejecutar cuando esté acordado y aplicado el esquema de reservas. |
| `src/infraestructura/repositorios/repositorio_pago_supabase.py` | Adaptador de RepositorioPago, inyecta `proveedor_conexion` como repositorios existentes. Lectura, creación protegida y finalización transaccional. |
| `src/infraestructura/pasarelas/adaptador_mercado_pago.py` | AdaptadorMercadoPago, implementa PasarelaPago; modo simulado inicialmente, independiente de Wompi. |
| `src/infraestructura/pasarelas/adaptador_wompi.py` | AdaptadorWompi, mismo contrato, normalización propia; modo simulado inicialmente. |
| `src/infraestructura/web/pago_respuesta.py` | Esquema HTTP Pydantic; convierte enum, monto, identificadores y resultado. |
| `src/infraestructura/web/router_comprador.py` | RouterComprador existente si aparece en ramas, o crearlo una sola vez; POST /reservas/{id}/pagos. |
| `.env.example` | Documentar selector y modo de demostración, sin secretos. |
| `src/infraestructura/composicion.py` | Ampliar único root existente; conservar administración y reloj; ensamblar repositorios, pasarela, CU-15, CU-12 y CU-10. |
| `src/infraestructura/web/comprador/pago.html` | Vista mínima de pago de una reserva existente. |
| `src/infraestructura/web/comprador/pago.js` | Enviar reservaId, controlar botón/estados y resultado. |
| `src/infraestructura/web/comprador/pago.css` | Estilos mínimos, reutilizar si ya hay estilos compartidos. |
| `specs/010-pagar-reserva/validacion.md` | Evidencia escenario por escenario, limitaciones y regla de dependencia. |

### Esquema relacional aprobado en el plan (coordinar FK de reservas antes de ejecutar)

`public.pagos`: `id UUID PRIMARY KEY`, `reserva_id UUID NOT NULL REFERENCES public.reservas(id)`, `monto BIGINT NOT NULL CHECK (monto >= 0)`, `pasarela TEXT NOT NULL`, `referencia_externa TEXT NULL`, `estado TEXT NOT NULL CHECK (estado IN ('PENDIENTE','APROBADO','RECHAZADO','REEMBOLSADO'))`, `creado_en TIMESTAMPTZ NOT NULL`, `clave_idempotencia UUID NOT NULL UNIQUE`, `resultado_pendiente TEXT NULL CHECK (resultado_pendiente IS NULL OR resultado_pendiente = 'APROBADO')` y `emision_pendiente BOOLEAN NOT NULL DEFAULT FALSE`. `resultado_pendiente` conserva aprobaciones por resolver mediante CU-11; `emision_pendiente` conserva pagos aprobados cuya emisión aún no fue verificada. Ambos son datos de entrega, no estados del dominio. Confirmar una reserva gratuita o aprobar un pago marca `emision_pendiente` en la transacción; CU-10 lo limpia solo después de que CU-12 devuelva evidencia explícita de emisión. Para `sin_cobro` exigir monto cero y referencia nula; para proveedores externos exigir monto positivo. Índice único parcial en `reserva_id` donde estado IN ('PENDIENTE','APROBADO') y único parcial en `(pasarela, referencia_externa)` cuando la referencia no es nula; índices para reservas, aprobación tardía y emisión pendiente. No borrar tablas ni usar cascada destructiva sobre pagos. Habilitar RLS sin acceso anónimo; backend PostgreSQL con credenciales privadas. Los constraints no sustituyen validaciones de negocio. Si ya hay una tabla pagos, revisar estructura y acordar migración no destructiva; `IF NOT EXISTS` no valida columnas preexistentes.

## Casos de uso que reutiliza

- **CU-15 ExpirarReservas:** obligatorio antes de iniciar pago. Reutilizar sin copiar lógica.
- **CU-12 EmitirBoletas:** obligatorio después de una transición efectiva a PAGADA. CU-12 usa CU-13, no CU-10 directamente.
- CU-08/09 proporcionan la reserva y total definitivo; no se invocan directamente desde CU-10. CU-11 resuelve respuestas posteriores, CU-16 reembolsa desde CU-11. No agregar dependencias directas CU-10 → CU-11, CU-13 o CU-16. La entrega durable se realiza desde infraestructura: el repositorio conserva la aprobación pendiente y su referencia; la composición/integración de CU-11 recupera esos registros al arrancar y en su mecanismo de reconciliación, y entrega la identidad del intento, referencia y resultado a CU-11. No se añade dependencia directa desde PagarReserva. El contrato concreto de invocación/reconciliación con CU-11 se acuerda antes de conectar; la persistencia del marcador sí forma parte de CU-10.

## Flujo

Fuente primaria: `docs/diagramas/secuencias/cu10-pagar-reserva.puml` (y CU-11/15 para fronteras).

1. Router recibe identificador; busca reserva y evento mediante puertos. CU-10 usa reloj y CU-15. Rechaza inexistencia, reserva no VIGENTE o vencida, evento no publicado/cerrado, total `None`, o pago pendiente/aprobado. No cobra ni emite (E04–E10).
2. Inicio de intento: construir Pago con total definitivo, proveedor, UUID y clave estable. La transacción revalida los datos persistidos con `ahora` del puerto y adquiere los bloqueos en orden evento (FOR SHARE) → localidad (FOR UPDATE) → reserva (FOR UPDATE) → pago. CU-15 bloquea localidad → reserva, orden compatible porque no solicita evento. El pago normal no bloquea comprador: VIGENTE → PAGADA no cambia la suma de boletas reservadas/pagadas; una aprobación tardía queda pendiente y CU-11 aplica el orden comprador → localidad al intentar confirmarla. Insertar el intento solo si sigue permitido y proteger duplicados con índice parcial. Para monto cero, insertar APROBADO y marcar la reserva PAGADA en la misma transacción; para monto positivo confirmar el intento PENDIENTE antes de salir a red. Las llamadas a pasarela ocurren después del commit.
3. Para monto positivo llamar `PasarelaPago.cobrar` fuera de la transacción. Para monto cero no salir a red: usar la operación atómica de confirmación gratuita del paso 2, bajo las mismas validaciones y bloqueos, registrando la operación y la reserva juntas; continuar en paso 6 solo si se confirmó (E16). Reutilizar la misma clave en una repetición técnica del mismo intento, no crear otra clave por fallo ambiguo. Si no hay respuesta concluyente, mantener PENDIENTE y no lanzar nuevo cobro (E03, E15).
4. Abrir nueva transacción para aplicar resultado. Bloquear/releer filas necesarias según mismo protocolo. Si pago ya fue resuelto, no repetir la transición ni la emisión. RECHAZADO persiste estado y referencia sin reactivar una reserva vencida/anulada; si sigue vigente permite reintento (E02). PENDIENTE guarda referencia, no altera vencimiento (E03).
5. APROBADO: obtener un instante fresco del Reloj, comprobar de nuevo reserva vigente, evento publicado y no iniciado, antes de confirmar. Si procede, en una única transacción escribir Pago APROBADO y Reserva PAGADA, sin volver a descontar el cupo; rollback de ambas ante error. Si ya no procede, guardar atómicamente `resultado_pendiente=APROBADO` y la referencia recibida manteniendo el Pago PENDIENTE y sin confirmar Reserva ni emitir (E17). Devolver pendiente de resolución. Si falta referencia, conservar clave e identidad y dejar pendiente de reconciliación; nunca inventar una referencia real. El marcador debe sobrevivir reinicios. Infraestructura entregará el resultado a CU-11 cuando esté integrado; CU-11 revalidará y resolverá de forma idempotente, limpiando el marcador únicamente al persistir su decisión definitiva. No borrar el marcador antes de confirmar la transición. Si CU-11 aún no existe, demostrar persistencia y recuperación, no afirmar resolución final. No perder respuestas aprobadas ni marcar como RECHAZADO por falta de cupo.
6. Tras commit de aprobación normal, invocar CU-12. CU-12 debe ser idempotente por reserva; si emisión falla, conservar pago aprobado y registrar que emisión/entrega está pendiente. No volver a cobrar; no prometer que se enviaron QR si todavía no se verificó. La recuperación de emisión corresponde a integración CU-12/13 (E01/E05/E14).
7. Router retorna HTTP 200 para aprobado/rechazado, 202 para pendiente o incertidumbre, 409 para conflictos de estado/tiempo/total; 404 si reserva inexistente, 422 para entrada HTTP inválida, 503 ante fallo de almacenamiento sin revelar secretos. El navegador representa el resultado; no aplica reglas del negocio (E01–E11/E15–E17).
8. QA-02: demostrar dos adaptadores mediante cambio de `.env` y reinicio, reservas independientes, revisar `git diff`/historial: 0 cambios núcleo al incorporar/activar segundo adaptador. QA-13: revisar imports/lectura de entorno. QA-09: medir recorrido real integrado, no solo tiempo de respuesta de POST. E12–E14. QA-07 pertenece a CU-11; dejar frontera visible hasta integrarlo.

**Concurrencia y recuperación:** las restricciones únicas garantizan que dos peticiones concurrentes no creen dos intentos activos. No mantener locks mientras el proveedor responde. La aprobación y el cambio de reserva son atómicos. Un timeout o caída después del cobro no habilita nuevos intentos; la reconciliación por referencia/clave y los casos tardíos deberán verificarse con CU-11. No declarar completo QA-06 si solo se prueba un doble en memoria. Pruebas SQL concurrentes con dos conexiones y registros de demostración aislados; no modificar datos de Alan ni otros registros reales.

## Configuración

Reutilizar DATABASE_URL, RELOJ_ADAPTADOR, RELOJ_INSTANTE_INICIAL de `.env.example`. Nuevas variables aprobadas (solo Composition Root las lee):

- `PASARELA_ADAPTADOR=mercado_pago` o `wompi`.
- `PASARELA_MODO=simulado` (único modo inicial; rechazar cualquier otro hasta implementación aprobada).
- `PASARELA_RESULTADO_SIMULADO=APROBADO` (también RECHAZADO, PENDIENTE; caso de incertidumbre para pruebas controladas). El resultado no se acepta desde el navegador.

No incluir credenciales reales, ni habilitar cobros reales. Validar configuración al arrancar. Antes de tener todos los CU dependientes, conservar el arranque administrativo existente; no registrar la ruta de pago como funcional con dependencias faltantes. Usar dobles temporales en comandos de verificación, no en producción. Mantener archivos y contratos sincronizados con la rama de Alan.

## Interfaz web

Pantalla de comprador `pago.html`: muestra id de reserva, total definitivo cuando lo entrega CU-08/09, botón pagar, resultado y mensaje. POST envía solo id en la ruta; nunca importe, estado ni selector de pasarela. Deshabilitar botón mientras responde, después de APROBADO y durante PENDIENTE; tras rechazo permitir nuevo intento solo si backend lo admite. Mostrar motivo de 409/404 y no afirmar entrega de QR sin evidencia. Sin capturar PAN/CVV ni simular datos sensibles. Acceso desde pantalla de reserva cuando se integre CU-08; mientras tanto abrir con identificador de reserva de demostración. No agregar una API de consulta no documentada solo para obtener total: coordinar con CU-08. Servir estáticos desde el root existente y preservar `/organizador`.

## Fuera de alcance

Crear reservas/compradores, cálculo de descuento, tarea periódica de expiración, emisión/QR, notificación, webhook/confirmación tardía, reembolso y cancelación: corresponden a sus CU respectivos. No duplicar sus implementaciones. Integración sandbox real con credenciales y contratos de proveedor no verificados; no considerar los simuladores como demostración de conexión real. Pendientes de integración (no bloquean T-01 a T-04): contratos compartidos, entrega/reconciliación durable con CU-11, recuperación de emisión con CU-12/13 y aceptación por el docente del modo simulado para entrega. Total cero y conservación durable del resultado tardío ya fueron aprobados. No se afirma que la entrega a CU-11, los sandbox reales ni la recuperación de emisión estén implementados. No cambiar ADR ni vistas en esta fase; la excepción metodológica se registra en docs/USO_IA.md. E01 y E14 integrales, E06, E07, E15, E16 y E17 con sus dependencias, y validación definitiva de CU-10 quedan condicionados a sus dependencias.
