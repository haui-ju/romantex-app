## Context

- B8 dejó el prompt como constante `SYSTEM_PROMPT` en `agent/graph.py` (con un comentario que anuncia B9) y el mensaje de error del modelo como constante `MODEL_ERROR_MESSAGE` en `chat/sse.py`. `build_graph(model)` es llamado desde `main.py` y `agent/studio.py`.
- El loader ya usa un patrón para datos en YAML: modelos Pydantic con `extra="forbid"` y un lector (`app/loader/maintenance/dictionary/models.py` y `reader.py`); PyYAML ya es dependencia.
- `core/settings.py` falla al arrancar con `InvalidSettings` y un mensaje en español que nombra la variable; es el precedente para fallar con claridad.
- `PATRON.md`: carpetas por tema, un archivo por responsabilidad, Pydantic v2; `solucion.md` (§14) fija `behavior-agent/` como carpeta de datos, con prompts en `.md` y `policy.yaml`.
- `fastapi dev` recarga solo ante cambios de archivos Python, no de `.md` o `.yaml`: cambiar el comportamiento exige reiniciar.

## Goals / Non-Goals

**Goals:**
- Que cambiar el tono o una regla sea editar un archivo y reiniciar.
- Que un archivo roto impida arrancar, con un mensaje que diga qué archivo y qué campo.
- Que `policy.yaml` contenga solo lo que hoy se usa.

**Non-Goals:** `actions.yaml` (B15), moderación y fuera de tema (B22), recarga en caliente, varios prompts por nodo, varios idiomas, copiar la carpeta a la imagen (B27).

## Decisions

**1. Carpeta y archivos.**
```
backend/behavior-agent/
├── system-prompt.md     # quién es el asistente y cómo habla
└── policy.yaml          # límites, reglas y mensajes
```
No es un paquete de Python (lleva guion y no tiene `__init__.py`). Se ubica con `BACKEND_DIR / "behavior-agent"`, sin variable de entorno: un solo sitio, y las pruebas pasan otra carpeta como parámetro.

**2. `policy.yaml` mínimo.**
```yaml
limits:
  max_message_chars: 1000
rules:
  - Responde siempre en español.
  - ...
messages:
  model_error: No pude generar la respuesta. Inténtalo de nuevo en unos segundos.
```
Cada clave tiene efecto hoy: el límite en `POST /chat`, las reglas en el prompt y el mensaje en el flujo SSE. Claves futuras (acciones, fuera de tema, contacto) las añade el change que las use. Alternativa descartada: definir ya claves para B13 a B22, que quedarían como configuración muerta.

**3. Módulo `app/behavior/`** (un archivo por responsabilidad):
- `models.py`: `Limits`, `Messages`, `Policy` y `Behavior` (prompt + política) con Pydantic v2, `extra="forbid"`, `max_message_chars` entero positivo (`gt=0`, `le=10000`), `rules` como lista de textos no vacíos y `model_error` no vacío.
- `reader.py`: `load_behavior(directory=DEFAULT_BEHAVIOR_DIR) -> Behavior`. Lee los dos archivos, los valida y, ante cualquier problema, lanza `InvalidBehavior` con un mensaje en español que nombra el archivo y el campo (a partir del `ValidationError`, del `yaml.YAMLError` o de `FileNotFoundError`). Un `system-prompt.md` vacío o solo espacios es inválido.
- `prompt.py`: `build_system_prompt(behavior) -> str` = contenido del `.md` + línea en blanco + `Reglas:` y una viñeta por regla (sin la sección si no hay reglas). Se mantiene separado para poder probar la composición sin leer archivos.
- `errors.py`: `InvalidBehavior`. (Un archivo propio, igual que `core/errors.py`.)

**4. Cuándo se carga.** `create_app(settings, behavior=None)` llama a `load_behavior()` si no se le pasa una conducta, y guarda `app.state.behavior`. Un `InvalidBehavior` propaga y el servidor no arranca (igual que `InvalidSettings`). Se carga siempre, aunque no haya clave de OpenAI: el comportamiento forma parte de la configuración del servidor, así que un archivo roto se detecta también con `FAKE_LLM`. Alternativa descartada: cargarlo de forma perezosa en la primera petición, porque el error aparecería a mitad de una conversación.

**5. El grafo recibe el prompt ya construido.** `build_graph(model, system_prompt)`; `agent/graph.py` pierde `SYSTEM_PROMPT`. El nodo `answer` sigue siendo idéntico salvo por la fuente del texto. `main.py` y `studio.py` hacen `build_graph(model, build_system_prompt(behavior))`; `studio.py` llama a `load_behavior()` con los mismos archivos.

**6. Mensaje de error del modelo.** `chat/sse.py` deja de tener la constante: `error_event(message)` pasa a recibir el texto obligatoriamente. `ChatService` se construye con el agente y con `behavior.messages.model_error`, y lo usa al emitir el evento de error. Un test comprueba que el texto viene de la política.

**7. Límite de longitud.** En `chat/router.py` una dependencia `get_behavior(request)` lee `app.state.behavior`; el endpoint compara `len(request.mensaje)` con `limits.max_message_chars` y, si lo supera, lanza `HTTPException(422, "El mensaje es demasiado largo: máximo N caracteres.")` antes de llamar al servicio. Se hace en el router y no en `ChatRequest.max_length` porque el máximo es dinámico (viene del archivo) y no debe fijarse al importar. Alternativa descartada: constante en el schema, que volvería a esconder la regla en el código.

**8. Comentarios en el `.md`.** El lector quita los comentarios HTML antes de validar y de armar el prompt: sirven de nota para quien edita (cabecera con aviso de reiniciar) y no deben gastar tokens ni llegar al modelo. El prompt inicial sigue el esqueleto del perfil de referencia (Qué puedes hacer, Qué no puedes hacer, Cómo responder) y solo promete lo que el asistente hace hoy; `policy.yaml` conserva solo las prohibiciones firmes.

**8b. Valores iniciales.** `system-prompt.md` conserva el sentido del prompt de B8 (asistente web de ROMANTEX, telas, español, breve y amable) con algo más de detalle; `policy.yaml` empieza con `max_message_chars: 1000`, tres o cuatro reglas honestas con lo que el asistente puede hacer hoy (por ejemplo, no inventar precios ni existencias porque aún no consulta el catálogo) y el mensaje de error actual.

**9. Pruebas** (todas con `FAKE_LLM`): lector (válido, YAML inválido, clave desconocida, valor fuera de rango, archivo ausente, prompt vacío, mensajes con el archivo y el campo), prompt (con y sin reglas, orden), arranque con archivos rotos (`create_app` falla), el grafo envía al modelo el prompt compuesto (modelo espía), el límite en `POST /chat` (422, exactamente el máximo y sin llamar al modelo), el mensaje de error desde la política, y una prueba de que los archivos reales de `behavior-agent/` son válidos (evita publicar un archivo roto).

**10. Versión del perfil.** `policy.yaml` lleva `version` (entero ≥ 1, se sube a mano con cada cambio del prompt o de la política). Se registra con `model.with_config(metadata={"profile_version": n})` dentro de `build_graph`, así aparece en la traza de LangSmith sin tocar el código de chat. **Temperatura descartada:** se probó `temperature: 0` con el modelo configurado (`gpt-6-luna`) y OpenAI lo rechazó con error 400 («solo admite el valor por defecto»); un campo que no se usa y que solo puede romper la primera respuesta se quitó. Para estabilizar un modelo de razonamiento la palanca es el esfuerzo de razonamiento, que se decide en B26 junto con `max_reply_tokens`. **Un prompt por tarea, no por modelo:** cuando llegue el clasificador (B11) tendrá su propio archivo en `behavior-agent/`; el mismo trabajo con otro modelo reutiliza el prompt y se vuelve a probar.

## Risks / Trade-offs

- **`fastapi dev` no recarga con `.md` ni `.yaml`** → se documenta: reiniciar el servidor (o guardar un `.py`).
- **Un archivo roto impide el arranque** → es intencional; el mensaje dice dónde está el error. El CI lo atrapa con la prueba de los archivos reales.
- **Imagen de Docker (B27)** → el `Dockerfile` deberá copiar `behavior-agent/`; si no, el contenedor no arranca y lo dice claro. Queda anotado para B27.
- **Reglas de prompt no son garantías** → el prompt orienta, no obliga; la defensa real vive en B22 (moderación y pruebas de inyección). Se documenta para no sobreprometer.
- **`max_message_chars` en caracteres, no tokens** → alcanza para acotar el costo; un conteo de tokens sería sobreingeniería ahora.

## Migration Plan

1. Crear `behavior-agent/` con los dos archivos y el módulo `app/behavior/` con sus pruebas.
2. Cambiar `build_graph`, `main.py`, `studio.py`, `chat/sse.py` y `chat/service.py`.
3. Límite en `chat/router.py`.
4. Verificación completa y prueba a mano: cambiar el `.md`, reiniciar y ver el cambio de tono (con OpenAI real y en LangSmith).
5. README, `PATRON.md` y `pasos-app.md`.

Reversión: restaurar las constantes de B8 y borrar `behavior-agent/` y `app/behavior/`; no hay datos ni esquema.

## Open Questions

Ninguna. Supuestos registrados: la carpeta se ubica por ruta fija junto al backend; el límite se mide en caracteres; el prompt se compone como `.md` + `Reglas:` con viñetas; la recarga en caliente queda fuera.
