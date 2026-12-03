# Mensaje de arranque

Se copia al inicio de cada sesión, en cualquier agente. Una sesión nueva por fase o por tarea: en conversaciones largas el agente olvida lo que leyó al inicio.

```text
Antes de hacer cualquier cosa, lee estos archivos:
1. AGENTS.md
2. docs/arquitectura.md
3. docs/drivers.md
4. docs/vistas/03-desarrollo.md

Resume en tres líneas las reglas que vas a respetar.

Después ejecuta prompts/1-especificar.md para specs/008-reservar-boletas/ (CU-08) y detente al terminar.
```

Para otra fase o funcionalidad se cambia solo la última línea: el archivo de `prompts/`, la carpeta de `specs/` y el CU. El número de la carpeta es el del caso de uso en el catálogo de `docs/drivers.md` §2 (CU-08 → `008`), y el nombre completo de la carpeta está en su columna "Se especifica en".

En la fase de implementar, la última línea nombra también la tarea:

```text
Después ejecuta prompts/4-implementar.md para specs/008-reservar-boletas/ (CU-08), tarea T-03, y detente al terminar.
```
