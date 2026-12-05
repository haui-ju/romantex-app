# Spec Delta

## ADDED Requirements

### Requirement: Textos del router en la política
`policy.yaml` SHALL definir en `messages` el texto de avance y una respuesta fija para cada una de las cuatro intenciones. Si falta alguno, está vacío o hay una intención desconocida, el servidor SHALL no arrancar y el mensaje en español SHALL nombrar `policy.yaml` y el campo.

#### Scenario: Falta la respuesta de una intención
- **WHEN** `policy.yaml` no define la respuesta de `contacto` y se arranca el servidor
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y ese campo

## MODIFIED Requirements

### Requirement: Comportamiento en archivos de datos
El comportamiento del asistente SHALL definirse en la carpeta `backend/behavior-agent/`, con el prompt del sistema en `system-prompt.md` y los límites, reglas y mensajes en `policy.yaml`. El código del agente SHALL no contener el texto del prompt ni los mensajes que el cliente ve; SHALL tomarlos de esos archivos.

#### Scenario: Cambiar el tono sin tocar código
- **WHEN** se edita la respuesta de una intención en `policy.yaml` y se reinicia el servidor
- **THEN** el agente responde el texto nuevo, sin cambiar ningún archivo de código

#### Scenario: Comentarios del archivo
- **WHEN** `system-prompt.md` contiene comentarios HTML (`<!-- ... -->`)
- **THEN** el prompt que recibe el modelo no los incluye, y un archivo que solo tiene comentarios se considera vacío

#### Scenario: Sin texto de comportamiento en el código
- **WHEN** se revisa `app/agent/`
- **THEN** no hay un prompt de sistema escrito en el código

### Requirement: Reglas de la política en el prompt
El prompt del asistente, que usarán los nodos que redacten, SHALL ser el contenido de `system-prompt.md` seguido de las reglas de `policy.yaml` (`rules`), una por línea, en el orden del archivo. Sin reglas, el prompt SHALL ser solo el contenido del archivo.

#### Scenario: Reglas agregadas
- **WHEN** `policy.yaml` define dos reglas
- **THEN** el prompt del asistente contiene el texto del `.md` y las dos reglas, en orden

### Requirement: Mismo comportamiento en Studio
LangGraph Studio SHALL usar los mismos archivos de `behavior-agent/` que el servidor.

#### Scenario: Prompt en Studio
- **WHEN** se abre el grafo con `langgraph dev` tras editar `classifier-prompt.md`
- **THEN** la ejecución en Studio clasifica con el prompt nuevo
