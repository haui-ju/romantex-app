# Proposal

## Why

Para recomendar («algo para un sofá, tengo gatos») el asistente necesita encontrar telas por lo que dicen sus fichas. `db.md` §4.2 y `solucion.md` §5 definen una búsqueda híbrida: filtros exactos en `negocio`, parecido de significado y palabras exactas en `rag.fragmentos`. Se construye sola, sin agente, para probarla antes de usarla en B19.

## What Changes

- **Nueva caja `assistant/search/`:** recibe una consulta y filtros opcionales y devuelve las mejores telas con su ficha.
- **Dos búsquedas combinadas con RRF:** por significado (embeddings) y por palabras en español (`tsv`).
- **Filtros exactos:** mascotas, exterior, antimanchas, repelente al agua, uso, familia de color y precio máximo por metro, siempre sobre variantes a la venta.
- Las fichas sin vector no participan.
- **Comando para probarla:** `uv run python -m app.assistant.search "consulta" [filtros]`.
- La creación de embeddings pasa a `llm.py`, para que la compartan la consulta al catálogo y la búsqueda.
- **Fuera de alcance:** conectarla al grafo y redactar la recomendación (B19), que el modelo elija los filtros, evaluación de relevancia y tarjetas (B20).

## Capabilities

### New Capabilities
- `busqueda-hibrida`: encontrar telas combinando filtros, significado y palabras sobre las fichas.

### Modified Capabilities
- `calidad-codigo`: la caja nueva entra en el orden de dependencias.

## Impact

- **Código:** nuevo `app/assistant/search/`; cambian `llm.py` y `tools/catalog/factory.py`; `tests/test_architecture.py`; README, `PATRON.md` y `pasos-app.md`.
- **Base de datos y dependencias:** sin cambios; usa el usuario `app`.
- **Costo:** un embedding por búsqueda.
