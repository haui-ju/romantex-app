# Spec Delta

## ADDED Requirements

### Requirement: Bifurcación por intención
El agente SHALL clasificar cada mensaje con el clasificador de intención y seguir un único camino de cuatro: consulta de datos, recomendación, contacto o fuera de tema. Cada camino SHALL ser un nodo con nombre propio, distinguible en la traza. Cada ejecución SHALL ser independiente: el agente no recuerda mensajes de peticiones anteriores.

#### Scenario: Camino según la intención
- **WHEN** el clasificador devuelve `contacto`
- **THEN** se ejecuta solo el nodo de contacto, de los cuatro caminos

#### Scenario: Sin memoria entre peticiones
- **WHEN** se envían dos mensajes seguidos en peticiones separadas
- **THEN** la segunda ejecución no contiene el primer mensaje

### Requirement: Respuesta fija por camino
Mientras los caminos no tengan contenido propio, cada uno SHALL responder el texto que la política define para su intención, sin llamar a ningún modelo que redacte.

#### Scenario: Respuesta de relleno
- **WHEN** un mensaje se clasifica como `recomendacion`
- **THEN** la respuesta es el texto de la política para `recomendacion` y la única llamada al modelo es la del clasificador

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

## MODIFIED Requirements

### Requirement: Modelo falso para pruebas
Con `FAKE_LLM` activado el agente SHALL usar un clasificador falso que siempre devuelve `consulta`, sin red, sin clave de OpenAI y sin consumo. `FAKE_LLM` SHALL estar apagado por defecto, SHALL escribir una advertencia en el log al arrancar encendido y las pruebas automáticas SHALL usarlo, o un clasificador inyectado, en lugar del modelo real. Ninguna prueba automática SHALL llamar a OpenAI.

#### Scenario: Prueba sin clave
- **WHEN** se ejecuta el agente con `FAKE_LLM` encendido y sin `OPENAI_API_KEY`
- **THEN** responde el texto fijo de `consulta` y no hace ninguna llamada de red

#### Scenario: Uso normal
- **WHEN** `FAKE_LLM` no está definido
- **THEN** el agente clasifica con el modelo real de `ROUTER_MODEL`

### Requirement: Agente no configurado
El agente SHALL estar disponible solo si `FAKE_LLM` está activado o si `OPENAI_API_KEY` y `ROUTER_MODEL` están definidos. Si faltan, SHALL no construirse y el servidor SHALL seguir arrancando; la causa SHALL quedar en el log, sin escribir la clave.

#### Scenario: Falta la clave
- **WHEN** el servidor arranca sin `OPENAI_API_KEY` y sin `FAKE_LLM`
- **THEN** arranca, `GET /health` responde y el log indica que el agente no está configurado

#### Scenario: Falta el modelo del router
- **WHEN** hay clave, `ROUTER_MODEL` está vacío y `FAKE_LLM` apagado
- **THEN** el servidor arranca, el log nombra `ROUTER_MODEL` y `POST /chat` responde 503

### Requirement: Grafo abrible en LangGraph Studio
El backend SHALL incluir la configuración (`langgraph.json`) para abrir el grafo del agente con `langgraph dev`, tomando las variables de `backend/.env`.

#### Scenario: Abrir el grafo
- **WHEN** se ejecuta `uv run langgraph dev` desde `backend/`
- **THEN** Studio muestra el nodo que clasifica y los cuatro caminos, y permite ejecutarlo con un mensaje

## REMOVED Requirements

### Requirement: Respuesta del agente con el modelo configurado
**Reason**: El nodo único que redactaba con `ANSWER_MODEL` se reemplaza por el router con cuatro caminos de respuesta fija.
**Migration**: Ver «Bifurcación por intención» y «Respuesta fija por camino». La redacción con modelo vuelve con el contenido de cada camino (B17 y B19).
