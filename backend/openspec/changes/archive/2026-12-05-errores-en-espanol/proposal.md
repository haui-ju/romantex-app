# Proposal

## Why

Un mensaje vacío devuelve el 422 con el texto en inglés de Pydantic.

## What Changes

- El 422 conserva la forma de FastAPI y su `msg` sale en español.

## Capabilities

### New Capabilities

### Modified Capabilities
- `servidor-api`: idioma de los errores de validación.

## Impact

`app/common/validation.py`, `app/main.py` y una prueba. La forma de la respuesta no cambia.
