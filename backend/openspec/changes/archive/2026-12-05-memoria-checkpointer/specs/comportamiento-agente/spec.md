## ADDED Requirements

### Requirement: Mensajes que ve el modelo y prompt de preferencias como dato
`policy.yaml` SHALL admitir `limits.history_messages` (entero entre 2 y 50, por defecto 10) y `behavior-agent/preferences-prompt.md` SHALL definir cómo se extraen las preferencias. Si el prompt falta o está vacío, o el límite es inválido, el servidor SHALL no arrancar y el mensaje SHALL nombrar el archivo y el campo.

#### Scenario: Falta el prompt de preferencias
- **WHEN** no existe `preferences-prompt.md`
- **THEN** el servidor no arranca y el mensaje nombra ese archivo

#### Scenario: Límite fuera de rango
- **WHEN** `history_messages` vale 1
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y el campo
