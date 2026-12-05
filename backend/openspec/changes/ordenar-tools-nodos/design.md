# Design

## Context

Hoy hay 6 tools: `meters_to_yards` (`units.py`), `show_actions` (`actions.py`), `query_catalog` (`catalog/tool.py`), `search_fabrics` (`fabrics/tool.py`), `show_product_cards` y `show_comparison_table` (`interface/tool.py`). Cuatro repiten «llamar al servicio → capturar su error → log → texto de no disponible» y dos repiten el aviso de avance con `get_stream_writer`. `graph.py` define `_add_tool_cycle`.

## Goals / Non-Goals

**Goals**: una estructura que B21 y las siguientes tools sigan sin pensar; quitar lo duplicado.
**Non-Goals**: cambiar lo que hace cualquier tool, prompt o ruta HTTP.

## Decisions

**1. `tools/<nombre>.py` y `tool_<nombre>`.** El archivo lleva el nombre de la tool (la carpeta ya dice «tool»); la función exportada lleva el prefijo para reconocerla al importar.

**2. `catalog/` sale de `tools/`.** Contiene el servicio de texto a SQL, su diccionario, su evaluación y su comando; no es una tool. Sube a `assistant/catalog/`. Nivel de arquitectura 2 (importa `sql`, `llm`, `behavior`), por debajo de `tools`.

**3. `tools/base.py` con dos ayudantes, no un constructor genérico.** `announce(label)` envuelve `get_stream_writer()(Progress(...))`. `guarded(errors, fallback, logger)` es un decorador de la corrutina de la tool: captura los errores indicados, los registra con el logger de la tool y devuelve `fallback`; con `content_and_artifact` el fallback es una tupla, así que acepta `fallback` ya armado. El `StructuredTool.from_function(...)` se deja explícito en cada archivo: ahí está lo propio de cada tool (nombre, descripción, esquema). Alternativa descartada: una `build_tool(...)` con 8 parámetros, que escondería justo lo que se quiere leer.

**4. `node_tool_cycle` en `agent/nodes/`** (archivo `cycle.py`): recibe el builder, el nombre del nodo, el del ToolNode, el modelo, el prompt y las tools. `graph.py` queda sin helpers.

**5. Convención en `PATRON.md`.** Funciones fábrica `tool_*`, clases `*Node`, ayudantes `node_*`.

**6. Hacerlo con las pruebas actuales como red.** Se mueven las pruebas con su código (`tests/assistant/tools/<nombre>/` → `tests/assistant/tools/test_<nombre>.py`, `tests/assistant/catalog/`). Las 511 pruebas deben seguir en verde y el eval de SQL en 22/22.

## Risks / Trade-offs

- **Muchos imports cambian** → la prueba de arquitectura y el linter los detectan; se mueve con `git mv` implícito (mover archivos sin reescribirlos).
- **`guarded` con tuplas** es sutil → se prueba con las dos formas (texto y texto + artifact).
- **Sin cambio de comportamiento** → se comprueba con la suite y una corrida real de las tres frases.

## Migration Plan

1. Mover `catalog/` y ajustar imports.
2. `base.py` y un archivo por tool con su prefijo; `registry.py`.
3. `node_tool_cycle` y `graph.py`.
4. Mover pruebas, `PATRON.md`, README y prueba de arquitectura; suite y eval.

Reversión: revertir el commit; no hay cambios de datos.
