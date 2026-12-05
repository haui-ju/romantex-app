## ADDED Requirements

### Requirement: Acciones del frontend
Una acción SHALL poder definir `frontend_action` en lugar de `prompt`: el nombre de un método del frontend que se ejecuta con los parámetros de la acción. Cada acción SHALL tener exactamente uno de los dos. El diccionario SHALL incluir `show_detail` (acción del frontend `ver_detalle` con el parámetro de texto `sku`) y `compare_fabrics` (mensaje que pide comparar telas, con el parámetro de texto `fabrics`).

#### Scenario: Acción con método del frontend
- **WHEN** el modelo pide `show_detail` con `sku` igual a `CHN-PRE-RUBI`
- **THEN** el botón lleva la acción `ver_detalle` con el parámetro `sku` y ningún `prompt`

#### Scenario: Prompt y método a la vez
- **WHEN** una acción define `prompt` y `frontend_action`
- **THEN** el servidor no arranca y el mensaje nombra `actions.yaml` y la acción

#### Scenario: Ninguno de los dos
- **WHEN** una acción no define `prompt` ni `frontend_action`
- **THEN** el servidor no arranca y el mensaje nombra `actions.yaml` y la acción
