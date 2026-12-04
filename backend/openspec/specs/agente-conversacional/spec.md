# agente-conversacional Specification

## Purpose
Agente de un solo nodo que responde a un mensaje con el modelo de OpenAI configurado, con un modelo falso para pruebas automáticas, trazas opcionales en LangSmith y el grafo disponible en LangGraph Studio.

## Requirements

### Requirement: Respuesta del agente con el modelo configurado
El agente SHALL recibir el mensaje del usuario, llamar una vez al modelo indicado por `ANSWER_MODEL` y emitir su respuesta como una secuencia de trozos de texto. Cada ejecución SHALL ser independiente: el agente no recuerda mensajes de peticiones anteriores.

#### Scenario: Mensaje respondido
- **WHEN** se ejecuta el agente con un mensaje del usuario
- **THEN** devuelve el texto de la respuesta del modelo, llegando por trozos

#### Scenario: Sin memoria entre peticiones
- **WHEN** se envían dos mensajes seguidos en peticiones separadas
- **THEN** la segunda ejecución no contiene el primer mensaje en su entrada al modelo

### Requirement: Modelo falso para pruebas
Con `FAKE_LLM` activado el agente SHALL responder con un texto fijo emitido por trozos, sin red, sin clave de OpenAI y sin consumo. `FAKE_LLM` SHALL estar apagado por defecto, SHALL escribir una advertencia en el log al arrancar encendido y las pruebas automáticas SHALL usarlo siempre en lugar del modelo real. Ninguna prueba automática SHALL llamar a OpenAI.

#### Scenario: Prueba sin clave
- **WHEN** se ejecuta el agente con `FAKE_LLM` encendido y sin `OPENAI_API_KEY`
- **THEN** responde con el texto fijo y no hace ninguna llamada de red

#### Scenario: Uso normal
- **WHEN** `FAKE_LLM` no está definido
- **THEN** el agente usa el modelo real de `ANSWER_MODEL`

### Requirement: Agente no configurado
El agente SHALL estar disponible solo si hay modelo falso o si `OPENAI_API_KEY` y `ANSWER_MODEL` están definidos. Si faltan, SHALL no construirse y el servidor SHALL seguir arrancando; la causa SHALL quedar en el log, sin escribir la clave.

#### Scenario: Falta la clave
- **WHEN** el servidor arranca sin `OPENAI_API_KEY` y sin `FAKE_LLM`
- **THEN** arranca, `GET /health` responde y el log indica que el agente no está configurado

### Requirement: Trazas opcionales en LangSmith
Las ejecuciones del agente SHALL enviarse a LangSmith solo si `LANGSMITH_TRACING` está activo y hay `LANGSMITH_API_KEY`; el proyecto de las trazas SHALL salir de `LANGSMITH_PROJECT`. Por defecto el envío SHALL estar apagado y el agente SHALL funcionar igual con o sin él.

#### Scenario: Trazas apagadas
- **WHEN** `LANGSMITH_TRACING` no está activo
- **THEN** no se envía nada a LangSmith

#### Scenario: Trazas encendidas
- **WHEN** `LANGSMITH_TRACING` está activo con una clave válida y se envía un mensaje
- **THEN** la ejecución aparece como una traza en el proyecto indicado, con la llamada al modelo

### Requirement: Grafo abrible en LangGraph Studio
El backend SHALL incluir la configuración (`langgraph.json`) para abrir el grafo del agente con `langgraph dev`, tomando las variables de `backend/.env`.

#### Scenario: Abrir el grafo
- **WHEN** se ejecuta `uv run langgraph dev` desde `backend/`
- **THEN** Studio muestra el grafo con su nodo y permite ejecutarlo con un mensaje
