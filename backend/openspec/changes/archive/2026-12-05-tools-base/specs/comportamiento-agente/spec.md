# Spec Delta

## MODIFIED Requirements

### Requirement: Textos del router en la política
`policy.yaml` SHALL definir en `messages` el texto de avance y una respuesta fija para `recomendacion`, `contacto` y `fuera_de_tema`. Si falta alguno, está vacío o hay una intención desconocida, el servidor SHALL no arrancar y el mensaje en español SHALL nombrar `policy.yaml` y el campo.

#### Scenario: Falta la respuesta de una intención
- **WHEN** `policy.yaml` no define la respuesta de `contacto` y se arranca el servidor
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y ese campo

#### Scenario: Respuesta fija para consulta
- **WHEN** `policy.yaml` define una respuesta fija para `consulta`
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y esa intención

### Requirement: Reglas de la política en el prompt
El prompt del asistente, que reciben los nodos que redactan, SHALL ser el contenido de `system-prompt.md` seguido de las reglas de `policy.yaml` (`rules`), una por línea, en el orden del archivo. Sin reglas, el prompt SHALL ser solo el contenido del archivo.

#### Scenario: Reglas agregadas
- **WHEN** `policy.yaml` define dos reglas
- **THEN** el prompt del asistente contiene el texto del `.md` y las dos reglas, en orden
