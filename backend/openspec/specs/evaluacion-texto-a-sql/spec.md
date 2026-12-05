# evaluacion-texto-a-sql Specification

## Purpose

Medir a mano cuántas preguntas sobre el catálogo se responden con los datos correctos, para detectar fallos y comparar cambios de prompt, diccionario o modelo.

## Requirements

### Requirement: Preguntas con SQL de referencia
Los casos SHALL vivir en `backend/evals/sql-cases.yaml`, cada uno con una pregunta y un SQL de referencia que pase el validador. SHALL haber al menos 20, sin preguntas copiadas de los ejemplos de la semilla del diccionario.

#### Scenario: Casos del repositorio
- **WHEN** se revisa el archivo
- **THEN** hay al menos 20 casos, todos sus SQL pasan el validador y ninguna pregunta está en la semilla del diccionario

### Requirement: Criterio de acierto
Un caso SHALL acertarse si alguna columna del resultado generado contiene exactamente el mismo conjunto de valores que la primera columna del resultado de referencia, ambos ejecutados sobre la misma base.

#### Scenario: Columnas distintas, mismas telas
- **WHEN** la referencia devuelve nombres de tela y el SQL generado devuelve esas mismas telas junto a su precio
- **THEN** el caso cuenta como acierto

### Requirement: Informe a mano
`python -m app.assistant.tools.catalog.evaluation` SHALL correr todos los casos con los modelos reales e imprimir el modelo, la versión del perfil, el acierto y cada fallo con su pregunta y el SQL generado. SHALL salir con 0 si midió todo, 1 si algún caso no pudo medirse y 2 si falta configuración o el archivo es inválido. Nunca SHALL correr en CI.

#### Scenario: Corrida con un fallo
- **WHEN** un caso devuelve datos distintos
- **THEN** el informe lo lista con su SQL y el código de salida es 0
