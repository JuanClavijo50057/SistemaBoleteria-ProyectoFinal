# ADR-007: Pasarelas, servicio de mensajería concretos y SIA simulado

## Estado
Aceptado

## Contexto
El sistema de boletería para eventos culturales de la Universidad de Caldas debe operar con al menos dos pasarelas de pago intercambiables mediante configuración sin modificar el núcleo (**OB-04**, **RT-01**, **RT-02**, **QA-02**), notificar y enviar las boletas emitidas al comprador por un canal de mensajería desacoplado que también pueda sustituirse por configuración (**QA-03**, **CU-13**) y consultar la condición de estudiante o egresado en el Sistema de Información Académica (SIA) para aplicar las tarifas diferenciales sin depender de acceso productivo al SIA institucional durante el desarrollo y demostraciones (**S-04**, **CU-09**).

Esta decisión concreta los proveedores y simuladores detrás de los puertos externos del sistema, cubriendo **OB-04**, **QA-02**, **QA-03**, **S-04** y **CU-13** dentro del esquema de desarrollo SDD y un equipo de dos personas (**RT-07**, **RT-08**).

## Alternativas consideradas

### 1. Pasarelas concretas: Mercado Pago Colombia y Wompi
- **Alternativa elegida — Mercado Pago Colombia + Wompi:** Ambas pasarelas cuentan con APIs REST documentadas para Colombia, entornos de prueba (sandbox) gratuitos y soporte para estados de pago y reembolsos requeridos por el modelo de integración. Implementar un adaptador para cada una detrás del mismo puerto demuestra el intercambio de proveedor por configuración sin tocar el núcleo (**OB-04**, **QA-02**).
- **Alternativa descartada — Pasarelas internacionales sin operación local directa o con cobro fijo de suscripción (ej. Stripe sin soporte directo en Colombia / PayU con trámites comerciales pesados):** Implican barreras de activación o costos fijos que no aportan ventajas frente a Mercado Pago Colombia y Wompi para el alcance académico del proyecto (**RT-07**, **RT-08**).

### 2. Servicio de mensajería concreto: Correo electrónico (SMTP) + adaptador simulado/local
- **Alternativa elegida — Canal de correo electrónico con modalidad gratuita mediante adaptador SMTP (intercambiable con adaptador simulado/en memoria):** El correo electrónico permite adjuntar o incluir el código único de la boleta, su imagen QR y el resumen de la compra hacia la dirección registrada del comprador (**CU-13**), sin costos de suscripción por mensaje y con una interfaz estándar que permite cambiar entre un proveedor SMTP real y un adaptador simulado mediante configuración (**QA-03**).
- **Alternativa descartada — Mensajería por WhatsApp Business API o SMS comercial:** Requieren aprobación de cuentas empresariales, plantillas verificadas y consumo de saldo por envío, lo que introduce fricción administrativa y dependencia externa innecesaria frente al correo electrónico.

### 3. Integración con SIA: Adaptador SIA simulado controlado por el equipo
- **Alternativa elegida — Adaptador SIA simulado detrás del puerto académico:** Implementa el puerto de consulta académica usando un repositorio/archivo de datos de prueba con registros de estudiantes activos, egresados, personas con doble vínculo (estudiante y egresado) y ciudadanos externos, además de permitir simular fallas o falta de respuesta (**S-04**, **CU-09**).
- **Alternativa descartada — Conexión directa a la base de datos o servicios reales del SIA institucional:** No es viable por restricciones de seguridad, privacidad de datos académicos y disponibilidad de infraestructura universitaria durante el proyecto (**S-04**).

## Decisión
Se seleccionan **Mercado Pago Colombia** y **Wompi** como los dos adaptadores concretos de pasarela de pago, el **correo electrónico vía SMTP** (junto con un adaptador simulado para entornos de prueba) como canal concreto de mensajería para **CU-13**, y un **adaptador de SIA simulado** con datos controlados de estudiantes y egresados para **CU-09**, todos instanciados exclusivamente fuera del núcleo mediante configuración (**OB-04**, **RT-01**, **RT-02**, **QA-02**, **QA-03**, **S-04**, **CU-13**).

## Consecuencias

### Consecuencias positivas
- **Cumplimiento demostrable de intercambiabilidad (**OB-04**, **QA-02**, **QA-03**):** Permite alternar entre Mercado Pago Colombia y Wompi (y entre SMTP y mensajería simulada) cambiando únicamente variables de configuración, sin editar archivos del dominio ni de los casos de uso.
- **Pruebas reproducibles y demostraciones sin fricción (**S-04**, **RT-08**):** Los entornos sandbox de las pasarelas y el SIA simulado permiten probar compras exitosas, rechazos, pagos pendientes, tarifas de estudiante/egresado y fallas de red de manera controlada.
- **Sin costos recurrentes de licencias o mensajería (**RT-07**):** Tanto los entornos de prueba de pasarelas como SMTP y el SIA simulado operan sin costos fijos para el equipo.

### Consecuencias negativas (costos aceptados)
- **Mantenimiento de dos adaptadores de pasarela:** Implica escribir y probar el mapeo de respuestas, estados y reembolsos tanto para Mercado Pago Colombia como para Wompi.
- **Diferencias entre entorno sandbox y comportamiento productivo:** Los tiempos y webhooks de prueba en sandbox pueden comportarse de forma distinta a producción, requiriendo pruebas controladas para confirmaciones tardías y fallas de mensajería.

## Riesgos
- **Fallo o indisponibilidad del servidor SMTP o sandbox durante la entrega de boletas (**CU-13**):** El envío de correo podría fallar tras emitirse las boletas. *Mitigación:* Desacoplar la emisión de boletas del envío del mensaje, registrar el estado de notificación y habilitar el reenvío posterior o el cambio por configuración al adaptador de mensajería simulada (**QA-03**, **CU-13**).
- **Divergencia de contrato entre adaptadores de Mercado Pago Colombia y Wompi:** Que uno de los adaptadores devuelva estados o errores no normalizados hacia el caso de uso. *Mitigación:* Validar ambos adaptadores contra el mismo contrato de puerto y pruebas de integración dedicadas (**QA-02**).