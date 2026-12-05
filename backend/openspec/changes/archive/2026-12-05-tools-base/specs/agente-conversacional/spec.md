# Spec Delta

## ADDED Requirements

### Requirement: Camino de consulta con el modelo
El camino de consulta SHALL llamar al modelo de `ANSWER_MODEL` con el prompt del asistente y las tools registradas, y su texto SHALL ser la respuesta, entregada por trozos.

#### Scenario: Consulta respondida
- **WHEN** un mensaje se clasifica como `consulta`
- **THEN** el modelo recibe el prompt del asistente y el mensaje, y su respuesta llega por trozos

## MODIFIED Requirements

### Requirement: Modelo falso para pruebas
Con `FAKE_LLM` activado el agente SHALL usar un clasificador falso que siempre devuelve `consulta` y un modelo falso que redacta un texto fijo sin pedir tools, sin red, sin clave de OpenAI y sin consumo. `FAKE_LLM` SHALL estar apagado por defecto, SHALL escribir una advertencia en el log al arrancar encendido y las pruebas automáticas SHALL usarlo, o un clasificador inyectado, en lugar del modelo real. Ninguna prueba automática SHALL llamar a OpenAI.

#### Scenario: Prueba sin clave
- **WHEN** se ejecuta el agente con `FAKE_LLM` encendido y sin `OPENAI_API_KEY`
- **THEN** responde el texto fijo del modelo falso y no hace ninguna llamada de red

#### Scenario: Uso normal
- **WHEN** `FAKE_LLM` no está definido
- **THEN** el agente clasifica con el modelo de `ROUTER_MODEL` y redacta con el de `ANSWER_MODEL`

### Requirement: Agente no configurado
El agente SHALL estar disponible solo si `FAKE_LLM` está activado o si `OPENAI_API_KEY`, `ROUTER_MODEL` y `ANSWER_MODEL` están definidos. Si faltan, SHALL no construirse y el servidor SHALL seguir arrancando; la causa SHALL quedar en el log, sin escribir la clave.

#### Scenario: Falta la clave
- **WHEN** el servidor arranca sin `OPENAI_API_KEY` y sin `FAKE_LLM`
- **THEN** arranca, `GET /health` responde y el log indica que el agente no está configurado

#### Scenario: Falta el modelo del router
- **WHEN** hay clave, `ROUTER_MODEL` está vacío y `FAKE_LLM` apagado
- **THEN** el servidor arranca, el log nombra `ROUTER_MODEL` y `POST /chat` responde 503

#### Scenario: Falta el modelo que redacta
- **WHEN** hay clave y `ROUTER_MODEL`, `ANSWER_MODEL` está vacío y `FAKE_LLM` apagado
- **THEN** el servidor arranca, el log nombra `ANSWER_MODEL` y `POST /chat` responde 503

### Requirement: Grafo abrible en LangGraph Studio
El backend SHALL incluir la configuración (`langgraph.json`) para abrir el grafo del agente con `langgraph dev`, tomando las variables de `backend/.env`.

#### Scenario: Abrir el grafo
- **WHEN** se ejecuta `uv run langgraph dev` desde `backend/`
- **THEN** Studio muestra el nodo que clasifica, los cuatro caminos y el ciclo entre el de consulta y las tools, y permite ejecutarlo con un mensaje

### Requirement: Respuesta fija por camino
Mientras los caminos de recomendación, contacto y fuera de tema no tengan contenido propio, cada uno SHALL responder el texto que la política define para su intención, sin llamar a ningún modelo que redacte.

#### Scenario: Respuesta de relleno
- **WHEN** un mensaje se clasifica como `recomendacion`
- **THEN** la respuesta es el texto de la política para `recomendacion` y la única llamada a un modelo es la del clasificador
