# Spec Delta

## ADDED Requirements

### Requirement: Conversión de medidas como consulta
El prompt del clasificador SHALL indicar que pedir la conversión de una medida de tela es una `consulta`.

#### Scenario: Conversión de metros
- **WHEN** se clasifica «¿Cuántas yardas son 20 metros de tela?» con el modelo real
- **THEN** la intención es `consulta`
