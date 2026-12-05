## ADDED Requirements

### Requirement: Recorridos en cada cambio
El flujo del frontend SHALL ejecutar los recorridos de Playwright en los mismos eventos que el resto de la verificación.

#### Scenario: Recorrido roto
- **WHEN** un pull request rompe un recorrido
- **THEN** el flujo del frontend falla
