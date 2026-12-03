# ADR-003: Tecnología de frontend para las dos interfaces web — HTML + CSS + JavaScript

## Estado
Aceptado

## Contexto
El sistema de boletería para eventos culturales de la Universidad de Caldas requiere dos interfaces web funcionales (una para el organizador y otra para el comprador) conectadas al mismo núcleo de negocio, permitiendo recorrer el flujo de compra en menos de 3 minutos y mantener el aislamiento frente a frameworks externos (**OB-02**, **RT-01**, **RT-05**, **RT-07**, **QA-09**). Asimismo, el desarrollo se realiza en un equipo de dos integrantes bajo un enfoque guiado por especificaciones (SDD) con asistencia de un agente de IA y revisión humana de cada cambio (**RT-08**, **RT-09**).

Esta decisión atiende la preocupación arquitectónica **AC-03** y la restricción **RT-07**, justificando la elección tecnológica frente a los drivers del sistema y no únicamente por familiaridad previa.

## Alternativas consideradas

### 1. HTML + CSS + JavaScript estándar (sin framework frontend)
- **Descripción:** Construcción de las interfaces web de organizador y comprador mediante páginas/vistas HTML semánticas, estilos con CSS y comportamiento interactivo con JavaScript vanilla consumiendo los servicios expuestos por el backend.
- **Ventajas:** Evita introducir un framework o bundler complejo en el cliente, reduce la sobrecarga de configuración y dependencias externas, facilita el desarrollo rápido de las dos interfaces web (**RT-05**) para un equipo de dos personas y mantiene una separación clara entre la presentación web y el núcleo del sistema (**RT-01**, **RT-07**), favoreciendo un recorrido de compra ágil (**QA-09**).
- **Desventajas:** A medida que crecen los flujos interactivos y las vistas (cartelera, reserva con temporizador/estado, selección de tarifa, pago y administración), organizar el estado y los componentes en JavaScript puro requiere convención y orden explícito por parte del equipo y del agente de IA (**RT-08**).

### 2. React
- **Descripción:** Desarrollo de las interfaces web mediante componentes en React con herramientas de compilación/empaquetado y manejo de estado en el cliente.
- **Ventajas:** Ofrece un modelo de componentes reutilizables y un ecosistema amplio para interfaces interactivas complejas.
- **Desventajas:** Añade configuración de build, dependencias adicionales y una capa de abstracción de cliente más pesada de lo necesario para dos interfaces web enfocadas en los flujos del sistema, aumentando el tiempo de setup y revisión en un equipo de dos integrantes bajo restricciones de tiempo y SDD (**RT-08**, **RT-09**).

### 3. Vue.js
- **Descripción:** Framework progresivo para interfaces web basado en componentes reactivos y plantillas.
- **Ventajas:** Curva de aprendizaje accesible y buena reactividad para vistas dinámicas.
- **Desventajas:** Introduce dependencias y convenciones adicionales de framework en la capa de presentación sin aportar una ventaja decisiva frente a los drivers de aislamiento, agilidad de compra y simplicidad operativa del proyecto (**RT-01**, **RT-07**, **QA-09**).

## Decisión
Se selecciona **HTML + CSS + JavaScript** sin framework frontend para implementar las dos interfaces web (administrador y comprador) sobre el mismo núcleo del sistema (**AC-03**, **RT-05**, **RT-07**, **QA-09**).

## Consecuencias

### Consecuencias positivas
- **Simplicidad y rapidez de implementación (**RT-05**, **RT-07**, **QA-09**):** Permite levantar de forma directa las vistas de gestión de eventos/localidades/publicación para el organizador y de consulta/reserva/tarifa/pago para el comprador sin frenar el avance con configuraciones de frameworks frontend.
- **Desacoplamiento del núcleo (**RT-01**):** La capa web actúa estrictamente como interfaz de usuario sobre los endpoints del backend, sin filtrar lógica de negocio ni reglas de dominio al navegador.
- **Facilidad para revisar con SDD (**RT-08**, **RT-09**):** Los cambios generados por el agente de IA en HTML, CSS y JS son directos de leer y auditar en cada pull request.

### Consecuencias negativas (costos aceptados)
- **Mayor organización manual del JS y las vistas:** Sin un framework de componentes, el equipo debe mantener una estructura ordenada de archivos y funciones para evitar duplicación de código entre vistas o flujos.
- **Actualización manual del DOM y estados de flujo:** Estados como reserva vigente/vencida, reintento o bloqueo por pago pendiente o elección de tarifa ante SIA sin respuesta deben reflejarse con claridad en la interfaz sin depender de un sistema reactivo automático.

## Riesgos
- **Duplicación de lógica o validaciones de negocio en JavaScript:** Podrían replicarse reglas como el tope de boletas, descuentos o vigencia de reserva en el frontend en lugar de dejar la autoridad en el núcleo. *Mitigación:* Mantener las reglas de negocio y validaciones autoritativas en el núcleo y usar el frontend únicamente para captura de datos, presentación y feedback visual (**RT-01**, **RT-08**).