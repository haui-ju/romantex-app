# Spec Delta

## Purpose
Contrato de la respuesta en streaming de `POST /chat` entre el backend y el frontend del asistente de ROMANTEX: eventos SSE del UI Message Stream Protocol del AI SDK v7 y esquema de las partes propias del mensaje.

## ADDED Requirements

### Requirement: Petición de chat con un solo mensaje
`POST /chat` SHALL recibir un JSON con el último mensaje del usuario en `message` (`{"id", "role": "user", "parts": [{"type": "text", "text": "…"}]}`) y SHALL ignorar los campos adicionales que agregue el cliente. El texto SHALL tener entre 1 y 2000 caracteres. El backend SHALL tomar el historial de la conversación desde la base, no del cuerpo de la petición. Una petición inválida SHALL responder `400` con un JSON `{"error": "<motivo>"}` y sin abrir el stream.

#### Scenario: Petición válida
- **WHEN** el frontend envía `{"message": {"id": "m1", "role": "user", "parts": [{"type": "text", "text": "¿Qué telas rojas tienen?"}]}}`
- **THEN** la respuesta es `200` con `Content-Type: text/event-stream` y empieza el stream

#### Scenario: Texto vacío o demasiado largo
- **WHEN** el texto del mensaje está vacío o pasa de 2000 caracteres
- **THEN** la respuesta es `400` con `{"error": …}` y no se guarda ningún mensaje

#### Scenario: Varios mensajes en el cuerpo
- **WHEN** el cuerpo trae un arreglo `messages` con historial en lugar de `message`
- **THEN** la respuesta es `400`, porque el contrato exige solo el último mensaje

### Requirement: Stream en el UI Message Stream Protocol
La respuesta de `POST /chat` SHALL ser SSE (`text/event-stream`) con la cabecera `x-vercel-ai-ui-message-stream: v1`. Cada evento SHALL ser una línea `data: <JSON>` seguida de una línea en blanco.

#### Scenario: Cabecera del protocolo
- **WHEN** se inspeccionan las cabeceras de la respuesta
- **THEN** incluyen `x-vercel-ai-ui-message-stream: v1` y `Cache-Control: no-cache`

### Requirement: Orden de los eventos del stream
El stream SHALL empezar con `{"type": "start", "messageId": "<id>"}` y SHALL agrupar cada llamada al modelo entre `start-step` y `finish-step`. El texto SHALL llegar como `text-start` → uno o más `text-delta` (campo `delta`) → `text-end`, con el mismo `id`. El stream SHALL cerrar con `{"type": "finish"}` y terminar con la línea `data: [DONE]`.

#### Scenario: Respuesta de solo texto
- **WHEN** el asistente responde un saludo sin datos
- **THEN** el stream contiene, en orden, `start`, `start-step`, `text-start`, al menos un `text-delta`, `text-end`, `finish-step`, `finish` y `[DONE]`, y todos los eventos de texto comparten el mismo `id`

### Requirement: Estado de avance transitorio
Desde el primer segundo, el backend SHALL emitir partes `data-status` con `{"type": "data-status", "data": {"etiqueta": "<texto>"}, "transient": true}` para mostrar el avance («Entendiendo tu consulta…», «Consultando el catálogo…»). La primera SHALL llegar antes de la primera llamada al modelo. Las partes `data-status` SHALL ser siempre transitorias y nunca SHALL guardarse en el historial.

#### Scenario: Primer evento visible
- **WHEN** empieza el stream
- **THEN** el primer evento después de `start` es un `data-status` con `transient: true`

#### Scenario: El estado no queda en el historial
- **WHEN** termina una respuesta que emitió tres `data-status`
- **THEN** el mensaje guardado no contiene ninguna parte `data-status`

### Requirement: Tarjetas de producto
La parte `data-product_cards` SHALL tener `id` propio y `data` con `{"items": [...]}`, de 1 a 8 elementos. Cada elemento SHALL tener `id` (id de la variante), `sku`, `nombre` (nombre de la tela), `color`, `precio_metro` (número), `moneda` (`"PEN"`), `imagen_miniatura_url` e `imagen_url` (HTTPS), y MAY tener `descripcion_corta` y `ficha_pdf_url`.

#### Scenario: Tarjetas de telas rojas
- **WHEN** la consulta devuelve tres variantes rojas
- **THEN** llega una parte `data-product_cards` con tres `items`, cada uno con sus campos obligatorios y URLs que empiezan con `https://`

#### Scenario: Elemento incompleto
- **WHEN** un elemento no tiene `imagen_miniatura_url`
- **THEN** la validación del contrato lo rechaza y la parte no se envía

### Requirement: Tabla de comparación
La parte `data-comparison_table` SHALL tener `data` con `columnas` (lista de `{"clave", "etiqueta"}`, con la primera clave `nombre`) y `filas` (de 2 a 4, cada una con `id` de la variante, `sku` y `valores`, un objeto con un valor por cada `clave`). Los valores SHALL ser texto, número o booleano.

#### Scenario: Comparar tres telas
- **WHEN** el usuario pide «Compara las 3 telas»
- **THEN** llega una `data-comparison_table` con tres filas y todas las filas tienen un valor para cada columna

#### Scenario: Una sola fila
- **WHEN** se intenta comparar una sola tela
- **THEN** la validación la rechaza: una comparación necesita al menos dos filas

### Requirement: Botones de acción
La parte `data-actions` SHALL tener `data` con `botones`, de 1 a 4. Cada botón SHALL tener `etiqueta` y exactamente uno de `prompt` (texto que el frontend envía como nuevo mensaje del usuario) o `url` (enlace HTTPS que se abre).

#### Scenario: Botón que envía un mensaje
- **WHEN** el asistente ofrece «Comparar»
- **THEN** el botón tiene `etiqueta` y `prompt`, y no tiene `url`

#### Scenario: Botón con los dos campos
- **WHEN** un botón trae `prompt` y `url` a la vez
- **THEN** la validación lo rechaza

### Requirement: Contacto por WhatsApp
La parte `data-contact` SHALL tener `data` con `etiqueta`, `motivo` (`cotizacion`, `pedido_usuario` o `fuera_de_alcance`), `mensaje` (texto prellenado que resume la consulta, hasta 500 caracteres) y `url` (`https://wa.me/<número>?text=<mensaje codificado>`). El número SHALL salir de la configuración, nunca del modelo.

#### Scenario: Pedido de cotización
- **WHEN** el usuario pide «Cotización por 200 metros»
- **THEN** llega un `data-contact` con `motivo: "cotizacion"` y una `url` de `wa.me` cuyo parámetro `text` es el `mensaje` codificado

### Requirement: Ids validados contra los resultados recuperados
Antes de enviar `data-product_cards` o `data-comparison_table`, el backend SHALL comprobar que cada `id` esté entre las variantes recuperadas en esa misma respuesta (consulta SQL o búsqueda híbrida). Si algún id no está, la parte SHALL descartarse completa y SHALL registrarse en el log; el texto de la respuesta SHALL seguir llegando.

#### Scenario: Id inventado por el modelo
- **WHEN** el modelo pide mostrar las tarjetas de los ids 4 y 99, y solo se recuperó el 4
- **THEN** no se envía la parte de tarjetas, el log registra el id 99 y el stream termina con normalidad

### Requirement: Partes de datos con id y orden
Cada parte de datos no transitoria SHALL llevar un `id` único dentro del mensaje. Las partes SHALL enviarse en el orden en que deben mostrarse, porque el frontend arma `message.parts` en el orden de llegada. Una parte con un `id` repetido SHALL reemplazar a la anterior con ese `id`.

#### Scenario: Orden texto, tarjetas, botones
- **WHEN** la respuesta tiene texto, tarjetas y botones
- **THEN** los eventos llegan en ese orden y `message.parts` del frontend queda en ese mismo orden

### Requirement: Errores dentro del stream
Si ocurre un error después de abrir el stream (modelo sin respuesta, base caída), el backend SHALL emitir `{"type": "error", "errorText": "<mensaje para el usuario>"}` sin detalles internos (trazas, SQL, credenciales) y SHALL cerrar el stream con `finish` y `[DONE]`. Cuando el error impide responder, SHALL ofrecer además un `data-contact` con `motivo: "fuera_de_alcance"`.

#### Scenario: OpenAI no responde
- **WHEN** la llamada al modelo falla después de los reintentos
- **THEN** llega un evento `error` con un mensaje amable, un `data-contact` y el cierre `finish` + `[DONE]`, y ningún evento contiene trazas internas

### Requirement: CORS restringido
La API SHALL aceptar peticiones del navegador solo desde los orígenes configurados: en producción, el dominio de CloudFront; en local, el del servidor de desarrollo. Una petición desde otro origen SHALL quedar sin la cabecera `Access-Control-Allow-Origin`.

#### Scenario: Origen no permitido
- **WHEN** llega una petición con `Origin: https://otro-sitio.com`
- **THEN** la respuesta no incluye `Access-Control-Allow-Origin`

#### Scenario: Preflight desde CloudFront
- **WHEN** llega un `OPTIONS /chat` desde el dominio de CloudFront configurado
- **THEN** la respuesta permite el método `POST` y la cabecera `Content-Type`
