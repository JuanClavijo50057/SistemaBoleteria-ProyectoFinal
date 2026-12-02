# Roles del equipo
Sistema de Boletería — Eventos Culturales (Universidad de Caldas)
Modelo de referencia: TSPi (equipo de 2 integrantes)

## 1. Integrantes
- **Juan Felipe Clavijo**
- **Alan Nayib Soto**

## 2. Asignación actual (Semana 0 e Iteración 1)
En un equipo de menos de 5 integrantes, todos asumen trabajo técnico de desarrollo y se distribuyen los cinco roles de gestión de TSPi, dejando explícita la asignación adicional del rol de **Gerente de soporte**.

| Rol TSPi | Responsable | Observación |
| :--- | :--- | :--- |
| **Líder de equipo** | Juan Felipe Clavijo / Alan Nayib Soto | Coordinación compartida; interlocución ante el docente y actas de ceremonias |
| **Gerente de desarrollo** | Alan Nayib Soto | Estrategia técnica, arquitectura, visión, drivers, ADR y vistas |
| **Gerente de planeación** | Juan Felipe Clavijo | Administración de GitHub Projects, backlog, estimaciones y capacidad |
| **Gerente de calidad y proceso** | Alan Nayib Soto | Estándares de código, lista de verificación de PR, validacion.md y retrospectivas |
| **Gerente de soporte** | Juan Felipe Clavijo | Rol adicional obligatorio: repositorio, ramas, permisos, README, configuración y datos demo |

## 3. Responsabilidades y tareas iniciales por rol

### Líder de equipo (Juan Felipe Clavijo y Alan Nayib Soto)
- **Responsabilidades:** Mantener al equipo enfocado en los objetivos, convocar y dirigir las ceremonias (planeación, seguimiento diario y revisión), registrar las actas en `docs/ceremonias/` y actuar como interlocutores ante el docente.
- **Tarea inicial:** Acordar canales, horarios de reunión y formalizar `docs/equipo/normas.md` y `docs/equipo/roles.md`.

### Gerente de desarrollo (Alan Nayib Soto)
- **Responsabilidades:** Liderar la estrategia técnica y la arquitectura; custodiar `vision.md`, `drivers.md`, los ADR, las vistas en `docs/vistas/` y `arquitectura.md`; revisar y aprobar cada `plan.md` frente a la arquitectura; resolver dudas técnicas y velar por el cumplimiento de la regla de dependencia.
- **Tarea inicial:** Revisar los requisitos y reglas de negocio del caso, apoyar la definición de visión/drivers y estructurar los ADR iniciales y vistas lógica y de desarrollo.

### Gerente de planeación (Juan Felipe Clavijo)
- **Responsabilidades:** Configurar y administrar el tablero en GitHub Projects; cargar el backlog priorizado con la matriz de priorización; calcular la capacidad realista por iteración; desglosar los ítems en sub-issues de máximo 4 horas y comparar lo planeado frente a lo real en cada revisión.
- **Tarea inicial:** Configurar campos y vistas del Project y preparar el acta de planeación de la iteración 1 (`docs/ceremonias/iteracion-01/planeacion.md`).

### Gerente de calidad y proceso (Alan Nayib Soto)
- **Responsabilidades:** Definir los estándares de desarrollo y la lista de verificación para revisión de código; verificar que ningún Pull Request se integre sin revisión ni rompa la regla de dependencia; revisar cada `validacion.md` y moderar las retrospectivas.
- **Tarea inicial:** Establecer los criterios de revisión de calidad y trazabilidad SDD (IDs consistentes entre `drivers.md`, `specs/`, issues y commits).

### Gerente de soporte (Juan Felipe Clavijo — asignación adicional)
- **Responsabilidades:** Administrar el repositorio único en GitHub, ramas y permisos de acceso (integrantes y docente); mantener actualizado `README.md`, la configuración de adaptadores por variables de entorno/archivos y el script de datos de demostración.
- **Tarea inicial:** Inicializar el repositorio con estructura base (`docs/`, `specs/`, `src/`), configurar permisos y mantener la guía de arranque en `README.md`.

## 4. Participación técnica en el desarrollo
- **Ambos integrantes desarrollan código desde la Iteración 1**, repartiendo los casos de uso y sus sub-issues (dominio, puertos, casos de uso, adaptadores e interfaz web) de forma equilibrada.
- Todo aporte queda respaldado por commits individuales vinculados a su tarea (`T-NN`) y Pull Requests revisados por el compañero (`Closes #n`), asegurando dominio total del código para la sustentación individual.

## 5. Plan de rotación de roles
- **Fecha prevista de rotación:** Inicio de la **Iteración 2** (tras la revisión y retrospectiva de la Iteración 1).
- **Cambio acordado:** Intercambio de los roles técnicos y de gestión (Juan Felipe Clavijo asume Gerencia de desarrollo y Calidad/proceso; Alan Nayib Soto asume Gerencia de planeación y Soporte) para que ambos practiquen las distintas responsabilidades durante el proyecto.

## 6. Historial de rotaciones
| Fecha | Iteración | Cambio realizado | Motivo |
| :--- | :--- | :--- | :--- |
| 01/12/2026 | Semana 0 / Iteración 1 | Asignación inicial de roles | Conformación del equipo y arranque del proyecto |