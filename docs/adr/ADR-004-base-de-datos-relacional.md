# ADR-004: Motor de base de datos relacional — Supabase (PostgreSQL como DBaaS)

## Estado
Aceptado

## Contexto
El sistema de boletería para eventos culturales de la Universidad de Caldas debe persistir su información en una base de datos relacional que soporte transacciones y bloqueo para garantizar la integridad de cupos, reservas, pagos y boletas, evitando sobreventas ante accesos concurrentes (**OB-01**, **R-01**, **RT-03**, **QA-01**). Asimismo, la tecnología elegida debe justificarse frente a los drivers del sistema y no solo por familiaridad previa, y el núcleo del sistema debe mantenerse aislado de la base de datos mediante puertos y adaptadores (**RT-01**, **RT-07**).

Esta decisión atiende la preocupación arquitectónica **AC-04** y la restricción **RT-03**, donde el uso de una base de datos relacional viene impuesto como restricción no negociable del proyecto, mientras que la selección concreta del motor/servicio relacional se contrasta frente a alternativas relacionales.

## Alternativas consideradas

### Restricción de modelo de datos (no negociable por RT-03)
- **Bases de datos no relacionales (NoSQL documental, clave-valor o grafos):** Quedan descartadas de entrada para la persistencia principal del sistema por **RT-03**, que exige una base de datos relacional con soporte transaccional y de bloqueo para cupos, reservas, pagos y boletas.

### 1. Supabase (PostgreSQL gestionado como DBaaS)
- **Descripción:** Plataforma de base de datos como servicio (DBaaS) soportada sobre PostgreSQL relacional, con instancia gestionada en la nube y acceso SQL/transaccional estándar.
- **Ventajas:** Provee un motor relacional robusto (PostgreSQL) con soporte transaccional y mecanismos de bloqueo adecuados para **RT-03** y **QA-01**, evita que el equipo de dos integrantes invierta tiempo operativo en instalar y administrar un servidor desde cero durante el desarrollo con SDD (**RT-07**, **RT-08**), y se conecta a través del adaptador de repositorio sin acoplar el núcleo a Supabase (**RT-01**).
- **Desventajas:** Introduce dependencia de un servicio externo gestionado en la nube (conectividad de red, cuotas/límites del plan y latencia de red hacia la base de datos).

### 2. PostgreSQL autogestionado (instalación local o en contenedor)
- **Descripción:** Ejecución directa del motor relacional PostgreSQL en un entorno local o contenedor administrado por el equipo.
- **Ventajas:** Ofrece el mismo motor relacional sólido y control directo sobre la instancia y el entorno local sin depender de red externa.
- **Desventajas:** Añade carga de configuración, mantenimiento de entorno y posibles diferencias de configuración entre máquinas para un equipo de dos personas trabajando con SDD y tiempos acotados (**RT-07**, **RT-08**).

### 3. MySQL (gestionado o autogestionado)
- **Descripción:** Sistema de gestión de bases de datos relacional tradicional con soporte transaccional mediante motores como InnoDB.
- **Ventajas:** Es un motor relacional maduro y ampliamente conocido con soporte de transacciones y bloqueos.
- **Desventajas:** No aporta ventajas frente a PostgreSQL en soporte transaccional o aislamiento de arquitectura, y Supabase como DBaaS reduce la carga operativa de administración de la base de datos para el equipo (**RT-07**, **RT-08**).

## Decisión
En cumplimiento de **RT-03**, la persistencia relacional es obligatoria; dentro de las opciones relacionales, se selecciona **Supabase** (PostgreSQL como DBaaS) como motor de base de datos relacional del sistema, accedido exclusivamente a través de los adaptadores de repositorio definidos en la capa externa de Clean Architecture (**AC-04**, **RT-01**, **RT-03**, **RT-07**).

## Consecuencias

### Consecuencias positivas
- **Cumplimiento de RT-03 y soporte transaccional (**QA-01**, **OB-01**):** Cuenta con un motor relacional sólido para ejecutar transacciones y bloqueos orientados a evitar sobreventas y mantener consistencia en reservas, pagos y boletas.
- **Menor carga operativa para el equipo (**RT-07**, **RT-08**):** Al funcionar como DBaaS, reduce el tiempo dedicado a administrar infraestructura de base de datos, permitiendo concentrar el esfuerzo en el núcleo, los adaptadores y las especificaciones SDD.
- **Aislamiento de la plataforma (**RT-01**):** Encapsular el acceso a datos tras puertos e interfaces de repositorio evita que el dominio o los casos de uso dependan de Supabase o de un SDK específico.

### Consecuencias negativas (costos aceptados)
- **Dependencia de servicio externo y red:** La disponibilidad y el tiempo de respuesta de la base de datos dependen del servicio de Supabase y de la conexión de red durante las pruebas y demostraciones.
- **Límites del entorno gestionado:** Se deben respetar las restricciones de conexiones, recursos o pausas propias del servicio DBaaS utilizado.

## Riesgos
- **Filtración de detalles de Supabase o SQL/ORM hacia el núcleo:** Podrían colarse modelos de base de datos o llamadas específicas dentro de entidades o casos de uso. *Mitigación:* Mantener los adaptadores de repositorio en la capa externa y verificar la regla de dependencia en cada pull request (**RT-01**, **QA-13**).
- **Falta de conectividad o latencia en la base de datos durante demostraciones:** Podrían ocurrir fallos de red o demoras al consultar/bloquear registros. *Mitigación:* Verificar el estado del proyecto en Supabase antes de cada sesión de trabajo o demostración y mantener la configuración parametrizada (**RT-02**, **RT-07**).