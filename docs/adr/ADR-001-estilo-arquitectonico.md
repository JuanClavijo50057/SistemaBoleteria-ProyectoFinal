# ADR-001: Estilo arquitectónico — Clean Architecture frente a Arquitectura Hexagonal

## Estado
Aceptado

## Contexto
El sistema de boletería para eventos culturales de la Universidad de Caldas debe aislar su núcleo (dominio y casos de uso) de frameworks, bases de datos y proveedores externos, permitiendo cambiar o integrar pasarelas de pago y servicios de mensajería únicamente mediante configuración sin modificar archivos del núcleo (**OB-04**, **RT-01**, **RT-02**, **QA-02**, **QA-03**). Además, debe ofrecer dos interfaces web conectadas al mismo núcleo (**RT-05**), persistir en una base de datos relacional (**RT-03**, **QA-01**), tratar el tiempo como un puerto con reloj del sistema y reloj controlable (**RT-04**, **QA-04**, **QA-05**) y facilitar la verificación en cada pull request de que ningún archivo del núcleo importe adaptadores o dependencias externas (**QA-13**, **RT-09**).

Esta decisión aborda las preocupaciones arquitectónicas **AC-01** y **AC-09**, apoya los casos de uso primarios (**CU-08**, **CU-09**, **CU-10**, **CU-11**, **CU-13**, **CU-15**, incluyendo el puerto hacia el SIA en **CU-09**) y cumple **RT-06** y **RT-08** en un equipo de dos integrantes trabajando con SDD y agente de IA.

## Alternativas consideradas

### 1. Clean Architecture
- **Descripción:** Organiza el código en capas concéntricas con regla de dependencia estricta hacia el interior: entidades y reglas de negocio en el centro, casos de uso y puertos/interfaces en la capa de aplicación, y adaptadores externos (web, repositorios relacionales, pasarelas de pago, SIA, mensajería, reloj, QR y códigos) en las capas exteriores conectadas mediante un punto de composición guiado por configuración.
- **Ventajas:** Separa explícitamente las entidades de negocio de la orquestación de casos de uso y de los detalles técnicos; facilita revisar en cada pull request el cumplimiento de la regla de dependencia (**QA-13**) y mapear cada `plan.md` de SDD (**RT-08**).
- **Desventajas:** Requiere más archivos, interfaces y mapeos entre capas o adaptadores que un diseño en capas tradicional, aumentando el esfuerzo inicial en un equipo de dos personas.

### 2. Arquitectura Hexagonal (Puertos y Adaptadores)
- **Descripción:** Agrupa el dominio y la aplicación como un núcleo central rodeado por puertos primarios y secundarios que comunican el interior con adaptadores externos (interfaz web, base de datos relacional, pasarelas, SIA, mensajería y reloj).
- **Ventajas:** Refleja de forma directa la relación entre el núcleo y los actores/sistemas externos, con menos divisiones internas dentro del núcleo.
- **Desventajas:** Al no separar estructuralmente dentro del núcleo las entidades del dominio de la coordinación de casos de uso, en flujos con varias reglas y estados (como reservas concurrentes en **CU-08**, pagos aprobado/rechazado/pendiente en **CU-10** o confirmaciones tardías en **CU-11**) la lógica de negocio y la orquestación pueden mezclarse con mayor facilidad.

## Decisión
Se adopta **Clean Architecture** como estilo arquitectónico del sistema, manteniendo el dominio y los casos de uso dentro del núcleo, definiendo allí los puertos/interfaces y ubicando fuera del núcleo todos los adaptadores y la composición por configuración (**AC-01**, **AC-09**, **RT-01**, **RT-02**, **RT-04**).

## Consecuencias

### Consecuencias positivas
- **Aislamiento y trazabilidad en revisiones (**RT-01**, **QA-13**):** La separación por capas hace explícito que ningún archivo del núcleo importe adaptadores, frameworks o librerías externas, facilitando la revisión de pull requests y el trabajo con el agente de IA (**RT-08**).
- **Cambio por configuración sin tocar el núcleo (**OB-04**, **RT-02**, **QA-02**, **QA-03**):** Al aislar pasarelas, mensajería, SIA, reloj y persistencia detrás de puertos e instanciarlos desde un punto de composición según configuración, se pueden agregar adaptadores y cambiar configuraciones sin editar el núcleo.
- **Mismo núcleo para ambas interfaces web (**RT-05**):** Las vistas web de organizador y comprador invocan los mismos casos de uso sin duplicar reglas de negocio.

### Consecuencias negativas (costos aceptados)
- **Mayor estructura y mapeo inicial:** Definir puertos, modelos/DTOs y adaptadores implica más archivos y código de enlace que una estructura más directa, lo que exige disciplina en un equipo de dos integrantes.
- **Supervisión constante ante el agente de IA (**RT-08**, **QA-13**):** El agente puede sugerir acoplamientos directos a frameworks o bases de datos dentro de casos de uso o entidades si no se revisa cada cambio antes del commit y en el pull request.

## Riesgos
- **Filtración de dependencias hacia el núcleo por rapidez de implementación:** Podría introducirse código de framework, base de datos o proveedores dentro de `domain` o `application`. *Mitigación:* Verificar la regla de dependencia en cada pull request y citar los puertos/adaptadores en cada `plan.md` antes de codificar.