# ADR-009: Configuración y composición de adaptadores — Variables de entorno y punto único de composición

## Estado
Aceptado

## Contexto
El sistema de boletería para eventos culturales de la Universidad de Caldas requiere que la selección de pasarelas de pago, servicio de mensajería y demás adaptadores externos pueda cambiarse únicamente mediante configuración, sin modificar ningún archivo del núcleo ni recompilar o editar la lógica de negocio (**OB-04**, **RT-01**, **RT-02**, **QA-02**, **QA-03**). Asimismo, tanto el backend en FastAPI (con las dos interfaces web de organizador y comprador) como las pruebas automáticas (con reloj controlable, SIA simulado o adaptadores de prueba) necesitan ensamblar los casos de uso con sus adaptadores correspondientes de forma centralizada y verificable en cada pull request (**RT-04**, **RT-05**, **RT-08**, **QA-13**).

Esta decisión aborda la preocupación arquitectónica **AC-08** y la restricción **RT-02**, definiendo el formato de configuración y el punto donde se arman e inyectan los adaptadores.

## Alternativas consideradas

### 1. Variables de entorno (`.env` / entorno del proceso) + Composition Root centralizado fuera del núcleo
- **Descripción:** Definir los selectores de proveedor y credenciales/parámetros externos (base de datos Supabase, pasarela activa entre Mercado Pago Colombia y Wompi, canal de mensajería entre correo gratuito SMTP y simulador, modo de reloj y SIA simulado) mediante **variables de entorno**, leídas únicamente en un módulo de composición ubicado en la capa externa (`config` / `composition` / arranque de FastAPI), donde se instancian los adaptadores concretos y se inyectan a los casos de uso.
- **Ventajas:** Permite cambiar entre Mercado Pago Colombia y Wompi (**QA-02**) o entre mensajería real y simulada (**QA-03**) sin tocar el código del núcleo (**RT-01**, **RT-02**), evita exponer credenciales o llaves en el repositorio (usando `.env.example` versionado y `.env` ignorado), facilita configurar entornos distintos para ejecución y pruebas (reloj del sistema vs. reloj controlable) y se integra de forma natural con FastAPI.
- **Desventajas:** Las variables de entorno son cadenas planas que requieren validación y mapeo explícito al arrancar la aplicación para detectar errores de configuración a tiempo.

### 2. Archivos de configuración estructurados (JSON / YAML) como fuente principal
- **Descripción:** Almacenar la selección de adaptadores y parámetros de conexión en archivos `config.json` o `config.yaml` leídos al iniciar el sistema.
- **Ventajas:** Permite estructuras anidadas legibles para múltiples parámetros por proveedor.
- **Desventajas:** Aumenta el riesgo de versionar por error secretos o credenciales de pasarelas, correo o Supabase en Git, y requiere mantener múltiples archivos por entorno (desarrollo, pruebas, demostración) cuando las variables de entorno resuelven el cambio de adaptador de manera directa.

### 3. Instanciación directa de adaptadores dentro de cada caso de uso o endpoint
- **Descripción:** Permitir que cada caso de uso o ruta de FastAPI lea variables de entorno o cree directamente instancias de repositorios, pasarelas o mensajería según condicionales internos.
- **Ventajas:** Elimina la necesidad de un módulo central de ensamblaje de dependencias.
- **Desventajas:** Viola la regla de dependencia de Clean Architecture (**RT-01**, **QA-13**), dispersa la lectura de configuración por todo el sistema y obliga a modificar múltiples archivos al cambiar o agregar adaptadores, incumpliendo **RT-02**, **QA-02** y **QA-03**.

## Decisión
Se adopta el uso de **variables de entorno** como formato de configuración externa (documentadas en `.env.example`) y un **punto único de composición (*Composition Root*) ubicado fuera del núcleo**, encargado de validar la configuración, instanciar los adaptadores concretos (Supabase, Mercado Pago Colombia o Wompi, correo SMTP gratuito o simulado, SIA simulado y reloj del sistema o controlable) e inyectarlos hacia los casos de uso y rutas de FastAPI (**AC-08**, **OB-04**, **RT-01**, **RT-02**, **QA-02**, **QA-03**).

## Consecuencias

### Consecuencias positivas
- **Cambio de adaptadores sin tocar el núcleo (**OB-04**, **RT-02**, **QA-02**, **QA-03**):** Alternar entre Mercado Pago Colombia y Wompi, o cambiar el adaptador de mensajería y reloj, requiere únicamente ajustar variables de entorno y reiniciar/levantar la instancia.
- **Seguridad y limpieza en el repositorio:** Las credenciales de Supabase, pasarelas y correo quedan fuera del control de versiones, manteniendo `.env.example` como guía clara para el equipo.
- **Ensamblaje claro para pruebas y FastAPI (**RT-04**, **RT-08**):** Facilita construir contenedores o fábricas de dependencias tanto para la aplicación web como para suites de prueba con reloj controlable y adaptadores simulados.

### Consecuencias negativas (costos aceptados)
- **Validación explícita al arranque:** El punto de composición debe validar que los valores de las variables de entorno correspondan a adaptadores soportados y cuenten con sus parámetros requeridos.
- **Centralización de imports de adaptadores:** El archivo de composición concentra las referencias a todos los adaptadores externos, por lo que debe mantenerse estrictamente fuera de `domain` y `application`.

## Riesgos
- **Variables de entorno mal configuradas o ausentes en ejecución:** Un nombre de adaptador inválido o una credencial faltante podría provocar fallos tardíos durante una compra o notificación. *Mitigación:* Validar todas las variables requeridas al iniciar la aplicación en el punto de composición y fallar de inmediato con un mensaje claro.
- **Lectura directa de `os.environ` dentro del dominio o casos de uso:** El agente de IA o un desarrollador podría leer variables de entorno directamente dentro del núcleo. *Mitigación:* Prohibir accesos a entorno en `domain` y `application` y verificarlo en cada pull request (**RT-01**, **QA-13**).