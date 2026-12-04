## 1. Mover a carpetas por tema

- [x] 1.1 Crear `app/health/`, `app/chat/` y `app/conversations/` (cada una con `__init__.py`) y mover con `mv` el router y los schemas de cada tema a `router.py` y `schemas.py`
- [x] 1.2 Mover `app/api/docs.py` a `app/docs.py`, ajustar los imports relativos de routers y schemas y eliminar `app/api/` completa (incluido `__pycache__`)
- [x] 1.3 Actualizar los imports de `app/main.py` para registrar los routers por tema y el de docs

## 2. Verificación y documentación

- [x] 2.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`) sin editar ninguna prueba, y confirmar con el resumen real que nada se omite
- [x] 2.2 Arrancar con `uv run fastapi dev` y comprobar con `curl` `/health`, `POST /chat`, `GET /conversations/1/messages` y `/docs`
- [x] 2.3 Actualizar «Estado actual» de `backend/PATRON.md` y la tabla «Dónde nace cada pieza» si hace falta
