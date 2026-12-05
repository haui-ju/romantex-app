## 1. Servicio de catálogo fuera de tools

- [x] 1.1 Mover `tools/catalog/` a `assistant/catalog/` (sin la tool) y ajustar imports, nivel en la prueba de arquitectura y comandos en README
- [x] 1.2 Mover las pruebas de `tests/assistant/tools/catalog/` a `tests/assistant/catalog/`

## 2. Una tool por archivo

- [x] 2.1 `tools/base.py` con `announce` y `guarded`, con pruebas (texto y texto + artifact)
- [x] 2.2 Un archivo por tool con su función `tool_*`: `meters_to_yards`, `show_actions`, `query_catalog`, `search_fabrics`, `show_product_cards`, `show_comparison_table`
- [x] 2.3 `registry.py` como único importador; borrar `units.py`, `actions.py`, `fabrics/` e `interface/`
- [x] 2.4 Mover las pruebas a `tests/assistant/tools/test_<nombre>.py`

## 3. Nodos solo para conectar

- [x] 3.1 `agent/nodes/cycle.py` con `node_tool_cycle`; `graph.py` sin helpers
- [x] 3.2 Prueba de arquitectura: solo `registry.py` importa archivos de `tools/`

## 4. Cierre

- [x] 4.1 `PATRON.md` con la convención y el árbol nuevo
- [x] 4.2 Suite verde, `ruff`, `pyright` y eval de SQL en 22/22; corrida real de las tres frases
