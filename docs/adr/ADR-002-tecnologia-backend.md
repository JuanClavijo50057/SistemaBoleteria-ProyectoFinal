# ADR-002: Tecnología de backend — FastAPI

## Estado
Aceptado

## Contexto
El sistema de boletería para eventos culturales de la Universidad de Caldas requiere una tecnología de backend que permita implementar el núcleo (dominio y casos de uso) y exponer los servicios web que consumen las dos interfaces web (administrador y comprador) sobre el mismo núcleo, manteniendo el aislamiento frente a frameworks y proveedores externos (**RT-01**, **RT-05**, **RT-07**, **QA-09**). Asimismo, debe soportar operaciones concurrentes y transaccionales sin comprometer la integridad de los datos ni el flujo de compra en menos de 3 minutos (**OB-02**, **QA-01**, **QA-09**), y encajar con el desarrollo guiado por especificaciones (SDD) y un equipo de dos integrantes (**RT-08**, **RT-09**).

Esta decisión atiende la preocupación arquitectónica **AC-02** y la restricción **RT-07**, exigiendo justificar la elección tecnológica frente a los drivers del sistema y no únicamente por familiaridad previa.

## Alternativas consideradas

### 1. FastAPI (Python)
- **Descripción:** Framework web moderno y ligero en Python basado en tipado estático (type hints) y validación de datos, con soporte nativo para endpoints HTTP/JSON, inyección de dependencias y ejecución síncrona o asíncrona.
- **Ventajas:** Permite estructurar con claridad las capas de Clean Architecture (separando rutas/controladores HTTP en adaptadores de la lógica de casos de uso y entidades), facilita la inyección de puertos y adaptadores en el punto de composición, valida entradas con rapidez para un flujo de compra ágil (**QA-09**) y ofrece un desarrollo ágil para un equipo de dos personas trabajando con SDD (**RT-08**).
- **Desventajas:** Exige disciplina explícita del equipo y del agente de IA para que los modelos de validación/esquemas o dependencias de FastAPI no se filtren hacia las capas de dominio o casos de uso (**RT-01**, **QA-13**).

### 2. Django (con Django REST Framework)
- **Descripción:** Framework web integral ("baterías incluidas") en Python con ORM propio, autenticación integrada, panel administrativo y convenciones de proyecto marcadas.
- **Ventajas:** Reduce el tiempo de montaje inicial para vistas administrativas y endpoints REST, con un ecosistema maduro en Python.
- **Desventajas:** Su fuerte orientación hacia el ORM integrado y convenciones acopladas al framework tiende a empujar la lógica de negocio hacia modelos o vistas ligadas a Django, aumentando el riesgo de violar el aislamiento del núcleo (**RT-01**, **QA-13**) y añadiendo complejidad innecesaria para los requisitos del sistema.

### 3. Express.js (Node.js / TypeScript)
- **Descripción:** Framework minimalista para Node.js que permite construir APIs y servidores web sobre JavaScript/TypeScript con un ecosistema amplio de paquetes.
- **Ventajas:** Buena velocidad de respuesta en I/O y flexibilidad para definir rutas y middlewares.
- **Desventajas:** Su minimalismo obliga a armar y estandarizar más piezas de estructura, validación y organización de capas desde cero, lo que incrementa la carga de configuración y revisión en un equipo pequeño bajo restricciones de tiempo y SDD (**RT-08**, **RT-09**).

## Decisión
Se selecciona **FastAPI** como tecnología de backend para exponer las operaciones del sistema sobre el núcleo de Clean Architecture, restringiendo el uso de FastAPI exclusivamente a la capa de adaptadores web/HTTP y al punto de composición de dependencias (**AC-02**, **RT-01**, **RT-05**, **RT-07**).

## Consecuencias

### Consecuencias positivas
- **Frontera clara entre web y núcleo (**RT-01**, **RT-07**, **QA-13**):** Al tratar los routers y endpoints de FastAPI como adaptadores externos que invocan casos de uso, el dominio y los casos de uso permanecen libres de dependencias del framework.
- **Rapidez de implementación y flujo ágil (**OB-02**, **RT-08**, **QA-09**):** Facilita iterar rápido sobre los casos de uso de la Iteración 1 y mantener tiempos de respuesta bajos en el recorrido de compra.
- **Inyección explícita de puertos:** Permite instanciar y pasar los puertos y adaptadores configurados hacia los casos de uso sin acoplar la lógica de negocio al ciclo de vida HTTP.

### Consecuencias negativas (costos aceptados)
- **Separación de esquemas HTTP y modelos de núcleo:** Implica mantener esquemas de entrada/salida HTTP separados de las entidades y objetos de aplicación para no contaminar el núcleo con conceptos web.
- **Control manual de transacciones y concurrencia:** Al no depender de convenciones implícitas de un framework pesado, la coordinación transaccional y de bloqueo debe diseñarse explícitamente a través de los puertos y adaptadores de persistencia (**QA-01**, **RT-03**).

## Riesgos
- **Acoplamiento accidental de FastAPI dentro de casos de uso o dominio:** Se podrían importar objetos o utilidades del framework dentro de las capas internas del núcleo. *Mitigación:* Revisar las importaciones del núcleo en cada pull request y mantener los endpoints de FastAPI limitados a traducción de peticiones/respuestas e invocación de casos de uso (**RT-01**, **RT-08**, **QA-13**).