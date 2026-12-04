## ADDED Requirements

### Requirement: Longitud máxima del mensaje
`POST /chat` SHALL rechazar con 422 un mensaje cuya longitud supere `limits.max_message_chars` de la política del asistente, con un mensaje en español que indique el máximo, sin llamar al modelo y sin abrir el flujo. Un mensaje de exactamente ese largo SHALL aceptarse.

#### Scenario: Mensaje demasiado largo
- **WHEN** se envía `POST /chat` con un `mensaje` de más caracteres que el máximo
- **THEN** responde 422 con un mensaje en español que dice cuál es el máximo y el modelo no se invoca

#### Scenario: Mensaje en el límite
- **WHEN** se envía `POST /chat` con un `mensaje` de exactamente el máximo de caracteres
- **THEN** responde 200 y el flujo se abre
