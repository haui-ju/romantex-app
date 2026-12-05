# Spec Delta

## ADDED Requirements

### Requirement: Errores de validación en español
Un cuerpo rechazado por `POST /chat` SHALL responder 422 con la lista `detail` de FastAPI y cada `msg` en español.

#### Scenario: Mensaje vacío
- **WHEN** se envía `{"mensaje": ""}`
- **THEN** responde 422 y el `msg` dice que no puede estar vacío
