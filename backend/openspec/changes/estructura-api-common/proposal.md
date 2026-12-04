# Proposal

## Why

`app/` mezcla al mismo nivel lo que el cliente llama por HTTP (`health/`, `chat/`, `conversations/`), lo compartido (`core/`, `docs.py`) y los módulos con lógica propia (`agent/`, `behavior/`, `loader/`). A partir de B10 se suman `contract/`, `classifier/` y `tools/`, y sin una separación clara `app/` se vuelve una lista plana difícil de leer. Conviene ordenarlo ahora, mientras el código es pequeño, y que B10 nazca en la estructura nueva.

## What Changes

- **`app/api/`**: agrupa los endpoints. Se mueven `health/`, `chat/` y `conversations/` a `app/api/health/`, `app/api/chat/` y `app/api/conversations/`, cada uno con el mismo contenido (`router.py`, `schemas.py`, y `service.py` / `sse.py` en `chat`).
- **`app/common/`**: lo compartido. `core/` pasa a `common/` (`settings.py`, `logging.py`, `errors.py`, `tracing.py`) y `docs.py` entra ahí.
- **`app/assistant/`**: el cerebro del asistente. `agent/` y `behavior/` pasan a `app/assistant/agent/` y `app/assistant/behavior/`; los módulos que vienen después (clasificador, tools) nacen en esa carpeta.
- **`app/loader/` no se mueve:** es un programa aparte (`python -m app.loader`), no una utilidad; mover su ruta cambiaría el comando, el README y el CI.
- `main.py` solo actualiza imports. `langgraph.json` apunta a la nueva ruta de `studio.py`.
- Las carpetas de `tests/` se alinean con las de `app/` (`tests/api/{chat}`, `tests/common/`, `tests/assistant/{agent,behavior}`); las pruebas HTTP de `tests/api/` se quedan.
- `PATRON.md` y el README reflejan la estructura nueva.
- **Fuera de alcance:** cualquier cambio de rutas HTTP, campos, respuestas, logs, configuración o nombres de loggers; mover `loader/`; código nuevo.

## Capabilities

### New Capabilities
<!-- Ninguna. -->

### Modified Capabilities
- `calidad-codigo`: el requisito «Servidor organizado por tema» pasa a describir la estructura `api/` (endpoints), `common/` (compartido) y `assistant/` (agente y comportamiento).

## Impact

- **Código:** `backend/app/` (carpetas movidas e imports), `backend/tests/` (carpetas movidas e imports de módulos), `langgraph.json`, `PATRON.md`, `README.md`. Sin dependencias nuevas.
- **API y contrato:** sin cambios; `servidor-api` no se toca.
- **Pruebas:** solo cambian rutas de import y de carpeta; ninguna aserción se edita.
- **CI y pre-commit:** sin cambios (`app.main:app` se mantiene).
