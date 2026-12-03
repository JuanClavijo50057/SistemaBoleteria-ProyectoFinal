# Fase 3: Descomponer

Entrada: `AGENTS.md`, `docs/arquitectura.md`, `docs/vistas/03-desarrollo.md`, `spec.md` y `plan.md` de la funcionalidad indicada.

Produce `tasks.md` con este formato:

```text
# Tareas: NNN <nombre> (CU-NN)

- [ ] T-NN Título corto
      Archivos: rutas que se crean o cambian
      Escenarios: los de spec.md que atiende
      Depende de: T-NN o "ninguna"
      Estimación: horas (máximo 4)
```

Reglas:
- Cada tarea toca una sola clase o archivo.
- Cada tarea cabe en 4 horas o menos: es un sub-issue del CU en GitHub Projects. Si no cabe, dividirla.
- Orden de adentro hacia afuera: dominio, puertos, casos de uso, adaptadores de salida, adaptadores de entrada, Composition Root y `.env.example`, interfaz web, datos de demostración (si el CU los necesita).
- Solo se usan los archivos y componentes que nombra `plan.md`.
- Cada escenario de `spec.md` aparece en al menos una tarea.
- Incluir una tarea final de validación que produce `validacion.md`.
- No escribir código en esta fase.
- Al terminar, detenerse y esperar revisión.

Revisión de la persona: el gerente de planeación registra cada tarea como sub-issue con su estimación, responsable e iteración.
