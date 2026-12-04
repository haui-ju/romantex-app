## ADDED Requirements

### Requirement: Prompt del clasificador como dato
El prompt del clasificador de intención SHALL vivir en `backend/behavior-agent/classifier-prompt.md`, con el mismo tratamiento que `system-prompt.md`: se quitan los comentarios HTML antes de usarlo, se valida al arrancar y un cambio surte efecto al reiniciar el servidor. Si el archivo falta o queda vacío, el servidor SHALL no arrancar y el mensaje en español SHALL nombrar el archivo.

#### Scenario: Prompt del clasificador ausente
- **WHEN** no existe `classifier-prompt.md` y se arranca el servidor
- **THEN** el servidor no arranca y el mensaje nombra el archivo

#### Scenario: Archivos válidos
- **WHEN** `system-prompt.md`, `classifier-prompt.md` y `policy.yaml` son válidos
- **THEN** el servidor arranca y el comportamiento cargado incluye el prompt del clasificador

#### Scenario: Reglas de la política solo en el prompt del asistente
- **WHEN** `policy.yaml` define reglas
- **THEN** se agregan al prompt del asistente y no al del clasificador
