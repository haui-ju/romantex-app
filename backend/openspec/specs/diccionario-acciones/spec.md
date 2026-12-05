# diccionario-acciones Specification

## Purpose

Limitar los botones que el agente puede ofrecer a un diccionario de acciones permitidas, validarlos en la API y entregarlos al cliente como parte del mensaje.

## Requirements

### Requirement: Diccionario de acciones permitidas
Las acciones SHALL definirse en `behavior-agent/actions.yaml`, cada una con un id único, el texto del botón, el mensaje que envía al pulsarlo y sus parámetros (nombre, tipo `number` o `text` y descripción). El diccionario SHALL incluir `recommend_fabric` y `convert_to_yards`.

#### Scenario: Acciones iniciales
- **WHEN** se carga el diccionario del repositorio
- **THEN** contiene `recommend_fabric` sin parámetros y `convert_to_yards` con el parámetro numérico `meters`

### Requirement: Petición de botones por el modelo
El modelo SHALL pedir botones solo con la tool `show_actions`, indicando ids y valores de parámetros. La tool SHALL describirle las acciones disponibles. El texto y el mensaje de cada botón SHALL salir del diccionario, no del modelo.

#### Scenario: Botón con parámetro
- **WHEN** el modelo pide `convert_to_yards` con `meters` igual a 50
- **THEN** el botón tiene la etiqueta «Convertir 50 m a yardas» y el mensaje «¿Cuántas yardas son 50 metros?»

### Requirement: Descarte de peticiones inválidas
La API SHALL descartar toda acción con un id que no esté en el diccionario, con parámetros faltantes o sobrantes, con un número que no sea mayor que 0 o con un texto vacío o de más de 160 caracteres. Las demás SHALL mantenerse, el descarte SHALL registrarse en el log y el modelo SHALL saber cuáles se descartaron.

#### Scenario: Id inventado
- **WHEN** el modelo pide `recommend_fabric` y `comprar_ahora`
- **THEN** solo se muestra el botón de `recommend_fabric` y `comprar_ahora` queda registrado como descartado

### Requirement: Entrega de los botones
Los botones aceptados SHALL enviarse en una sola parte `data-actions`, después del texto y antes de `finish-step`, sin repetidos y con un máximo de 3. Sin botones aceptados, o si la respuesta falla, SHALL no enviarse la parte.

#### Scenario: Respuesta con botones
- **WHEN** el modelo pide un botón válido y luego redacta
- **THEN** el flujo trae el texto, después `data-actions` y al final `finish`

#### Scenario: Todo descartado
- **WHEN** todas las acciones pedidas son inválidas
- **THEN** el flujo no trae `data-actions` y el texto llega igual

### Requirement: Acciones del frontend
Una acción SHALL poder definir `frontend_action` en lugar de `prompt`: el nombre de un método del frontend que se ejecuta con los parámetros de la acción. Cada acción SHALL tener exactamente uno de los dos. El diccionario SHALL incluir `show_detail` (acción del frontend `ver_detalle` con el parámetro de texto `sku`) y `compare_fabrics` (mensaje que pide comparar telas, con el parámetro de texto `fabrics`).

#### Scenario: Acción con método del frontend
- **WHEN** el modelo pide `show_detail` con `sku` igual a `CHN-PRE-RUBI`
- **THEN** el botón lleva la acción `ver_detalle` con el parámetro `sku` y ningún `prompt`

#### Scenario: Prompt y método a la vez
- **WHEN** una acción define `prompt` y `frontend_action`
- **THEN** el servidor no arranca y el mensaje nombra `actions.yaml` y la acción

#### Scenario: Ninguno de los dos
- **WHEN** una acción no define `prompt` ni `frontend_action`
- **THEN** el servidor no arranca y el mensaje nombra `actions.yaml` y la acción

### Requirement: Acción para hablar con un asesor
El diccionario SHALL incluir `contact_advisor`, con el texto «Hablar con un asesor» y el mensaje «Quiero hablar con un asesor», sin parámetros. Al pulsarse, el mensaje SHALL pasar de nuevo por el router y llegar al camino de contacto.

#### Scenario: Acción disponible
- **WHEN** se carga el diccionario del repositorio
- **THEN** contiene `contact_advisor` sin parámetros y con un `prompt`

#### Scenario: Ida y vuelta por el router
- **WHEN** se clasifica el mensaje de la acción `contact_advisor`
- **THEN** la intención es `contacto`
