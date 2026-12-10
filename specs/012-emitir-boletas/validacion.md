# Validación CU-12: Emitir boletas con QR

Fecha: 10/12/2026.

## Cómo se ejecutó

- Aplicación construida con `crear_app` (Composition Root real), servida con uvicorn y conectada a PostgreSQL en Supabase.
- Reloj controlable en `2026-12-09T15:01:00Z` (10:01 en Colombia) y pasarela Mercado Pago simulada.
- CU-13 no existe: la entrega se comprobó con un doble inyectado en `enviar_boletas`, que registra cada envío o falla cuando el escenario lo pide. No se envió ningún mensaje real.
- Los fallos y los códigos repetidos se provocaron sustituyendo en memoria los métodos de `GeneradorBoletaQR`.
- El contenido de cada QR se leyó con OpenCV, instalado fuera del repositorio; no es dependencia del proyecto.
- Antes de las pruebas se aplicaron `esquema_pagos.sql` y `esquema_boletas.sql`. Los eventos, localidades, reservas, pagos y boletas de prueba se borraron al terminar cada corrida; quedaron los 2 eventos y 3 localidades que ya había.

## Escenarios E01–E18

| Escenario | Estado | Evidencia / límite |
|---|---|---|
| E01 | Parcial | Pago por HTTP: 2 boletas EMITIDA de 50000 sin descuento, códigos y QR distintos, cada QR contiene solo su código, 1 entrega al doble. El envío al correo y celular depende de CU-13. |
| E02 | Cumple | 1, 2, 3 y 4 boletas con igual número de códigos y QR; cupo 99, 98, 97 y 96. El cupo se calculó con una consulta (CU-07 no existe). |
| E03 | Cumple | 25000+50000, 35000+50000, 50000+50000 y 23333+33333; marca de descuento en 1, 1, 0 y 1 boleta. |
| E04 | Parcial | CU-11 no existe. Sobre una reserva PAGADA y un pago APROBADO preparados a mano: 2 boletas y 1 entrega. No se probó VENCIDA → PAGADA. |
| E05 | Cumple | Pago `sin_cobro` de 0, 2 boletas de 0 COP, 1 entrega al doble. |
| E06 | Parcial | 0 boletas y 0 entregas con pago PENDIENTE, RECHAZADO, reserva VENCIDA y ANULADA. La fila del reembolso depende de CU-11. Ver observación 1. |
| E07 | Cumple | Al repetir: mismos códigos, QR y valores; emitidas, sin nueva entrega. |
| E08 | Cumple | 5 pares de emisiones simultáneas: 4 boletas, 0 códigos repetidos y 1 entrega por reserva. |
| E09 | Cumple | Queda `C-NUEVO` con su QR; la boleta `C-REPETIDO` no cambia. |
| E10 | Cumple | Falla en el tercer QR: 0 boletas, 0 entregas, pago APROBADO con emisión pendiente, reserva PAGADA, cupo 96, mensaje de "todavía no se han emitido". |
| E11 (QA-12) | Parcial | Envío con error: 2 boletas EMITIDA, pago y reserva intactos, `boletasEnviadas=false` y mensaje exacto. La pantalla se comprobó ejecutando `pago.js` con un DOM simulado, no en un navegador. El reenvío depende de CU-14. |
| E12 (QA-10) | Cumple | 25 reservas: 100 boletas, 100 códigos distintos de 22 caracteres, 0 pares incrementales, 100 QR leídos. Ver observación 2. |
| E13 (QA-09) | Pendiente | Requiere CU-07, CU-08, CU-09 y CU-13. |
| E14 (QA-13) | Cumple | `domain/` y `application/` solo importan la biblioteca estándar y sus propias capas; sin `qrcode`, `secrets`, entorno ni reloj del sistema. |
| E15 | Cumple | Con 2 códigos repetidos: 3 intentos y 1 boleta; con 3: 3 intentos y 0 boletas. Pago APROBADO y reserva PAGADA. |
| E16 | Cumple | Sin intervalo configurado: a los 65 s con el generador fallando seguía en 0 boletas; al repararlo, 2 boletas a los 48,1 s, 1 entrega y 1 solo pago. |
| E17 | Cumple | Con intervalo 10: 2 boletas a los 4,7 s de reparar el generador, sin editar código. |
| E18 | Cumple | Con `0`, `-5`, `1.5` y `abc`, `uvicorn` termina con código 1 y un mensaje que nombra `EMISION_INTERVALO_SEGUNDOS`. |

Resumen: 13 cumplen, 4 parciales y 1 pendiente.

## Observaciones

1. E06 falló una vez en la primera corrida: la solicitud de pago respondió sin datos del pago y no se guardó el cuerpo de la respuesta. En 4 repeticiones pasó. La causa no quedó confirmada.
2. E12 falló en la primera corrida porque el detector básico de OpenCV no leyó algunos QR (11 de 600 en una muestra aparte). Con el detector `QRCodeDetectorAruco` como respaldo, los 600 de la muestra coincidieron con su código. No se probó la lectura con la cámara de un teléfono.

## Pendientes de integración

- CU-13 debe aportar `enviar_boletas` a `crear_app`. Mientras no exista, la aplicación emite pero informa las boletas como no enviadas.
- CU-11 debe dejar `emision_pendiente` al confirmar tarde.
- CU-05 y CU-16 deben pasar el pago a REEMBOLSADO para que no se reintente su emisión.
- Si el proceso se detiene entre guardar las boletas y enviarlas, el reintento no las envía: quedan para el reenvío de CU-14.
