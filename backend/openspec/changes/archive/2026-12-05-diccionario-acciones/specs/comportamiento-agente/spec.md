# Spec Delta

## ADDED Requirements

### Requirement: Diccionario de acciones como dato
El servidor SHALL leer y validar `behavior-agent/actions.yaml` al arrancar, con el mismo tratamiento que `policy.yaml`. Si falta, es inválido, repite un id, o el texto o el mensaje de una acción usa parámetros distintos de los declarados, el servidor SHALL no arrancar y el mensaje en español SHALL nombrar el archivo y el problema.

#### Scenario: Parámetro sin declarar
- **WHEN** el mensaje de una acción usa `{metros}` y la acción no declara ese parámetro
- **THEN** el servidor no arranca y el mensaje nombra `actions.yaml` y la acción
