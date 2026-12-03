# Vista física: diagrama de despliegue

> Dónde se ejecuta cada contenedor. Diagrama: [04-fisica.puml](../diagramas/04-fisica.puml). Para ingenieros de infraestructura. Notación: diagrama UML de despliegue (nodos, componentes y conexiones).

## 1. Presentación principal

Despliegue del Sistema de Boletería: los navegadores de comprador y organizador, un servidor de aplicación con el proceso de la API, la base de datos en la nube de Supabase y los servicios externos de pago y correo. Muestra los nodos, qué aloja cada uno y por qué protocolo se conectan.

Diagrama: [diagramas/04-fisica.puml](../diagramas/04-fisica.puml)

## 2. Catálogo de elementos

| Nodo | Contenedores que aloja | Características | Conexiones |
|------|------------------------|-----------------|------------|
| Equipo del comprador (navegador) | Interfaz web del comprador | No requiere instalación ni cuenta (RN-02, ADR-003) | API de boletería (JSON / HTTPS) |
| Equipo del organizador (navegador) | Interfaz web del organizador | Credenciales precargadas en los datos de demostración (S-03) | API de boletería (JSON / HTTPS) |
| Servidor de aplicación | API de boletería (FastAPI sobre Uvicorn), páginas estáticas de las dos interfaces, tarea periódica de expiración, SIA simulado y, si se elige, mensajería simulada | Un solo proceso; lee `.env` al arrancar para elegir los adaptadores y fallar de inmediato si falta un valor (ADR-009) | Supabase (SQL sobre TLS), pasarela activa (HTTPS y webhook), servidor de correo (SMTP) |
| Supabase (nube) | PostgreSQL | Base de datos gestionada; transacciones y bloqueo de filas (ADR-004, ADR-005) | API de boletería (SQL) |
| Pasarelas de pago (sandbox) | Mercado Pago Colombia y Wompi | Solo una está activa a la vez, según la configuración (ADR-007, ADR-009) | API (HTTPS); webhook hacia la API |
| Servidor de correo | Servicio SMTP | Envía las boletas con QR; se puede reemplazar por la mensajería simulada (ADR-007) | API (SMTP) |

**Punto abierto:** ningún documento del proyecto define dónde se aloja el Servidor de aplicación (equipo local de demostración o un servicio en la nube). El webhook de la confirmación tardía (CU-11) necesita que la pasarela pueda llegar a la API. Esta decisión debe registrarse en un ADR o en el README cuando se tome.

## 3. Justificación

- RT-03 y ADR-004: la base de datos relacional es Supabase, gestionada en la nube, así que el equipo no administra un servidor de base de datos.
- RT-05 y ADR-003: las interfaces son páginas estáticas; el navegador es el único requisito del usuario.
- ADR-002 y ADR-008: la API y la tarea periódica comparten el proceso, por lo que la expiración periódica y la expiración bajo demanda usan el mismo puerto Reloj.
- OB-04, RT-02 y ADR-009: cambiar de pasarela o de mensajería es cambiar `.env` y reiniciar el proceso, sin desplegar código nuevo.
- S-04 y ADR-007: el SIA simulado vive en el servidor de aplicación; no hay conexión con el SIA real de la universidad.
- Riesgo de ADR-004: si falla la red hacia Supabase durante la demostración, el sistema no puede reservar; se verifica el proyecto de Supabase antes de cada sesión.

## 4. Comportamiento

La secuencia de [CU-10](../diagramas/secuencias/cu10-pagar-reserva.puml) cruza los nodos: entra desde el navegador, escribe en Supabase y sale hacia la pasarela en sandbox. La de [CU-11](../diagramas/secuencias/cu11-confirmacion-tardia.puml) entra desde la pasarela por webhook. La de [CU-13](../diagramas/secuencias/cu13-notificar-comprador.puml) sale por SMTP.

## 5. Vistas relacionadas

- [Procesos](02-procesos.md): cada contenedor de esa vista aparece en un nodo de esta.
- [Contexto](../contexto.md): cada sistema externo aparece con su protocolo.
- ADR-004 y ADR-009: base de datos en la nube y configuración por variables de entorno.
