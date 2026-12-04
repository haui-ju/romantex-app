## RENAMED Requirements
- FROM: `### Requirement: Endpoint de chat esqueleto`
- TO: `### Requirement: Endpoint de chat con streaming`

## MODIFIED Requirements

### Requirement: Endpoint de chat con streaming
`POST /chat` SHALL aceptar un cuerpo JSON con `mensaje` (texto no vacío) y responder 200 con un flujo `text/event-stream` (SSE) generado por el agente: un evento `data: {"texto": "<trozo>"}` por cada trozo de la respuesta y un cierre `data: [DONE]`. Si el modelo falla después de empezar, el flujo SHALL incluir un evento `data: {"error": "<mensaje en español>"}` y cerrarse con `[DONE]`. El servidor SHALL escribir en el log que recibió un mensaje, sin el texto del usuario. Si el agente no está configurado, `POST /chat` SHALL responder 503 con un mensaje en español y sin abrir el flujo. El formato de los eventos es provisional hasta el contrato formal.

#### Scenario: Mensaje válido
- **WHEN** se envía `POST /chat` con `{"mensaje": "hola"}`
- **THEN** responde 200 con `Content-Type: text/event-stream`, uno o más eventos `texto` cuya concatenación es la respuesta, y `[DONE]` al final

#### Scenario: Mensaje vacío o ausente
- **WHEN** se envía `POST /chat` con `{"mensaje": ""}` o sin el campo
- **THEN** responde 422 y no escribe el log de mensaje recibido

#### Scenario: Agente sin configurar
- **WHEN** no hay clave de OpenAI ni modelo falso y se envía `POST /chat`
- **THEN** responde 503 con un mensaje en español que dice que el asistente no está configurado

#### Scenario: Fallo del modelo a mitad de respuesta
- **WHEN** el modelo falla después de emitir algún trozo
- **THEN** el flujo incluye un evento `error` y termina con `[DONE]`, sin romper la conexión
