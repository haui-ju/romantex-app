## Context

- B7 dejó `app/api/routes/{health,chat,conversations}.py`, `app/api/schemas/{health,chat,conversations}.py`, `app/api/docs.py` y `app/main.py`, que importa de ahí; `core/` (settings, logging, errores) está bien ubicado.
- `PATRON.md` define el objetivo: carpetas por tema, `router.py` / `schemas.py` y servicios solo con lógica.
- Las pruebas del servidor viven en `tests/api/` y `tests/core/` y solo importan `app.main` y `app.core.*`, así que no dependen de la ubicación de routers y schemas.

## Goals / Non-Goals

**Goals:**
- Que cada tema reúna sus archivos y que `main.py` solo ensamble.
- Cero cambio de comportamiento, verificado con las pruebas existentes sin editarlas.

**Non-Goals:** servicios y repositorios, mover pruebas, tocar el loader, cambiar rutas o nombres de campos.

## Decisions

**1. Mapa de movimientos (con `mv`, para conservar el historial).**

| Antes | Después |
|---|---|
| `app/api/routes/health.py` | `app/health/router.py` |
| `app/api/schemas/health.py` | `app/health/schemas.py` |
| `app/api/routes/chat.py` | `app/chat/router.py` |
| `app/api/schemas/chat.py` | `app/chat/schemas.py` |
| `app/api/routes/conversations.py` | `app/conversations/router.py` |
| `app/api/schemas/conversations.py` | `app/conversations/schemas.py` |
| `app/api/docs.py` | `app/docs.py` |

Cada carpeta lleva su `__init__.py`; `app/api/` se elimina. Los imports relativos entre router y schemas pasan de `..schemas.x` a `.schemas`.

**2. `main.py` importa los routers por tema:** `from .chat.router import router as chat_router`, y así los demás, y registra los cuatro con `include_router`. Alternativa descartada: reexportar el `router` desde `__init__.py` de cada tema; añade una capa de indirección sin beneficio.

**3. Docs fuera de los temas.** Scalar es transversal (documenta todas las rutas), así que va en `app/docs.py` y no en una carpeta propia: un solo archivo.

**4. Sin `service.py` todavía.** Las tres rutas no tienen lógica. Cada una se queda con su cuerpo actual y la regla de `PATRON.md` («nunca vacíos por simetría») se cumple. `chat/service.py` nace en B8 y `conversations/service.py` y `repository.py` en B24.

**5. Verificación.** Sin editar ninguna prueba: `ruff`, `pyright` y `pytest tests/api tests/core` deben pasar igual que antes; después la suite completa y un arranque real con `fastapi dev` y `curl`.

## Risks / Trade-offs

- **Imports rotos al mover** → pyright y las pruebas los detectan; el arranque real confirma.
- **Colisión de nombres** (`app/chat/` y `chat` como esquema de la base) → son contextos distintos: uno es un paquete Python y el otro un esquema SQL que solo aparece en cadenas.
- **`__pycache__` huérfanos de `app/api/`** → se borra la carpeta completa, no solo los `.py`.

## Migration Plan

1. Crear las carpetas y mover los archivos.
2. Ajustar imports de routers, schemas y `main.py`; borrar `app/api/`.
3. Validar con ruff, pyright, pytest y un arranque real.
4. Actualizar `PATRON.md`.

Reversión: devolver los archivos a `app/api/`; no hay cambio de datos ni de contrato.

## Open Questions

Ninguna. Supuesto: las pruebas se quedan donde están.
