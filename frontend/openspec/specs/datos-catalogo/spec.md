# datos-catalogo Specification

## Purpose
El catálogo y las fichas reflejan lo que hay en la base en ese momento, y el cliente sabe qué ocurre cuando no pueden cargarse.

## Requirements

### Requirement: Datos desde la API
El sitio SHALL obtener el catálogo de `GET /products` y la ficha de `GET /products/{sku}` en la URL configurada, y SHALL validar cada respuesta antes de mostrarla.

#### Scenario: Precio editado en la base
- **WHEN** cambia el precio de una tela y el cliente recarga la página
- **THEN** ve el precio nuevo

#### Scenario: Respuesta con otra forma
- **WHEN** la API responde sin un campo obligatorio
- **THEN** el sitio muestra el estado de error en lugar de datos incompletos

### Requirement: Esqueletos de carga
Mientras llegan el catálogo o una ficha, el sitio SHALL mostrar un esqueleto con la disposición de la vista final, sin textos de carga visibles.

#### Scenario: Respuesta lenta
- **WHEN** la API tarda en responder
- **THEN** el cliente ve bloques en el lugar del título, la muestra y sus colores, que el contenido ocupa al llegar

### Requirement: Catálogo no disponible
Si el catálogo no puede obtenerse, el sitio SHALL explicarlo en español y ofrecer reintentar sin recargar la página.

#### Scenario: API caída
- **WHEN** la API no responde en 10 segundos o responde con error
- **THEN** el cliente ve el mensaje y el botón «Reintentar»

#### Scenario: Reintento con éxito
- **WHEN** pulsa «Reintentar» y la API ya responde
- **THEN** aparece el catálogo

#### Scenario: Sin telas a la venta
- **WHEN** la API devuelve una lista vacía
- **THEN** el cliente ve que todavía no hay telas a la venta

### Requirement: Ficha no disponible
La ficha SHALL mostrar el mensaje que envía la API cuando no puede abrirse, sin cerrar el catálogo.

#### Scenario: Tela retirada
- **WHEN** el cliente abre una tela que ya no está a la venta
- **THEN** la ficha dice que esa tela no existe o no está a la venta y permite cerrarla

#### Scenario: Fallo pasajero
- **WHEN** la API responde 503 al abrir una ficha
- **THEN** la ficha muestra su mensaje y el botón «Reintentar»

### Requirement: Datos que cambian con la vista abierta
Si una actualización retira la tela o el color que el cliente está viendo, el sitio SHALL pasar a uno disponible sin fallar.

#### Scenario: Color retirado en la portada
- **WHEN** el color elegido deja de venir en una actualización
- **THEN** la muestra pasa a otro color de la misma tela o a otra tela destacada
