# Contexto del sistema: Sistema de Boletería para los eventos culturales de la universidad

> Nivel 1 de C4. El contexto no es una vista de 4+1: es el marco que encuadra a todas. Diagrama: [contexto.puml](diagramas/contexto.puml)

## 1. Presentación principal

El Sistema de Boletería aparece como una caja negra, rodeada de las dos personas que lo usan (comprador y organizador) y de los tres sistemas externos con los que se comunica (pasarela de pago, SIA y servicio de mensajería). Responde: ¿qué hay afuera y cómo se comunica el sistema con ello?

Diagrama: [diagramas/contexto.puml](diagramas/contexto.puml)

## 2. Catálogo de elementos

| Elemento | Tipo | Rol o responsabilidad | Interacción con el sistema |
|----------|------|-----------------------|----------------------------|
| Comprador | Persona | Estudiante, egresado o público general. Consulta la cartelera, reserva de 1 a 4 boletas, paga y pide el reenvío de sus boletas. Se identifica con documento, correo y celular, sin contraseña (RN-02) | Interfaz web del comprador (HTTPS) |
| Organizador | Persona | Registra eventos y localidades, los publica, los cancela y consulta sus ventas. Entra con credenciales precargadas (S-03) | Interfaz web del organizador (HTTPS) |
| Sistema de Boletería | Sistema en alcance | Gestiona eventos, cupos, reservas, tarifas, pagos, boletas con QR y notificaciones | Con todos los demás elementos |
| Pasarela de pago | Sistema externo | Cobra, reembolsa y responde aprobado, rechazado o pendiente. Hay dos adaptadores intercambiables: Mercado Pago Colombia y Wompi (ADR-006, ADR-007) | HTTPS hacia la pasarela; confirmación tardía por webhook HTTPS |
| SIA | Sistema externo | Informa si un documento es de estudiante, egresado, ambos o ninguno. En el proyecto es simulado (S-04, ADR-007) | Puerto ConsultaAcademica (llamada en el mismo proceso al adaptador simulado) |
| Servicio de mensajería | Sistema externo | Entrega al comprador las boletas con QR, los reembolsos y las cancelaciones. Correo SMTP o adaptador simulado (ADR-007) | SMTP |

## 3. Justificación

- CU-08, CU-09, CU-10, CU-11, CU-13 y CU-15 (primarios) definen al comprador y las tres integraciones.
- CU-01 a CU-06 (administración, drivers.md §2.1) definen al organizador.
- OB-04 y RT-01: la pasarela y la mensajería son sistemas aparte que el equipo no controla y que pueden cambiar; por eso quedan fuera de la caja y se conectan por puertos (ADR-001, ADR-006).
- S-04: el SIA no se conecta al sistema real de la universidad; se usa un simulado con datos de prueba (ADR-007).
- RT-05: el comprador y el organizador usan interfaces web, ambas sobre el mismo sistema (ADR-003).
- Preocupación del Administrador del SIA (vision.md §4): la integración es por un puerto, sin acceder a la base de datos interna del SIA.

## 4. Comportamiento

Los escenarios (+1) empiezan aquí: [CU-08 reservar boletas](diagramas/secuencias/cu08-reservar-boletas.puml) muestra la entrada del comprador, [CU-09 calcular tarifa](diagramas/secuencias/cu09-calcular-tarifa.puml) la consulta al SIA, [CU-11 confirmación tardía](diagramas/secuencias/cu11-confirmacion-tardia.puml) la entrada desde la pasarela y [CU-13 notificar](diagramas/secuencias/cu13-notificar-comprador.puml) la salida hacia la mensajería.

## 5. Vistas relacionadas

- [Procesos](vistas/02-procesos.md): qué contenedor habla con cada sistema externo.
- [Física](vistas/04-fisica.md): por qué red sale cada conexión.
- [Escenarios](vistas/05-escenarios.md): índice de las secuencias.
