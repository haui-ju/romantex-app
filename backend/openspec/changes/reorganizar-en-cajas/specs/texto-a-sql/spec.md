# Spec Delta

## MODIFIED Requirements

### Requirement: Prueba manual por línea de comandos
`python -m app.assistant.tools.catalog "<pregunta>"` SHALL mostrar el SQL de cada intento, su error si lo hubo y las filas finales.

#### Scenario: Pregunta respondida
- **WHEN** se ejecuta con una pregunta sobre el catálogo
- **THEN** imprime el SQL generado y las filas
