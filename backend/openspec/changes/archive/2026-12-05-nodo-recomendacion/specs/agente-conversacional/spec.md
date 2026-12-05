## MODIFIED Requirements

### Requirement: Respuesta fija por camino
Mientras los caminos de contacto y fuera de tema no tengan contenido propio, cada uno SHALL responder el texto que la política define para su intención, sin llamar a ningún modelo que redacte.

#### Scenario: Respuesta de relleno
- **WHEN** un mensaje se clasifica como `contacto`
- **THEN** la respuesta es el texto de la política para `contacto` y la única llamada a un modelo es la del clasificador

## ADDED Requirements

### Requirement: Camino de recomendación con el modelo
El camino de recomendación SHALL ser un nodo `recommendation` con su propio ciclo modelo ⇄ tools, separado del de consulta, con el mismo límite de rondas. Su texto SHALL ser la respuesta, entregada por trozos.

#### Scenario: Recomendación respondida
- **WHEN** un mensaje se clasifica como `recomendacion`
- **THEN** se ejecuta el nodo `recommendation`, que no ejecuta el nodo de consulta, y su respuesta llega por trozos

#### Scenario: Aviso de búsqueda
- **WHEN** el modelo pide `search_fabrics`
- **THEN** el cliente recibe el aviso de avance de la búsqueda definido en la política
