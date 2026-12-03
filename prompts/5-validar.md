# Fase 5: Validar

Entrada: `AGENTS.md`, `docs/arquitectura.md`, `spec.md`, `plan.md`, `tasks.md` y el código de `src/`.

Produce `validacion.md` con:

```text
# Validación: NNN <nombre> (CU-NN)

## Validación funcional
| Escenario | Resultado (Cumple o No cumple) | Evidencia |

## Validación arquitectónica
- Regla de dependencia: ningún import de infraestructura/, FastAPI, Pydantic, Supabase,
  qrcode ni SDK externos, ni lectura de os.environ, dentro de src/domain/ y src/application/.
- El tiempo solo se lee del puerto Reloj.
- Cada ADR citado en el plan se ve en el código (archivo y línea).
- Si el CU usa pasarela o mensajería: el adaptador se cambia solo editando .env (QA-02, QA-03).
- Se cumplen las convenciones de AGENTS.md.
```

Reglas:
- Un resultado por cada escenario de `spec.md`, con evidencia concreta: salida de ejecución, respuesta de la interfaz o de la API, archivo y línea, o registro del adaptador simulado.
- Los escenarios de tiempo se validan adelantando el reloj controlable, sin esperas reales.
- Para la regla de dependencia, mostrar la búsqueda de imports que se ejecutó y su resultado.
- No dar un escenario por cumplido sin evidencia.
- Si algo no coincide, informarlo; no corregirlo en esta fase.
- Si se encuentra deuda técnica que no está en `docs/arquitectura.md` §6, listarla al final para que la persona la registre.
- Al terminar, detenerse: la persona verifica la evidencia.

Revisión de la persona: el gerente de calidad y proceso revisa el `validacion.md`.
