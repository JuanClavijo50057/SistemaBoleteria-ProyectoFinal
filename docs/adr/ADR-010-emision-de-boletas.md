# ADR-010: Emisión de boletas — Código aleatorio no consecutivo y generación de QR detrás de puertos

## Estado
Aceptado

## Contexto
El sistema de boletería para eventos culturales de la Universidad de Caldas debe emitir boletas al confirmarse un pago aprobado sobre una reserva vigente, asignando a cada boleta un **código único aleatorio (no consecutivo)** y su **código/imagen QR** para evitar suposiciones o falsificaciones por secuencia numérica, manteniendo al mismo tiempo el núcleo aislado de librerías o detalles de generación de códigos y QR mediante puertos y adaptadores (**RN-05**, **RT-01**, **RT-07**, **QA-10**, **AC-09**, **CU-12**). Además, la implementación debe ser gratuita, sencilla de mantener para un equipo de dos personas trabajando con SDD y verificable en cada pull request (**RT-07**, **RT-08**, **QA-13**).

Esta decisión atiende la preocupación arquitectónica **AC-09** y el caso de uso primario **CU-12**, asegurando que la emisión de boletas se mantenga desacoplada y sin costos recurrentes.

## Alternativas consideradas

### 1. Generación de código aleatorio criptográfico + generación local gratuita de QR detrás de un puerto
- **Descripción:** Definir un puerto de emisión/generación de identificador y QR en el núcleo, implementado en la capa de adaptadores mediante un generador de código aleatorio no predecible/no consecutivo (por ejemplo, UUIDv4 o token aleatorio seguro) y una librería gratuita y ligera de generación de QR en el backend (como `qrcode` en Python) sin depender de APIs externas de pago.
- **Ventajas:** Cumple **RN-05** y **QA-10** (códigos no consecutivos ni secuenciales y QR asociado a cada boleta), es completamente gratuito y de fácil implementación para un equipo de dos integrantes bajo SDD (**RT-07**, **RT-08**), no requiere servicios externos en internet para dibujar el QR y mantiene la generación técnica fuera del dominio y los casos de uso (**RT-01**, **AC-09**).
- **Desventajas:** Exige validar unicidad frente a colisiones teóricas en la persistencia y encapsular el formato del contenido codificado en el QR (por ejemplo, el código único de la boleta) en el adaptador.

### 2. Códigos secuenciales o correlativos (ej. `1, 2, 3...` o `BOL-0001`) con o sin QR
- **Descripción:** Generar identificadores consecutivos o incrementales por boleta o evento.
- **Ventajas:** Es muy sencillo de leer y depurar visualmente.
- **Desventajas:** Permite inferir o adivinar códigos de otras boletas y el volumen de ventas, incumpliendo **RN-05** y **QA-10**.

### 3. Servicio o API externa de terceros para generar códigos QR
- **Descripción:** Delegar la creación de la imagen o payload del QR a un servicio web o API externa de terceros.
- **Ventajas:** Evita instalar o invocar una librería local de generación de QR en el servidor.
- **Desventajas:** Añade latencia de red, dependencia de disponibilidad externa y posibles límites o costos en planes de terceros, lo que va en contra de una solución gratuita, ágil y desacoplada (**RT-07**, **QA-09**).

## Decisión
Se adopta la generación de **códigos únicos aleatorios no consecutivos** y la **generación local gratuita de QR** detrás de un puerto en el núcleo, implementados en un adaptador de la capa externa sin acoplar el dominio ni los casos de uso a librerías de QR o generadores de identificadores (**AC-09**, **RN-05**, **RT-01**, **RT-07**, **QA-10**, **CU-12**).

## Consecuencias

### Consecuencias positivas
- **No previsibilidad de códigos (**RN-05**, **QA-10**):** Al usar aleatoriedad no secuencial, los códigos de boletas emitidas no siguen un orden correlativo ni revelan numeración consecutiva.
- **Gratuidad y facilidad de implementación (**RT-07**, **RT-08**):** Utilizar una librería gratuita local para el QR y generadores estándar de aleatoriedad evita costos externos y acelera la implementación y las pruebas con SDD.
- **Aislamiento arquitectónico (**RT-01**, **AC-09**):** El núcleo define qué requiere al emitir una boleta y los detalles de formato/imagen QR quedan encapsulados en el adaptador.

### Consecuencias negativas (costos aceptados)
- **Códigos menos legibles a simple vista que un correlativo:** Los identificadores aleatorios son más largos o menos amigables para lectura manual que un número secuencial.
- **Validación de unicidad en persistencia:** Aunque la probabilidad de colisión en identificadores aleatorios robustos es bajísima, el repositorio relacional debe garantizar unicidad en el código de cada boleta.

## Riesgos
- **Colisión accidental de código o fallo al generar el QR durante la emisión (**CU-12**):** Una colisión de código o un error en el adaptador de QR podría interrumpir la emisión tras un pago aprobado. *Mitigación:* Aplicar restricción de unicidad en la base de datos con reintento controlado de generación si ocurriera colisión y probar la emisión en **CU-12** y **QA-10** (**RT-03**, **RT-08**).