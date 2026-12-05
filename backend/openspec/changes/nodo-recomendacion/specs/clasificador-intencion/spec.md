## ADDED Requirements

### Requirement: Frontera entre consulta y recomendación
El prompt del clasificador SHALL definir como `consulta` el pedido de un dato del catálogo (atributo explícito, tela nombrada, existencias, precio o medida) y como `recomendacion` la descripción de un uso o necesidad que pide qué tela conviene, aunque se formule «¿qué telas sirven para…?». El conjunto de evaluación SHALL incluir casos de ambos lados de esa frontera.

#### Scenario: Pregunta por uso
- **WHEN** se clasifica «¿Qué telas sirven para cortinas?»
- **THEN** la intención es `recomendacion`

#### Scenario: Pregunta por atributo
- **WHEN** se clasifica «¿Qué telas impermeables tienen?»
- **THEN** la intención es `consulta`
