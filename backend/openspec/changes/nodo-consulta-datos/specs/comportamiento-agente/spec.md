# Spec Delta

## ADDED Requirements

### Requirement: Prompt del SQL y aviso de consulta como datos
El prompt que genera el SQL SHALL vivir en `behavior-agent/sql-prompt.md`, con el mismo tratamiento que los demás prompts, y `policy.yaml` SHALL definir en `messages` el texto de avance de la consulta. Si falta alguno o está vacío, el servidor SHALL no arrancar y nombrar el archivo.

#### Scenario: Prompt del SQL ausente
- **WHEN** no existe `sql-prompt.md` y se arranca el servidor
- **THEN** el servidor no arranca y el mensaje nombra el archivo
