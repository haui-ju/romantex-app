# comportamiento-agente Specification

## Purpose
El comportamiento del asistente (prompt de sistema, límites, reglas y mensajes) vive en archivos de datos fuera del código, se valida al arrancar y se aplica al reiniciar el servidor.

## Requirements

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
El prompt del asistente, que reciben los nodos que redactan, SHALL ser el contenido de `system-prompt.md` seguido de las reglas de `policy.yaml` (`rules`), una por línea, en el orden del archivo. Sin reglas, el prompt SHALL ser solo el contenido del archivo.

#### Scenario: Reglas agregadas
- **WHEN** `policy.yaml` define dos reglas
- **THEN** el prompt del asistente contiene el texto del `.md` y las dos reglas, en orden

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
- **WHEN** se abre el grafo con `langgraph dev` tras editar `classifier-prompt.md`
- **THEN** la ejecución en Studio clasifica con el prompt nuevo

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

### Requirement: Diccionario de acciones como dato
El servidor SHALL leer y validar `behavior-agent/actions.yaml` al arrancar, con el mismo tratamiento que `policy.yaml`. Si falta, es inválido, repite un id, o el texto o el mensaje de una acción usa parámetros distintos de los declarados, el servidor SHALL no arrancar y el mensaje en español SHALL nombrar el archivo y el problema.

#### Scenario: Parámetro sin declarar
- **WHEN** el mensaje de una acción usa `{metros}` y la acción no declara ese parámetro
- **THEN** el servidor no arranca y el mensaje nombra `actions.yaml` y la acción

### Requirement: Prompt del SQL y aviso de consulta como datos
El prompt que genera el SQL SHALL vivir en `behavior-agent/sql-prompt.md`, con el mismo tratamiento que los demás prompts, y `policy.yaml` SHALL definir en `messages` el texto de avance de la consulta. Si falta alguno o está vacío, el servidor SHALL no arrancar y nombrar el archivo.

#### Scenario: Prompt del SQL ausente
- **WHEN** no existe `sql-prompt.md` y se arranca el servidor
- **THEN** el servidor no arranca y el mensaje nombra el archivo

### Requirement: Prompt de recomendación y aviso de búsqueda como datos
El prompt de recomendación SHALL vivir en `behavior-agent/recommendation-prompt.md`, con el mismo tratamiento que los demás prompts, y `policy.yaml` SHALL definir en `messages` el texto `searching_status`. Si falta alguno o está vacío, el servidor SHALL no arrancar y nombrar el archivo.

#### Scenario: Prompt de recomendación ausente
- **WHEN** no existe `recommendation-prompt.md` y se arranca el servidor
- **THEN** el servidor no arranca y el mensaje nombra el archivo

### Requirement: Prompt y textos de contacto como datos
El prompt que resume la consulta SHALL vivir en `behavior-agent/contact-prompt.md`, con el mismo tratamiento que los demás prompts, y `policy.yaml` SHALL definir en `messages` los textos `contact_status`, `contact_reply`, `contact_button` y `contact_unavailable`. Si falta alguno o está vacío, el servidor SHALL no arrancar y nombrar el archivo.

#### Scenario: Prompt de contacto ausente
- **WHEN** no existe `contact-prompt.md` y se arranca el servidor
- **THEN** el servidor no arranca y el mensaje nombra el archivo

#### Scenario: Falta el texto del botón
- **WHEN** `policy.yaml` no define `contact_button`
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y ese campo

### Requirement: Texto del mensaje rechazado como dato
`policy.yaml` SHALL definir en `messages` el texto `moderated_reply`. Si falta o está vacío, el servidor SHALL no arrancar y el mensaje SHALL nombrar `policy.yaml` y el campo. Los textos fijos de las intenciones SHALL llamarse `fixed_replies` y no SHALL llevar marcas de provisionales.

#### Scenario: Falta el texto rechazado
- **WHEN** `policy.yaml` no define `moderated_reply`
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y ese campo

#### Scenario: Respuesta fija definitiva
- **WHEN** se carga la política del repositorio
- **THEN** el texto de `fuera_de_tema` no contiene «provisional»

### Requirement: Mensajes que ve el modelo y prompt de preferencias como dato
`policy.yaml` SHALL admitir `limits.history_messages` (entero entre 2 y 50, por defecto 10) y `behavior-agent/preferences-prompt.md` SHALL definir cómo se extraen las preferencias. Si el prompt falta o está vacío, o el límite es inválido, el servidor SHALL no arrancar y el mensaje SHALL nombrar el archivo y el campo.

#### Scenario: Falta el prompt de preferencias
- **WHEN** no existe `preferences-prompt.md`
- **THEN** el servidor no arranca y el mensaje nombra ese archivo

#### Scenario: Límite fuera de rango
- **WHEN** `history_messages` vale 1
- **THEN** el servidor no arranca y el mensaje nombra `policy.yaml` y el campo
