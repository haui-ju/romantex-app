## MODIFIED Requirements

### Requirement: Textos del router en la política
`policy.yaml` SHALL definir en `messages` el texto de avance y una respuesta fija para `fuera_de_tema`. Si falta alguno, está vacío o hay una intención desconocida, el servidor SHALL no arrancar y el mensaje en español SHALL nombrar `policy.yaml` y el campo.

#### Scenario: Falta la respuesta de una intención
- **WHEN** `policy.yaml` no define la respuesta de `fuera_de_tema` y se arranca el servidor
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y ese campo

#### Scenario: Respuesta fija para consulta
- **WHEN** `policy.yaml` define una respuesta fija para `consulta`
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y esa intención

#### Scenario: Respuesta fija para recomendación
- **WHEN** `policy.yaml` define una respuesta fija para `recomendacion`
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y esa intención

#### Scenario: Respuesta fija para contacto
- **WHEN** `policy.yaml` define una respuesta fija para `contacto`
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y esa intención

## ADDED Requirements

### Requirement: Prompt y textos de contacto como datos
El prompt que resume la consulta SHALL vivir en `behavior-agent/contact-prompt.md`, con el mismo tratamiento que los demás prompts, y `policy.yaml` SHALL definir en `messages` los textos `contact_status`, `contact_reply`, `contact_button` y `contact_unavailable`. Si falta alguno o está vacío, el servidor SHALL no arrancar y nombrar el archivo.

#### Scenario: Prompt de contacto ausente
- **WHEN** no existe `contact-prompt.md` y se arranca el servidor
- **THEN** el servidor no arranca y el mensaje nombra el archivo

#### Scenario: Falta el texto del botón
- **WHEN** `policy.yaml` no define `contact_button`
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y ese campo
