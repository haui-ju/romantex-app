# Proposal

## Why

En B17 el modelo escribirá SQL para responder preguntas sobre el catálogo. Ejecutar SQL escrito por un modelo es un riesgo: puede equivocarse o ser engañado para borrar, modificar o leer lo que no debe. `solucion.md` §5 y `db.md` exigen validar el SQL en el código (solo `SELECT`, solo `negocio`, `LIMIT` obligatorio) además de los permisos del usuario `sql_lector`. Se construye y se ataca antes de que el modelo lo use.

## What Changes

- **Validador de SQL:** acepta una sola consulta de lectura sobre tablas y vistas de `negocio`, rechaza todo lo demás con un motivo en español y deja siempre un `LIMIT` de como máximo **200** filas (lo agrega o lo recorta).
- **Ejecutor:** corre solo SQL ya validado, con `sql_lector` (`DATABASE_URL_SQL_LECTOR`), y devuelve columnas y filas.
- **Comando para probarlo:** `uv run python -m app.assistant.sql "SELECT …"`.
- **Pruebas de inyección SQL** contra el validador y contra los permisos de `sql_lector` en la base.
- **Dependencia nueva:** `sqlglot`, para analizar el SQL en lugar de buscar palabras con expresiones regulares.
- **Fuera de alcance:** que el modelo escriba SQL, los reintentos y conectarlo al grafo (B17); cambios en la base.

## Capabilities

### New Capabilities
- `consulta-sql-segura`: qué SQL se acepta, cómo se limita, cómo se ejecuta y qué errores devuelve.

### Modified Capabilities

## Impact

- **Código:** nuevo `backend/app/assistant/sql/`; `common/settings.py` lee `DATABASE_URL_SQL_LECTOR`; `pyproject.toml` y `uv.lock`; README, `PATRON.md` y `pasos-app.md`.
- **Pruebas:** del validador sin base; del ejecutor y de los permisos con la base de pruebas (integración).
- **API, grafo, base de datos y costo de OpenAI:** sin cambios.
