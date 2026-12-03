# Fase 2: Planear

Entrada: `AGENTS.md`, `docs/arquitectura.md`, los ADR que nombra su índice (§6) en `docs/adr/`, `docs/vistas/01-logica.md`, `docs/vistas/03-desarrollo.md` y el `spec.md` de la funcionalidad indicada.

Produce `plan.md` con estas secciones:

```text
# Plan: NNN <nombre> (CU-NN)
## Decisiones que aplican      (ADR y vistas, con su ID, y qué exige cada uno aquí)
## Componentes                 (rutas de archivos en src/ por capa: domain, application,
                                application/puertos, infraestructura; puertos y adaptadores
                                tal como se llaman en vistas/03-desarrollo.md)
## Casos de uso que reutiliza  (según la vista de usos de 03-desarrollo.md)
## Flujo                       (diagrama de docs/diagramas/secuencias/ si el CU es primario;
                                si no, pasos numerados entre los mismos componentes)
## Configuración               (variables de .env que lee o agrega, si aplica)
## Interfaz web                (pantallas HTML/JS del organizador o del comprador que toca)
## Fuera de alcance
```

Reglas:
- Si `spec.md` todavía tiene marcas `[NECESITA ACLARACIÓN]`, no planear: avisar y detenerse.
- El plan no rehace la arquitectura: la aterriza en la funcionalidad.
- No inventar componentes, puertos ni adaptadores que no estén en las vistas. Si hace falta uno nuevo, decirlo y detenerse.
- No crear ciclos entre casos de uso: solo las relaciones de la vista de usos.
- Cada escenario de `spec.md` debe poder seguirse en el Flujo.
- Si el plan necesita una decisión que no existe (una librería, un formato, una tabla nueva), detenerse: primero se escribe el ADR.
- Al terminar, detenerse y esperar revisión de la persona.

Revisión de la persona: el gerente de desarrollo aprueba el `plan.md` frente a los ADR y la vista de desarrollo.
