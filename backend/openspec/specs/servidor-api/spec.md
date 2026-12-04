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

### Requirement: Endpoint de chat esqueleto
`POST /chat` SHALL aceptar un cuerpo JSON con `mensaje` (texto no vacío), escribir en el log que recibió un mensaje y responder 200 con una respuesta fija en JSON. No SHALL llamar a ningún modelo ni a la base.

#### Scenario: Mensaje válido
- **WHEN** se envía `POST /chat` con `{"mensaje": "hola"}`
- **THEN** responde 200 con la respuesta fija y el log muestra que llegó un mensaje

#### Scenario: Mensaje vacío o ausente
- **WHEN** se envía `POST /chat` con `{"mensaje": ""}` o sin el campo
- **THEN** responde 422 y no escribe el log de mensaje recibido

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
