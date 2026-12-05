## ADDED Requirements

### Requirement: Aprender de la conversación tras responder
Los caminos de consulta y recomendación SHALL terminar en el nodo `learn` en lugar de terminar la ejecución, y `learn` SHALL ejecutarse después de que el texto de la respuesta ya salió. Su llamada al modelo no SHALL transmitirse al cliente.

#### Scenario: Orden de los nodos
- **WHEN** un mensaje de consulta se responde
- **THEN** los nodos ejecutados son `classify`, el camino de consulta y `learn`, y el cliente no recibe texto de `learn`
