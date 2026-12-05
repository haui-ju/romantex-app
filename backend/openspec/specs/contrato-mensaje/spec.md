# contrato-mensaje Specification

## Purpose
El backend es el dueño del formato del mensaje del asistente: una lista ordenada de partes tipadas y el flujo de eventos (UI Message Stream Protocol del AI SDK) que las entrega, para que el frontend las lea con `useChat` y el historial guarde el mismo formato.

## Requirements

### Requirement: Partes del mensaje como modelos validados
El backend SHALL definir con modelos Pydantic las partes de un mensaje del asistente: `text` y las partes `data-product_cards`, `data-comparison_table`, `data-actions`, `data-contact` y `data-status`. Cada parte SHALL tener `type` y `data` (`text` lleva `text`) y, salvo `text`, un `id` opcional. Los modelos SHALL rechazar claves desconocidas y campos que falten.

#### Scenario: Parte inválida
- **WHEN** se construye una parte con una clave desconocida o sin un campo obligatorio
- **THEN** el modelo la rechaza con un error de validación

#### Scenario: Botón con prompt o con URL
- **WHEN** se construye un botón de `data-actions`
- **THEN** exige `etiqueta` y exactamente uno de `prompt` o `url`

### Requirement: Claves del contrato
Las claves de los datos de cada parte SHALL ser las de `solucion.md` §6 (`items`, `botones`, `etiqueta`, `prompt`, `url`, `precio_metro`, `moneda`, `imagen_miniatura_url`, `imagen_url`…), y los `type` SHALL conservar el formato del AI SDK.

#### Scenario: Tarjetas de producto válidas
- **WHEN** se construye una parte `data-product_cards` con una lista de productos con `id`, `sku`, `nombre`, `color`, `precio_metro`, `moneda` y las dos URL de imagen
- **THEN** el modelo la acepta y se serializa con esas mismas claves

#### Scenario: Estado transitorio
- **WHEN** se serializa una parte `data-status`
- **THEN** lleva `"transient": true` y su dato es `{"etiqueta": "<texto>"}`

### Requirement: Eventos del flujo en el UI Message Stream Protocol
Cada evento del flujo SHALL ser una línea SSE `data: <json>` seguida de una línea en blanco, con el JSON en UTF-8 sin escapar acentos y con el `type` del protocolo. Los eventos SHALL ser: `start` (con `messageId`), `start-step`, `text-start`, `text-delta` (con `id` y `delta`), `text-end`, las partes `data-*`, `error` (con `errorText`), `finish-step` y `finish`, y el flujo SHALL cerrarse con `data: [DONE]`.

#### Scenario: Evento de texto
- **WHEN** se serializa un trozo de texto `¿Qué telas?`
- **THEN** la línea es `data: {"type":"text-delta","id":"<id>","delta":"¿Qué telas?"}` más una línea en blanco, con los acentos sin escapar

#### Scenario: Parte de datos en el flujo
- **WHEN** se serializa una parte `data-actions` como evento
- **THEN** el JSON lleva `type`, `id` y `data` con las claves del contrato

### Requirement: Cabecera del protocolo
La respuesta de `POST /chat` SHALL incluir la cabecera `x-vercel-ai-ui-message-stream: v1`.

#### Scenario: Cabecera presente
- **WHEN** se hace `POST /chat` con un mensaje válido
- **THEN** la respuesta lleva `x-vercel-ai-ui-message-stream: v1`

### Requirement: Botón con acción del frontend
El botón de `data-actions` SHALL admitir `accion`, con `nombre` y `parametros`, como alternativa a `prompt` y `url`. Cada botón SHALL tener exactamente uno de los tres. El nombre SHALL ser un identificador en minúsculas y los parámetros valores de texto o número.

#### Scenario: Botón con acción
- **WHEN** se serializa un botón con `accion` `ver_detalle` y `sku` `CHN-PRE-RUBI`
- **THEN** el JSON trae `accion.nombre` y `accion.parametros` y no trae `prompt` ni `url`

#### Scenario: Dos modos a la vez
- **WHEN** un botón trae `prompt` y `accion`
- **THEN** la validación falla
