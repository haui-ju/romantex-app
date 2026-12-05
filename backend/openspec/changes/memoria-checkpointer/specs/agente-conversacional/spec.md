## ADDED Requirements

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
