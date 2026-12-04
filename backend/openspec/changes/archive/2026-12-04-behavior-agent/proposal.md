# Proposal

## Why

Hoy la personalidad del asistente vive dentro del código: B8 dejó el prompt de sistema como una constante en `agent/graph.py` y el texto de error del modelo en `chat/sse.py`. Cambiar el tono o una regla exige tocar Python y volver a revisar el código. B9 saca el comportamiento a archivos de datos que se editan sin tocar código, y los valida al arrancar para que un error de escritura se note al instante y no a mitad de una conversación.

## What Changes

- **Carpeta `backend/behavior-agent/`** (datos, no paquete de Python) con:
  - `system-prompt.md`: el prompt del sistema (quién es el asistente y cómo habla).
  - `policy.yaml`: límites, reglas y mensajes del asistente.
- **Carga y validación con Pydantic al arrancar** (módulo nuevo `app/behavior/`): un archivo ausente, mal formado, con una clave desconocida o con un valor inválido impide arrancar el servidor y el mensaje, en español, nombra el archivo y el campo.
- **El nodo del agente deja de tener texto en el código:** el prompt se arma con el `.md` más las `rules` de la política, y el grafo lo recibe ya construido.
- **Contenido de `policy.yaml`** (solo lo que se usa hoy, sin claves de relleno):
  - `limits.max_message_chars`: longitud máxima del mensaje del usuario; `POST /chat` responde 422 en español si se supera.
  - `rules`: lista de reglas que se agregan al final del prompt.
  - `messages.model_error`: el texto que el cliente ve cuando el modelo falla a mitad de respuesta (hoy una constante en `chat/sse.py`).
- **Se aplica al reiniciar el servidor**, sin recompilar ni tocar código; LangGraph Studio usa los mismos archivos.
- **Fuera de alcance:** diccionario de acciones (`actions.yaml`, B15), moderación y respuestas de «fuera de tema» (B22), mensajes de los nodos futuros (B13 en adelante), recarga en caliente, varios idiomas, copiar la carpeta a la imagen de Docker (B27).

## Capabilities

### New Capabilities
- `comportamiento-agente`: el comportamiento del asistente (prompt, límites, reglas y mensajes) vive en archivos de datos, se valida al arrancar y se aplica al reiniciar.

### Modified Capabilities
- `servidor-api`: se añade un requisito de longitud máxima del mensaje en `POST /chat`, tomada de la política.

## Impact

- **Código nuevo:** `backend/app/behavior/` (`models.py`, `reader.py`, `prompt.py`) y `backend/behavior-agent/` (los dos archivos).
- **Código modificado:** `agent/graph.py` (recibe el prompt), `agent/studio.py`, `chat/sse.py` y `chat/service.py` (el mensaje de error viene de la política), `chat/router.py` (límite de longitud) y `main.py` (carga la conducta al arrancar).
- **Dependencias:** ninguna nueva (PyYAML ya está).
- **Pruebas:** nuevas para el lector, el prompt, el límite y el arranque con archivos rotos; las del chat se ajustan a la política. Todo con `FAKE_LLM`, sin red ni clave.
- **Documentación:** README (cómo cambiar el tono), `PATRON.md` y la fila B9 de `pasos-app.md`.
- **Para B27:** la carpeta `behavior-agent/` deberá copiarse a la imagen de Docker; se anota en el design.
