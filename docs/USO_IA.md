# Registro de uso de inteligencia artificial

**Proyecto:** Sistema de Boletería para los Eventos Culturales de la Universidad de Caldas  
**Asignatura:** Arquitectura de Soluciones de Software  
**Equipo:** Juan Felipe Clavijo Yepes y Alan Nayib Soto  
**Metodología:** Specification-Driven Development (SDD)

## 1. Herramientas utilizadas

Durante el proyecto utilizamos inteligencia artificial como apoyo para la documentación, la implementación y la revisión de los casos de uso. Su uso estuvo orientado por los requisitos del sistema, las decisiones arquitectónicas y las instrucciones de trabajo definidas por el equipo.

| Integrante | Herramienta | Uso |
|---|---|---|
| Alan Nayib Soto | Claude Code | Apoyo al desarrollo de los componentes y casos de uso asignados. |
| Juan Felipe Clavijo Yepes | Antigravity (AGY) | Agente principal durante las primeras sesiones de implementación. |
| Juan Felipe Clavijo Yepes | Codex CLI | Continuación del desarrollo cuando se agotó la cuota de uso de AGY. |
| Juan Felipe Clavijo Yepes | ChatGPT | Apoyo para preparar prompts, revisar reportes de implementación, discutir decisiones técnicas, organizar tareas y orientar el uso de Git. |

El cambio de AGY a Codex respondió principalmente a los límites de tokens y cuotas de uso, no a un cambio de arquitectura o metodología. Se conservó el contexto del repositorio para dar continuidad al trabajo con el nuevo agente.

## 2. Estrategia principal de desarrollo asistido por IA

La estrategia utilizada principalmente por Juan Felipe consistió en separar la orientación y revisión del trabajo de su ejecución. ChatGPT se utilizó como apoyo para preparar y ajustar los prompts, mientras que AGY y, posteriormente, Codex se encargaron de implementar los cambios directamente en el repositorio local.

El flujo habitual fue el siguiente:

1. **Preparar el contexto:** proporcionar al agente `AGENTS.md`, los documentos arquitectónicos y ADR pertinentes, los prompts de SDD y los archivos `spec.md`, `plan.md` y `tasks.md` del caso de uso.
2. **Delimitar el trabajo:** indicar las tareas concretas, sus dependencias, los archivos permitidos, los criterios de aceptación y las restricciones de arquitectura. Se evitó solicitar la implementación de todo el sistema mediante un único prompt.
3. **Implementar:** permitir que el agente desarrollara las tareas autorizadas, reutilizando los componentes existentes y manteniendo la separación entre dominio, aplicación e infraestructura.
4. **Comprobar y reportar:** solicitar verificaciones de comportamiento y dependencias, así como un reporte de archivos modificados, resultados, decisiones y pendientes. Cuando se detectaban inconsistencias, se preparaba un nuevo prompt de corrección antes de avanzar.
5. **Revisar:** analizar los reportes con apoyo de ChatGPT y realizar comprobaciones directas de código o ejecución cuando correspondía. La revisión de reportes no sustituyó en todos los casos una inspección exhaustiva del código; esta fue una limitación del proceso.
6. **Versionar:** realizar normalmente los `git add`, `git commit` y `git push` de forma manual, utilizando mensajes que identificaran el caso de uso y la tarea. Los avances se conservaron en ramas por caso de uso para su integración posterior.

Se utilizaron sesiones nuevas o bloques pequeños de tareas relacionadas para mantener un contexto manejable. El agente no tenía autorización habitual para realizar commits, publicar cambios ni decidir unilateralmente modificaciones de alcance.

## 3. Elaboración y revisión de documentos

La IA apoyó la preparación de borradores de documentación y artefactos SDD. Estos borradores se revisaron frente a los requisitos, las reglas de negocio y la arquitectura acordada; las aclaraciones y decisiones relevantes fueron responsabilidad de los integrantes del equipo.

Cuando durante la revisión se identificaban cambios puntuales —correcciones de redacción, nombres, referencias, rutas, reglas o precisiones de un escenario—, se realizaban directamente sobre los archivos Markdown, de forma manual o, como lo denominamos durante el desarrollo, **«a pedal»**. No se solicitaba al agente regenerar documentos completos por cada ajuste menor. Esto ayudó a mantener el control de las modificaciones y a evitar consumo innecesario de tokens.

## 4. Adaptaciones al procedimiento SDD

El procedimiento de referencia está definido en `AGENTS.md` y en `prompts/`. Durante la implementación se introdujeron algunas adaptaciones por las restricciones de tiempo, el consumo de tokens y la necesidad de coordinar el desarrollo entre dos integrantes.

| Procedimiento de referencia | Adaptación aplicada y justificación |
|---|---|
| Una fase o tarea por sesión. | Se agruparon tareas pequeñas o relacionadas en una misma sesión, conservando sus identificadores, dependencias y criterios. En CU-10 también se prepararon conjuntamente los tres documentos SDD como propuesta para revisión. |
| Un commit y seguimiento por tarea. | Se mantuvieron commits individuales cuando era posible; las tareas que modificaban un mismo archivo se agruparon para evitar separar artificialmente sus cambios. La actualización de `tasks.md` se registró en algunos casos mediante un commit adicional. |
| Pull requests pequeños por tarea. | Se trabajó con una rama y un PR por caso de uso, acumulando commits de las tareas correspondientes y publicando por bloques. Esto simplificó la integración, aunque aumentó el alcance de la revisión final. |
| Orden de implementación según las dependencias. | Algunas tareas independientes se adelantaron cuando faltaban componentes de otro caso de uso. Se coordinaron ajustes de contratos compartidos entre ambos desarrolladores para evitar duplicaciones. |
| Formalización de nuevas decisiones antes de implementar. | Algunas precisiones técnicas de implementación se registraron en `plan.md` en lugar de crear ADR adicionales. Esto no elimina la necesidad de formalizar cambios arquitectónicos relevantes ni de mantener sincronizadas las vistas. |
| Revisión detallada después de cada tarea. | En algunos bloques se revisaron conjuntamente los reportes y las comprobaciones del agente. Esta simplificación permitió avanzar, pero dejó parte de la revisión directa y de la integración para etapas posteriores. |

## 5. Excepción final: implementación y versionamiento del CU-10

En la etapa más reciente del CU-10 (Pagar reserva), debido a la cercanía de la entrega, se adoptó temporalmente una estrategia diferente al flujo habitual. Se autorizó a Codex a implementar todas las tareas pendientes que fueran viables en una misma sesión, sin detenerse después de cada tarea. También se contó con la autorización de Alan para ajustar los contratos compartidos de reservas que bloqueaban la integración de pagos.

Una vez obtenido y revisado el reporte de implementación, se autorizó expresamente a Codex a ejecutar `git add` y `git commit`. Antes de registrar los cambios, se solicitó una revisión del estado de la rama, de los archivos modificados y nuevos, de la regla de dependencia y de las comprobaciones locales. El agente realizó nueve commits agrupados por responsabilidad. Esta fue una excepción puntual a la regla de `AGENTS.md` que reserva los commits a los desarrolladores. El `git push` y la decisión de fusionar con `main` permanecieron bajo control humano.

El agente distinguió el código implementado de las tareas completamente verificadas: al finalizar ese bloque quedaron 16 de las 23 tareas de CU-10 marcadas como completadas, con pruebas de persistencia, concurrencia e integración todavía pendientes. No se presentó la implementación de los simuladores de pago como una integración real con los proveedores ni se dieron por superadas pruebas que no se habían ejecutado.

## 6. Control, limitaciones y responsabilidad

- Se mantuvieron los requisitos del sistema y los ADR como referencia, especialmente Clean Architecture y la regla de dependencia QA-13.
- Se solicitaron comprobaciones locales y se diferenciaron las verificaciones aisladas con dobles de las pruebas integradas con PostgreSQL y otros casos de uso.
- Se evitó incluir credenciales, archivos `.env` privados o datos de pago reales en prompts y commits. Las pasarelas desarrolladas para CU-10 operaron en simulación.
- Las estimaciones, los reportes y las respuestas de IA no se asumieron automáticamente como evidencia de cumplimiento. Las tareas o escenarios no verificados debían permanecer pendientes.
- Las adaptaciones descritas deben tenerse en cuenta en la retrospectiva de la Iteración 02, especialmente la trazabilidad entre tareas, sub-issues, commits y pruebas, así como la revisión de los cambios compartidos.

La IA fue una herramienta de apoyo para acelerar el trabajo, no un sustituto de las decisiones del equipo. Los integrantes conservan la responsabilidad sobre el código entregado, la documentación, las decisiones técnicas y la capacidad de explicar y sustentar el funcionamiento del sistema.

## 7. Referencias internas

- [`AGENTS.md`](../AGENTS.md): reglas de trabajo con agentes y restricciones arquitectónicas.
- [`prompts/`](../prompts/): instrucciones de las fases SDD.
- [`arquitectura.md`](arquitectura.md) y [`adr/`](adr/): decisiones y restricciones arquitectónicas.
- [`equipo/normas.md`](equipo/normas.md): normas de revisión y coordinación del equipo.
- [`specs/010-pagar-reserva/`](../specs/010-pagar-reserva/): ejemplo de implementación, trazabilidad y evidencias del CU-10.
