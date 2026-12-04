## 1. Mover el código de `app/`

- [x] 1.1 Crear `app/api/`, `app/common/` y `app/assistant/` (con `__init__.py`) y mover con `git mv`: `health/`, `chat/` y `conversations/` a `api/`; `core/*` y `docs.py` a `common/`; `agent/` y `behavior/` a `assistant/`
- [x] 1.2 Corregir los imports de `app/` (`main.py`, routers, `chat/service.py`, `behavior/reader.py`, `agent/model.py`, `studio.py`) y la ruta de `studio.py` en `langgraph.json`; confirmar que `BACKEND_DIR` sigue apuntando a `backend/`

## 2. Alinear las pruebas

- [x] 2.1 Mover `tests/chat/` a `tests/api/chat/`, `tests/core/` a `tests/common/`, `tests/agent/` y `tests/behavior/` a `tests/assistant/`, con sus `__init__.py`
- [x] 2.2 Corregir los imports y las cadenas `"app.…"` (monkeypatch, loggers) de `tests/` sin editar ninguna aserción

## 3. Verificación y documentación

- [x] 3.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`) y confirmar con el resumen real que nada se omite y que el número de pruebas es el mismo que antes (169)
- [x] 3.2 Probar a mano: `uv run fastapi dev` con `curl` a `/health`, `POST /chat` y `/docs`; cargar el grafo con `uv run langgraph dev`; comprobar que `python -m app.loader` sigue respondiendo
- [x] 3.3 Actualizar `backend/PATRON.md` (árbol, tabla «Dónde nace cada pieza», «Estado actual»); el README no menciona rutas de `app/` y no cambia; `pasos-app.md` suma el change a «Ya archivados» al archivarlo
