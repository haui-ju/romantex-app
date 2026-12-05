# Spec Delta

## ADDED Requirements

### Requirement: Consulta del catálogo en el camino de consulta
Con la consulta configurada, el camino de consulta y su ejecución en LangGraph Studio SHALL poder obtener datos del catálogo antes de redactar.

#### Scenario: En Studio
- **WHEN** se pregunta en Studio por telas rojas con la consulta configurada
- **THEN** la traza muestra la llamada a la consulta del catálogo y la respuesta usa sus datos
