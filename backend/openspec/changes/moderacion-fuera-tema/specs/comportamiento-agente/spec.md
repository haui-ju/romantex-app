## ADDED Requirements

### Requirement: Texto del mensaje rechazado como dato
`policy.yaml` SHALL definir en `messages` el texto `moderated_reply`. Si falta o está vacío, el servidor SHALL no arrancar y el mensaje SHALL nombrar `policy.yaml` y el campo. Los textos fijos de las intenciones SHALL llamarse `fixed_replies` y no SHALL llevar marcas de provisionales.

#### Scenario: Falta el texto rechazado
- **WHEN** `policy.yaml` no define `moderated_reply`
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y ese campo

#### Scenario: Respuesta fija definitiva
- **WHEN** se carga la política del repositorio
- **THEN** el texto de `fuera_de_tema` no contiene «provisional»
