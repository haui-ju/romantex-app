## MODIFIED Requirements

### Requirement: Respuesta fija por camino
Mientras el camino de fuera de tema no tenga contenido propio, SHALL responder el texto que la política define para su intención, sin llamar a ningún modelo que redacte.

#### Scenario: Respuesta de relleno
- **WHEN** un mensaje se clasifica como `fuera_de_tema`
- **THEN** la respuesta es el texto de la política para `fuera_de_tema` y la única llamada a un modelo es la del clasificador
