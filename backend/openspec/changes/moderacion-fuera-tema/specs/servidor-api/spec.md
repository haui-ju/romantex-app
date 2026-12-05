## ADDED Requirements

### Requirement: Modelo de moderación en la configuración
`MODERATION_MODEL` SHALL leerse del entorno o de `backend/.env`, documentarse en `.env.example` y tener por defecto `omni-moderation-latest`. Vacío desactiva la moderación.

#### Scenario: Variable documentada
- **WHEN** se revisa `.env.example`
- **THEN** contiene `MODERATION_MODEL`
