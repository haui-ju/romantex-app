# Design

## Context

Ver `proposal.md`. Hoy los círculos nacen de tres piezas mal ubicadas: `build_router_model` vive en `agent/` y lo usa `classifier`; `Progress` vive en `agent/` y lo usan las tools; `Intent` vive en `classifier/` y lo usa `behavior`. La documentación de LangGraph propone identificar estado, nodos, tools y grafo, y aclara que la estructura es un ejemplo. `langgraph.json` apunta a `app/assistant/agent/studio.py`.

## Goals / Non-Goals

**Goals**
- Que cada pieza se use sin conocer su interior y sea fácil de encontrar.
- Que el orden no dependa de la memoria de quien programa.

**Non-Goals**
- Simplificar la lógica, cambiar comportamiento o reorganizar fuera de `app/assistant/`.

## Decisions

**1. Árbol final.**

```
app/assistant/
├── intent.py              # Intent (vocabulario compartido)
├── llm.py                 # crea los modelos y el modelo falso
├── progress.py            # Progress
├── agent/                 # puerta: build_agent, REPLY_NODES, TOOLS_NODE
│   ├── graph.py           # solo conecta
│   ├── state.py
│   ├── factory.py
│   ├── studio.py
│   └── nodes/             # classify.py, data_query.py, placeholder.py
├── classifier/            # puerta: Classifier, build_classifier
│   ├── models.py, service.py, __main__.py
│   └── evaluation/
├── tools/                 # puerta: build_tools, SHOW_ACTIONS, ActionButton
│   ├── registry.py, units.py, actions.py
│   └── catalog/           # puerta: CatalogService, build_catalog, build_query_catalog
│       ├── tool.py, factory.py, service.py, generator.py, dictionary.py, models.py, errors.py, __main__.py
│       └── evaluation/
├── sql/                   # puerta: validate, execute, ValidatedSql, QueryResult y errores
└── behavior/              # puerta: load_behavior, Behavior, Messages, build_system_prompt, InvalidBehavior
```

**2. Mudanzas.**

| Hoy | Queda |
| --- | --- |
| `agent/model.py` | `llm.py` |
| `agent/progress.py` | `progress.py` |
| `classifier/models.py` (`Intent`) | `intent.py`; `Classification` se queda |
| nodos dentro de `agent/graph.py` y `agent/data_query.py` | `agent/nodes/` |
| `tools/catalog.py` | `tools/catalog/tool.py` |
| `text_to_sql/*` | `tools/catalog/*` |
| `tests/assistant/**` | la misma ruta que el código que prueban |

**3. La puerta es el `__init__.py`,** con lo que se usa desde fuera y nada más. Dentro de un paquete los imports entre sus archivos siguen directos. `evaluation/` y `__main__.py` son parte de su caja. Alternativa descartada: carpetas nuevas con otros nombres (`skills/`, `database/`), que mueven más sin ganar claridad.

**4. Las pruebas pueden entrar por dentro:** la regla de la puerta vale para `app/`.

**5. Prueba de arquitectura** en `tests/test_architecture.py`: lee los imports con `ast` y comprueba puertas y niveles. Alternativa descartada: `import-linter`, una dependencia más para dos reglas.

**6. Una pieza es un archivo** hasta que crece: `units.py` y `actions.py` no se vuelven carpetas.

**7. `app/api/` importa solo puertas;** `studio.py` conserva su ruta, así `langgraph.json` no cambia.

## Risks / Trade-offs

- **Un movimiento grande puede romper un import que solo falla al ejecutar** (comandos, Studio) → se ejecutan todos los comandos documentados y se carga el grafo.
- **Las puertas importan en cadena y pueden reintroducir un círculo** → los niveles lo impiden y la prueba lo detecta.
- **Parches de pruebas por ruta** (`monkeypatch` de un módulo) dejan de aplicar si apuntan al lugar viejo → la suite completa y las pruebas sin red lo muestran.
- **Se pierde el rastro en git si se edita a la vez que se mueve** → los archivos se mueven completos y solo cambian sus imports; conviene confirmarlo en un commit aparte.
- **Enlaces de apuntes y documentos quedan viejos** → tarea propia con comprobación de enlaces.

## Migration Plan

1. Prueba de arquitectura (falla al inicio) y piezas compartidas.
2. Nodos, catálogo y puertas.
3. Pruebas en su nuevo lugar.
4. Documentos y verificación.

Reversión: descartar el commit del movimiento; no hay datos ni esquema.
