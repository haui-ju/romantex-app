# Proposal

## Why

El servidor de B7 quedó organizado por capa (`api/routes/`, `api/schemas/`): para tocar un tema como `chat` hay que abrir carpetas distintas, y B8 a B24 van a sumarle servicios, agente y repositorios. `PATRON.md` ya fija la regla (carpetas por tema, un archivo por responsabilidad). Conviene alinear el código ahora, mientras son tres rutas esqueleto, y no después de que haya lógica encima.

## What Changes

- **Mover a carpetas por tema**, sin cambiar comportamiento:
  - `app/health/` con `router.py` y `schemas.py`
  - `app/chat/` con `router.py` y `schemas.py`
  - `app/conversations/` con `router.py` y `schemas.py`
- **`app/docs.py`** (Scalar) sale de `app/api/`, que desaparece.
- `app/main.py` actualiza sus imports; `core/` no cambia.
- **Sin servicios ni repositorios nuevos**: no hay lógica que poner en ellos (nacen en B8 y B24, según `PATRON.md`).
- **`PATRON.md`**: «Estado actual» pasa a decir que el código ya sigue el patrón.
- **Fuera de alcance:** cualquier cambio de rutas, campos, respuestas, logs o configuración; mover el loader; mover las pruebas (quedan en `tests/api/` y `tests/core/`, que prueban la superficie HTTP y la configuración).

## Capabilities

### New Capabilities
<!-- Ninguna. -->

### Modified Capabilities
- `calidad-codigo`: se añade el requisito de que el servidor se organice en carpetas por tema (`router.py`, `schemas.py`, y `service.py` o `repository.py` solo cuando hay lógica o SQL).

## Impact

- **Código:** `backend/app/` (archivos movidos y sus imports) y `backend/PATRON.md`. Sin dependencias nuevas.
- **API y contrato:** sin cambios; el spec `servidor-api` no se toca y sus pruebas deben seguir pasando sin editarse.
- **CI:** sin cambios.
