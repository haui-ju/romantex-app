# Spec Delta

## MODIFIED Requirements

### Requirement: Preguntas con SQL de referencia
Los casos SHALL vivir en `backend/evals/sql-cases.yaml`, cada uno con una pregunta y un SQL de referencia que pase el validador. SHALL haber al menos 20, sin preguntas copiadas de los ejemplos de la semilla del diccionario.

#### Scenario: Casos del repositorio
- **WHEN** se revisa el archivo
- **THEN** hay al menos 20 casos, todos sus SQL pasan el validador y ninguna pregunta está en la semilla del diccionario
