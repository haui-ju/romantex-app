# comportamiento-agente Specification

## Purpose
El comportamiento del asistente (prompt de sistema, límites, reglas y mensajes) vive en archivos de datos fuera del código, se valida al arrancar y se aplica al reiniciar el servidor.

## Requirements

### Requirement: Comportamiento en archivos de datos
El comportamiento del asistente SHALL definirse en la carpeta `backend/behavior-agent/`, con el prompt del sistema en `system-prompt.md` y los límites, reglas y mensajes en `policy.yaml`. El código del agente SHALL no contener el texto del prompt ni los mensajes que el cliente ve; SHALL tomarlos de esos archivos.

#### Scenario: Cambiar el tono sin tocar código
- **WHEN** se edita `system-prompt.md` y se reinicia el servidor
- **THEN** el agente envía al modelo el prompt nuevo y su tono cambia, sin cambiar ningún archivo de código

#### Scenario: Comentarios del archivo
- **WHEN** `system-prompt.md` contiene comentarios HTML (`<!-- ... -->`)
- **THEN** el prompt que recibe el modelo no los incluye, y un archivo que solo tiene comentarios se considera vacío

#### Scenario: Sin texto de comportamiento en el código
- **WHEN** se revisa `app/agent/`
- **THEN** no hay un prompt de sistema escrito en el código

### Requirement: Validación al arrancar
El servidor SHALL leer y validar `system-prompt.md` y `policy.yaml` con modelos Pydantic al arrancar. Si un archivo falta, está vacío, tiene YAML inválido, trae una clave desconocida o un valor fuera de rango, el servidor SHALL no arrancar y SHALL mostrar un mensaje en español que nombre el archivo y el campo.

#### Scenario: Clave desconocida
- **WHEN** `policy.yaml` contiene una clave que el esquema no define y se arranca el servidor
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y esa clave

#### Scenario: Prompt ausente
- **WHEN** no existe `system-prompt.md` y se arranca el servidor
- **THEN** el servidor no arranca y el mensaje nombra el archivo

#### Scenario: Archivos válidos
- **WHEN** ambos archivos son válidos
- **THEN** el servidor arranca y `GET /health` responde

### Requirement: Reglas de la política en el prompt
El prompt que se envía al modelo SHALL ser el contenido de `system-prompt.md` seguido de las reglas de `policy.yaml` (`rules`), una por línea, en el orden del archivo. Sin reglas, el prompt SHALL ser solo el contenido del archivo.

#### Scenario: Reglas agregadas
- **WHEN** `policy.yaml` define dos reglas
- **THEN** el mensaje de sistema que recibe el modelo contiene el texto del `.md` y las dos reglas, en orden

### Requirement: Mensajes del asistente desde la política
El mensaje que el cliente recibe cuando el modelo falla durante la respuesta SHALL provenir de `messages.model_error` de `policy.yaml`.

#### Scenario: Fallo del modelo
- **WHEN** el modelo falla después de empezar a responder
- **THEN** el evento de error del flujo contiene el texto de `messages.model_error`

### Requirement: Versión del perfil
`policy.yaml` SHALL declarar `version`, un entero mayor o igual a 1 que se sube con cada cambio del prompt o de la política. El agente SHALL registrar esa versión como metadato `profile_version` en cada llamada al modelo, de modo que quede en la traza de LangSmith.

#### Scenario: Versión en la traza
- **WHEN** el agente responde con `version: 7` en `policy.yaml`
- **THEN** la llamada al modelo lleva el metadato `profile_version` igual a 7

#### Scenario: Versión inválida
- **WHEN** `version` falta, es 0, negativa o no es un entero
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y el campo `version`

### Requirement: Mismo comportamiento en Studio
LangGraph Studio SHALL usar los mismos archivos de `behavior-agent/` que el servidor.

#### Scenario: Prompt en Studio
- **WHEN** se abre el grafo con `langgraph dev` tras editar `system-prompt.md`
- **THEN** la ejecución en Studio usa el prompt nuevo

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
