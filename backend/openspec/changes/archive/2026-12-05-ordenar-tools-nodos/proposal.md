## Why

Las tools y los nodos crecieron sin una regla: `show_product_cards` y `show_comparison_table` comparten archivo, `meters_to_yards` y `show_actions` viven en `units.py` y `actions.py`, `query_catalog` y `search_fabrics` están dentro de carpetas de servicio, y cuatro tools repiten el mismo manejo de errores y aviso de avance. `graph.py` además contiene el cableado del ciclo modelo ⇄ tools. B21 añade otra tool y otro nodo: conviene fijar la estructura antes.

## What Changes

Sin cambios de comportamiento: mismas tools, mismos nombres para el modelo, mismas respuestas.

- **Una tool por archivo** en `assistant/tools/<nombre>.py`, con el nombre que ve el modelo; la función que se importa lleva el prefijo `tool_` (`tool_query_catalog`, `tool_show_product_cards`…).
- **`tools/base.py`** con lo repetido: `guarded` (llamar, capturar el error de un servicio, registrar y devolver un texto «no disponible, no inventes») y `announce` (aviso de avance).
- **`tools/catalog/` pasa a `assistant/catalog/`**: es un servicio (texto a SQL); la tool `query_catalog` queda como su envoltura. Desaparecen `tools/fabrics/` y `tools/interface/`.
- **`registry.py`** es lo único que importa las tools.
- **Nodos:** el ciclo modelo ⇄ tools sale de `graph.py` a `agent/nodes/` como `node_tool_cycle`; `graph.py` solo conecta. Clases de nodo con sufijo `Node`.
- **Convención** escrita en `PATRON.md`: fábricas de tools `tool_<nombre>`, clases de nodo `<Nombre>Node`, ayudantes del grafo `node_<nombre>`.
- La prueba de arquitectura incluye `catalog` entre los niveles.

## Capabilities

### Modified Capabilities
- `calidad-codigo`: estructura de tools y nodos y su convención de nombres.

## Impact

- Código: `assistant/tools/`, `assistant/catalog/` (nueva ubicación), `agent/graph.py`, `agent/nodes/`, `tests/` (rutas de importación) y `tests/test_architecture.py`.
- Documentación: `PATRON.md`, `README.md` (comandos `python -m app.assistant.catalog…`).
- Sin cambios de base, de contrato, de prompts ni de política.
- Fuera de alcance: lógica nueva y el nodo de contacto (B21).
