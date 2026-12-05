# servidor-api Specification

## Purpose
Servidor HTTP del backend: configuración por entorno, CORS restringido, logs, endpoints esqueleto del producto, `GET /health` y documentación interactiva con Scalar.

## Requirements

### Requirement: Servidor arrancable en local
El backend SHALL poder arrancarse con `uv run fastapi dev` desde `backend/` sin base de datos, sin clave de OpenAI y sin más configuración que las claves de `.env.example`. Con todas las variables ausentes SHALL arrancar con valores por defecto de desarrollo.

#### Scenario: Arranque sin dependencias externas
- **WHEN** se ejecuta `uv run fastapi dev` sin base de datos levantada y sin `OPENAI_API_KEY`
- **THEN** el servidor queda escuchando y `GET /health` responde

### Requirement: Estado de salud
`GET /health` SHALL responder 200 con `{"estado": "ok"}` sin consultar la base ni servicios externos.

#### Scenario: Servidor vivo
- **WHEN** se hace `GET /health`
- **THEN** responde 200 con `{"estado": "ok"}`

### Requirement: Endpoint de chat con streaming
`POST /chat` SHALL aceptar un cuerpo JSON con `mensaje` (texto no vacío) y responder 200 con un flujo `text/event-stream` generado por el agente, en el formato definido en `contrato-mensaje` y con la cabecera `x-vercel-ai-ui-message-stream: v1`. El servidor SHALL escribir en el log que recibió un mensaje, sin el texto del usuario.

#### Scenario: Mensaje válido
- **WHEN** se envía `POST /chat` con `{"mensaje": "hola"}`
- **THEN** responde 200 con `Content-Type: text/event-stream` y `x-vercel-ai-ui-message-stream: v1`, con `start` al inicio, un `data-status` transitorio antes del texto, uno o más `text-delta` cuya concatenación es la respuesta, y `finish` y `[DONE]` al final

#### Scenario: Mensaje vacío o ausente
- **WHEN** se envía `POST /chat` con `{"mensaje": ""}` o sin el campo
- **THEN** responde 422 y no escribe el log de mensaje recibido

### Requirement: Chat no disponible o fallido
Si el modelo falla después de empezar, el flujo SHALL incluir un evento `error` con `errorText` en español y cerrarse con `finish` y `[DONE]`. Si el agente no está configurado, `POST /chat` SHALL responder 503 con un mensaje en español y sin abrir el flujo.

#### Scenario: Agente sin configurar
- **WHEN** no hay clave de OpenAI ni modelo falso y se envía `POST /chat`
- **THEN** responde 503 con un mensaje en español que dice que el asistente no está configurado

#### Scenario: Fallo del modelo a mitad de respuesta
- **WHEN** el modelo falla después de emitir algún trozo o falla la clasificación
- **THEN** el flujo incluye un evento `error` con el texto de `messages.model_error`, y termina con `finish` y `[DONE]`, sin romper la conexión

### Requirement: Historial esqueleto
`GET /conversations/1/messages` SHALL responder 200 con una lista fija de mensajes (vacía) bajo la clave `mensajes`. Cualquier otro identificador de conversación SHALL responder 404.

#### Scenario: Conversación única
- **WHEN** se hace `GET /conversations/1/messages`
- **THEN** responde 200 con `{"mensajes": []}`

#### Scenario: Otra conversación
- **WHEN** se hace `GET /conversations/2/messages`
- **THEN** responde 404

### Requirement: Configuración desde el entorno
El servidor SHALL leer `CORS_ORIGIN` y `LOG_LEVEL` de variables de entorno o de `backend/.env`, con la variable de entorno por encima del archivo, y SHALL validarlas al arrancar. Un `LOG_LEVEL` desconocido SHALL impedir el arranque con un mensaje en español que nombre la variable. Las mismas claves SHALL estar en `.env.example`.

#### Scenario: Nivel de log inválido
- **WHEN** `LOG_LEVEL=RUIDOSO` y se intenta arrancar
- **THEN** el servidor no arranca y el mensaje nombra `LOG_LEVEL`

### Requirement: CORS restringido
El servidor SHALL responder con cabeceras CORS solo a peticiones cuyo origen coincida con `CORS_ORIGIN`; a cualquier otro origen SHALL no enviarle `Access-Control-Allow-Origin`.

#### Scenario: Origen permitido
- **WHEN** llega una petición con `Origin` igual a `CORS_ORIGIN`
- **THEN** la respuesta incluye `Access-Control-Allow-Origin` con ese origen

#### Scenario: Origen ajeno
- **WHEN** llega una petición con otro `Origin`
- **THEN** la respuesta no incluye `Access-Control-Allow-Origin`

### Requirement: Registro de peticiones
El servidor SHALL escribir en el log, por cada petición atendida, el método, la ruta, el estado y la duración, al nivel `LOG_LEVEL`. Los logs SHALL no incluir el texto del mensaje del usuario.

#### Scenario: Petición registrada
- **WHEN** se hace `GET /health`
- **THEN** el log muestra una línea con `GET`, `/health`, `200` y la duración

### Requirement: Documentación con Scalar
El servidor SHALL publicar su documentación interactiva con Scalar en `/docs` y el esquema OpenAPI en `/openapi.json`, y SHALL no exponer Swagger UI ni ReDoc.

#### Scenario: Documentación
- **WHEN** se abre `/docs`
- **THEN** responde una página de Scalar que lista `/health`, `/chat` y `/conversations/1/messages`

#### Scenario: Interfaces descartadas
- **WHEN** se hace `GET /redoc`
- **THEN** responde 404

### Requirement: Longitud máxima del mensaje
`POST /chat` SHALL rechazar con 422 un mensaje cuya longitud supere `limits.max_message_chars` de la política del asistente, con un mensaje en español que indique el máximo, sin llamar al modelo y sin abrir el flujo. Un mensaje de exactamente ese largo SHALL aceptarse.

#### Scenario: Mensaje demasiado largo
- **WHEN** se envía `POST /chat` con un `mensaje` de más caracteres que el máximo
- **THEN** responde 422 con un mensaje en español que dice cuál es el máximo y el modelo no se invoca

#### Scenario: Mensaje en el límite
- **WHEN** se envía `POST /chat` con un `mensaje` de exactamente el máximo de caracteres
- **THEN** responde 200 y el flujo se abre

### Requirement: Número de WhatsApp en la configuración
`WHATSAPP_NUMBER` SHALL leerse del entorno o de `backend/.env` y SHALL documentarse en `.env.example`. Vacío significa que la derivación no está configurada.

#### Scenario: Variable documentada
- **WHEN** se revisa `.env.example`
- **THEN** contiene `WHATSAPP_NUMBER`

### Requirement: Modelo de moderación en la configuración
`MODERATION_MODEL` SHALL leerse del entorno o de `backend/.env`, documentarse en `.env.example` y tener por defecto `omni-moderation-latest`. Vacío desactiva la moderación.

#### Scenario: Variable documentada
- **WHEN** se revisa `.env.example`
- **THEN** contiene `MODERATION_MODEL`

### Requirement: La conexión de la memoria vive con el servidor
El servidor SHALL abrir la conexión de la memoria al arrancar y cerrarla al apagarse. Si la base no responde al arrancar, el servidor SHALL arrancar igual con el agente sin memoria y SHALL registrarlo, sin la contraseña. `POST /chat` SHALL ejecutar siempre con el hilo `1`.

#### Scenario: Base apagada
- **WHEN** el servidor arranca con una `DATABASE_URL_APP` que no responde
- **THEN** arranca, `POST /chat` responde sin memoria y el log no contiene la contraseña

### Requirement: Historial desde la base
`GET /conversations/1/messages` SHALL leer los mensajes de `chat.mensajes` en lugar de una lista fija; cualquier otro identificador de conversación SHALL seguir respondiendo 404.

#### Scenario: Otra conversación
- **WHEN** se hace `GET /conversations/2/messages`
- **THEN** responde 404

#### Scenario: Sin base
- **WHEN** el servidor arranca sin `DATABASE_URL_APP` y se hace `GET /conversations/1/messages`
- **THEN** responde 200 con `{"mensajes": []}`

### Requirement: Errores de validación en español
Un cuerpo rechazado por `POST /chat` SHALL responder 422 con la lista `detail` de FastAPI y cada `msg` en español.

#### Scenario: Mensaje vacío
- **WHEN** se envía `{"mensaje": ""}`
- **THEN** responde 422 y el `msg` dice que no puede estar vacío
