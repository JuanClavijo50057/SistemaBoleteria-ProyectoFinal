# Fase 1: Especificar

Entrada: `AGENTS.md`, `docs/arquitectura.md`, la fila del caso de uso indicado (CU-NN) en el catálogo de `docs/drivers.md` §2, las reglas (RN) y supuestos (S) de `docs/vision.md` que cita esa fila, los escenarios de calidad (QA) de `docs/drivers.md` §5 que lo afectan y, si el CU es primario (drivers.md §4), su secuencia en `docs/diagramas/secuencias/`. La carpeta `specs/NNN-nombre/` lleva el número del CU y el nombre de la columna "Se especifica en".

Produce `specs/NNN-nombre/spec.md` con este formato:

```text
# language: es
# Traza: CU-NN, RN-NN, S-NN, QA-NN, ADR-NNN
Característica: <nombre del caso de uso>
  <rol, acción y beneficio>

  Escenario: <flujo básico>
    Dado ...
    Cuando ...
    Entonces ...
  Escenario: <flujo alterno o excepción>
  Escenario: <un QA que toca el CU, con su medida>
```

Reglas:
- El flujo básico del CU es un escenario; cada flujo alterno o excepción es otro; cada QA que toca el CU es otro con su medida.
- Cada escenario se comprueba con un sí o un no, con datos concretos: documentos, cantidades de boletas, aforos y montos enteros en COP.
- Los escenarios que dependen del tiempo (10 minutos de la reserva, hora de inicio del evento) fijan la hora con el reloj controlable, para validarlos sin esperar (RT-04).
- Los escenarios que dependen de un sistema externo dicen qué responde el adaptador simulado (SIA, pasarela o mensajería).
- La traza cita solo IDs que existen en `docs/vision.md`, `docs/drivers.md` y `docs/adr/`.
- Describir comportamiento, no cómo se programa (el cómo va en `plan.md`): nada de clases, tablas ni endpoints.
- No inventar requisitos. Donde falte información, escribir en ese mismo lugar el comentario `# [NECESITA ACLARACIÓN: <pregunta concreta>]` (con `#` delante, para que siga siendo Gherkin válido) y seguir con lo demás.
- Al terminar, listar todas las marcas `[NECESITA ACLARACIÓN]` que dejó.
- Al terminar, detenerse y esperar revisión de la persona.

Revisión de la persona:
- Verificar cada escenario contra el caso de uso, las RN y los QA, y completar en este mismo `spec.md` lo que falte.
- Resolver cada marca `[NECESITA ACLARACIÓN]` y borrarla. La revisión termina cuando no queda ninguna.
- Confirmar que la columna "Se especifica en" de `docs/drivers.md` enlaza a esta carpeta.
- Los escenarios de `spec.md` son los criterios de aceptación del issue del CU en GitHub Projects.
