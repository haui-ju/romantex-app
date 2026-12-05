# agente-conversacional Specification

## Purpose
Agente que clasifica la intención de cada mensaje y sigue uno de cuatro caminos, con aviso de avance, un clasificador falso para pruebas automáticas, trazas opcionales en LangSmith y el grafo disponible en LangGraph Studio.

## Requirements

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
- **THEN** Studio muestra el nodo que clasifica, los cuatro caminos y el ciclo entre el de consulta y las tools, y permite ejecutarlo con un mensaje

### Requirement: Bifurcación por intención
El agente SHALL clasificar cada mensaje con el clasificador de intención y seguir un único camino de cuatro: consulta de datos, recomendación, contacto o fuera de tema. Cada camino SHALL ser un nodo con nombre propio, distinguible en la traza. Cada ejecución SHALL ser independiente: el agente no recuerda mensajes de peticiones anteriores.

#### Scenario: Camino según la intención
- **WHEN** el clasificador devuelve `contacto`
- **THEN** se ejecuta solo el nodo de contacto, de los cuatro caminos

#### Scenario: Sin memoria entre peticiones
- **WHEN** se envían dos mensajes seguidos en peticiones separadas
- **THEN** la segunda ejecución no contiene el primer mensaje

### Requirement: Respuesta fija por camino
Mientras el camino de fuera de tema no tenga contenido propio, SHALL responder el texto que la política define para su intención, sin llamar a ningún modelo que redacte.

#### Scenario: Respuesta de relleno
- **WHEN** un mensaje se clasifica como `fuera_de_tema`
- **THEN** la respuesta es el texto de la política para `fuera_de_tema` y la única llamada a un modelo es la del clasificador

### Requirement: Aviso de avance
El agente SHALL avisar el avance con el texto de la política antes de llamar al clasificador.

#### Scenario: Aviso antes de clasificar
- **WHEN** se ejecuta el agente con un mensaje
- **THEN** el aviso «Entendiendo tu consulta…» sale antes que la respuesta

### Requirement: Fallo del clasificador
Si la clasificación falla, el agente SHALL fallar con ese error y no seguir ningún camino.

#### Scenario: Clasificación inválida
- **WHEN** el modelo devuelve una salida que no es ninguna de las cuatro intenciones
- **THEN** no se ejecuta ningún camino y no hay respuesta

### Requirement: Camino de consulta con el modelo
El camino de consulta SHALL llamar al modelo de `ANSWER_MODEL` con el prompt del asistente y las tools registradas, y su texto SHALL ser la respuesta, entregada por trozos.

#### Scenario: Consulta respondida
- **WHEN** un mensaje se clasifica como `consulta`
- **THEN** el modelo recibe el prompt del asistente y el mensaje, y su respuesta llega por trozos

### Requirement: Consulta del catálogo en el camino de consulta
Con la consulta configurada, el camino de consulta y su ejecución en LangGraph Studio SHALL poder obtener datos del catálogo antes de redactar.

#### Scenario: En Studio
- **WHEN** se pregunta en Studio por telas rojas con la consulta configurada
- **THEN** la traza muestra la llamada a la consulta del catálogo y la respuesta usa sus datos

### Requirement: Camino de recomendación con el modelo
El camino de recomendación SHALL ser un nodo `recommendation` con su propio ciclo modelo ⇄ tools, separado del de consulta, con el mismo límite de rondas. Su texto SHALL ser la respuesta, entregada por trozos.

#### Scenario: Recomendación respondida
- **WHEN** un mensaje se clasifica como `recomendacion`
- **THEN** se ejecuta el nodo `recommendation`, que no ejecuta el nodo de consulta, y su respuesta llega por trozos

#### Scenario: Aviso de búsqueda
- **WHEN** el modelo pide `search_fabrics`
- **THEN** el cliente recibe el aviso de avance de la búsqueda definido en la política

### Requirement: Camino rechazado por moderación
Con la moderación configurada, un mensaje marcado SHALL seguir el camino `moderated` en lugar de los cuatro caminos de intención, y el flujo SHALL entregar su texto con el mismo formato que el de los demás caminos.

#### Scenario: Texto del camino rechazado
- **WHEN** un mensaje marcado llega al agente
- **THEN** el texto del flujo es `moderated_reply` y no se ejecuta `classify`

### Requirement: Aprender de la conversación tras responder
Los caminos de consulta y recomendación SHALL terminar en el nodo `learn` en lugar de terminar la ejecución, y `learn` SHALL ejecutarse después de que el texto de la respuesta ya salió. Su llamada al modelo no SHALL transmitirse al cliente.

#### Scenario: Orden de los nodos
- **WHEN** un mensaje de consulta se responde
- **THEN** los nodos ejecutados son `classify`, el camino de consulta y `learn`, y el cliente no recibe texto de `learn`

### Requirement: El clasificador entiende las referencias a lo anterior
El clasificador SHALL recibir, además del último mensaje del cliente, hasta los 4 mensajes anteriores con texto (del cliente y del asistente, cada uno recortado), en un mensaje de usuario aparte; el último mensaje del cliente SHALL seguir siendo lo único que clasifica. Los resultados de tools no cuentan como mensajes anteriores.

#### Scenario: Pedir comparar tras una recomendación
- **WHEN** el cliente recibió una recomendación y escribe «compáralas»
- **THEN** el clasificador recibe la conversación reciente y lo clasifica según ese tema, no como fuera de tema

#### Scenario: Primer mensaje
- **WHEN** no hay mensajes anteriores
- **THEN** el clasificador recibe solo el mensaje del cliente, como antes
