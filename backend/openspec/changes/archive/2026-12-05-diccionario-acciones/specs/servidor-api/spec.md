# Spec Delta

## MODIFIED Requirements

### Requirement: Endpoint de chat con streaming
`POST /chat` SHALL aceptar un cuerpo JSON con `mensaje` (texto no vacío) y responder 200 con un flujo `text/event-stream` (SSE) generado por el agente, en el formato del UI Message Stream Protocol definido en `contrato-mensaje`: `start`, `start-step`, `data-status` con el avance, `text-start`, un `text-delta` por cada trozo de la respuesta, `text-end`, `data-actions` si hay botones, `finish-step`, `finish` y `[DONE]`, con la cabecera `x-vercel-ai-ui-message-stream: v1`. Si el modelo falla después de empezar, el flujo SHALL incluir un evento `error` con `errorText` en español y cerrarse con `finish` y `[DONE]`. El servidor SHALL escribir en el log que recibió un mensaje, sin el texto del usuario. Si el agente no está configurado, `POST /chat` SHALL responder 503 con un mensaje en español y sin abrir el flujo.

#### Scenario: Mensaje válido
- **WHEN** se envía `POST /chat` con `{"mensaje": "hola"}`
- **THEN** responde 200 con `Content-Type: text/event-stream` y `x-vercel-ai-ui-message-stream: v1`, con `start` al inicio, un `data-status` transitorio antes del texto, uno o más `text-delta` cuya concatenación es la respuesta, y `finish` y `[DONE]` al final

#### Scenario: Mensaje vacío o ausente
- **WHEN** se envía `POST /chat` con `{"mensaje": ""}` o sin el campo
- **THEN** responde 422 y no escribe el log de mensaje recibido

#### Scenario: Agente sin configurar
- **WHEN** no hay clave de OpenAI ni modelo falso y se envía `POST /chat`
- **THEN** responde 503 con un mensaje en español que dice que el asistente no está configurado

#### Scenario: Fallo del modelo a mitad de respuesta
- **WHEN** el modelo falla después de emitir algún trozo o falla la clasificación
- **THEN** el flujo incluye un evento `error` con el texto de `messages.model_error`, y termina con `finish` y `[DONE]`, sin romper la conexión
