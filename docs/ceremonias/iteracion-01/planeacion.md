# Acta de planeación — Iteración 01

## 1. Contexto y objetivo de la iteración
La Iteración 01 se orienta a consolidar la base organizacional y arquitectónica del sistema de boletería para eventos culturales de la Universidad de Caldas (`SistemaBoleteria-ProyectoFinal`), dejando definidas las reglas de trabajo del equipo, las decisiones arquitectónicas (`ADR-001` a `ADR-010`), las vistas del sistema y el documento base de arquitectura (`docs/arquitectura.md`).

Por restricción de tiempo en esta fase, se acuerda cerrar esta iteración con la documentación base lista y trasladar la redacción de especificaciones (`spec.md`), planes (`plan.md`), tareas (`tasks.md`) y el desarrollo e implementación funcional bajo Specification-Driven Development (SDD) a la Iteración 02.

## 2. Equipo y dinámica de trabajo
- **Integrantes:** Juan Felipe Clavijo Yepes y Alan Nayib Soto.
- **Dinámica:** Trabajo en ramas de Git y *pull requests* con revisión entre pares, manteniendo la documentación desacoplada y sin contaminar el núcleo del sistema.
- **Estado de normas y roles:** `roles.md` y `normas.md` establecidos como base inicial del equipo.

## 3. Alcance y distribución de trabajo en la iteración 01
- **Decisiones arquitectónicas (`ADR-001` a `ADR-010`):** Redactadas en sus respectivas ramas y *pull requests*, cubriendo Clean Architecture, FastAPI, HTML + CSS + JavaScript, Supabase (PostgreSQL como DBaaS), persistencia y concurrencia con bloqueo pesimista e identificación por documento, modelo de integración con pasarelas (estados, idempotencia y reembolso automático ante confirmaciones tardías), pasarelas concretas (Mercado Pago Colombia y Wompi), mensajería (correo gratuito y adaptador simulado) y SIA simulado, reloj del sistema y reloj controlable con expiración al consultar/periódica y cierre al inicio del evento, configuración por variables de entorno y punto único de composición, y emisión de boletas con código aleatorio no consecutivo y generación local gratuita de QR.
- **Vistas arquitectónicas y diagramas de secuencia (`docs/vistas/`):** En desarrollo por Alan Nayib Soto (contexto, lógica, desarrollo, procesos, física/despliegue y diagramas de secuencia de los casos de uso primarios).
- **Documento base de arquitectura (`docs/arquitectura.md`):** Consolidado a partir de los 10 ADR y las vistas en curso, registrando también la deuda técnica inicial aceptada.

## 4. Elementos aplazados a la iteración 02
- Elaboración de artefactos SDD por caso de uso (`spec.md`, `plan.md`, `tasks.md` y `validacion.md`).
- Implementación del código del núcleo, adaptadores, interfaz web y pruebas automáticas.

## 5. Criterios de cierre de la iteración 01
- Todos los ADR (`001` a `010`) y `docs/arquitectura.md` subidos y revisados en sus ramas/*pull requests*.
- Vistas y diagramas de secuencia integrados o enlazados en la estructura de documentación.
- Repositorio listo para iniciar el ciclo SDD y la implementación en la Iteración 02.