# Spec Delta

## MODIFIED Requirements

### Requirement: Informe a mano
`python -m app.assistant.tools.catalog.evaluation` SHALL correr todos los casos con los modelos reales e imprimir el modelo, la versión del perfil, el acierto y cada fallo con su pregunta y el SQL generado. SHALL salir con 0 si midió todo, 1 si algún caso no pudo medirse y 2 si falta configuración o el archivo es inválido. Nunca SHALL correr en CI.

#### Scenario: Corrida con un fallo
- **WHEN** un caso devuelve datos distintos
- **THEN** el informe lo lista con su SQL y el código de salida es 0
