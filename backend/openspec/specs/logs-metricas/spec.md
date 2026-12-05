# logs-metricas Specification

## Purpose
Hacer que los logs de la API se puedan seguir por petición y que CloudWatch reciba métricas propias del asistente sin una llamada extra a su API.

## Requirements

### Requirement: Identificador por petición
Cada petición HTTP SHALL recibir un identificador único que aparece en todas las líneas de log escritas mientras se atiende, también las del agente dentro de una respuesta en streaming, y que se devuelve al cliente en la cabecera `X-Request-Id`.

#### Scenario: Dos peticiones a la vez
- **WHEN** llegan dos peticiones `POST /chat` en paralelo
- **THEN** las líneas de log de cada una llevan su propio `request_id` y ninguna lleva el de la otra

#### Scenario: Cabecera de respuesta
- **WHEN** el cliente llama a cualquier ruta
- **THEN** la respuesta trae `X-Request-Id` con el mismo valor que el log de esa petición

### Requirement: Logs JSON
Con `LOG_FORMAT=json` (valor por defecto) cada línea de log SHALL ser un objeto JSON con hora, nivel, nombre del logger, mensaje y `request_id` cuando existe. Con `LOG_FORMAT=text` SHALL mantenerse el formato legible actual. Ninguna línea SHALL incluir el texto del cliente.

#### Scenario: Línea de acceso en JSON
- **WHEN** termina una petición `GET /health`
- **THEN** el log tiene una línea JSON con método, ruta, estado y duración, y el `request_id`

#### Scenario: Excepción
- **WHEN** se registra una excepción
- **THEN** la línea JSON incluye el tipo y la traza en un campo, sin romper el JSON

### Requirement: Métricas EMF por respuesta
Al terminar cada respuesta del chat, con o sin error, SHALL escribirse una línea JSON en formato embebido de CloudWatch con el espacio de nombres `Romantex/Asistente`, la dimensión `Intent` y las métricas `LatencyMs`, `FirstTextMs`, `InputTokens`, `OutputTokens`, `CostUsd` y `Errors`. Una métrica sin valor (costo desconocido, no hubo texto) SHALL omitirse en vez de escribirse como 0.

#### Scenario: Respuesta correcta
- **WHEN** termina una respuesta de intención `consulta`
- **THEN** la línea EMF tiene `Intent` igual a `consulta`, `Errors` 0 y las demás métricas medidas

#### Scenario: Respuesta fallida
- **WHEN** el agente falla
- **THEN** la línea EMF tiene `Errors` 1 y no incluye tokens ni costo que no se hayan medido

### Requirement: Traza de cada paso
Cada respuesta SHALL dejar en el log, con su `request_id`, una línea por paso del grafo con el nodo y los milisegundos transcurridos, la intención, las tools pedidas y el estado de cada resultado, y antes de cada llamada al modelo las tools ofrecidas y las rondas usadas. Un fallo SHALL registrar el último paso y el tipo de error. Ninguna línea SHALL incluir texto del cliente ni argumentos o contenidos de las tools.

#### Scenario: Respuesta con tools
- **WHEN** el modelo pide una tool y luego redacta
- **THEN** el log muestra en orden la clasificación, el pedido, el resultado y la redacción

#### Scenario: Fallo
- **WHEN** el agente falla
- **THEN** el log dice después de qué paso y con qué tipo de error
