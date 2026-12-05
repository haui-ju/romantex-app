## ADDED Requirements

### Requirement: Registro de la búsqueda de fichas
El registro de tools SHALL incluir `search_fabrics` solo cuando la búsqueda está configurada, y solo para el nodo de recomendación; el nodo de consulta SHALL no recibirla.

#### Scenario: Búsqueda configurada
- **WHEN** se construye el grafo con la búsqueda configurada
- **THEN** el modelo de recomendación recibe `search_fabrics` y el de consulta no

#### Scenario: Búsqueda sin configurar
- **WHEN** se construye el grafo sin búsqueda
- **THEN** ninguna tool `search_fabrics` se ofrece y el servidor arranca igual
