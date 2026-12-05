# Patrón del backend

Cómo se organiza el código de `app/`. Cada change nuevo lo sigue; si algo no encaja, se actualiza este archivo en el mismo change.

## Regla principal

**Carpetas por tema, no por capa.** Todo lo de un tema vive junto y cada archivo tiene una sola responsabilidad.

```
app/
├── main.py                 # solo ensambla: create_app(), CORS, routers
├── api/                    # endpoints: lo que el cliente llama por HTTP
│   ├── contract/           # formato de la respuesta: partes del mensaje y eventos del flujo (lo usan varios temas)
│   └── <tema>/             # health, chat, conversations, products, docs
│       ├── router.py       # HTTP
│       ├── schemas.py      # modelos Pydantic de entrada y salida
│       ├── service.py      # lógica
│       └── repository.py   # SQL
├── common/                 # lo compartido: settings, logging, errores, trazas
├── core/                   # configuración de herramientas del servidor
│   └── scalar/             # opciones de Scalar (config.py); su ruta /docs está en api/docs/
├── assistant/              # el cerebro del asistente: cajas con puerta (ver «Cajas del asistente»)
│   ├── intent.py           # Intent, vocabulario compartido
│   ├── llm.py              # crea los modelos y el modelo falso
│   ├── progress.py         # aviso de avance
│   ├── agent/              # el mapa: graph (solo conecta), state, factory, studio
│   │   └── nodes/          # un archivo por nodo: classify, model (consulta y recomendación), budget, history, fixed_reply, moderate, recall, learn, cycle
│   ├── classifier/         # decide la intención (service, models, línea de comandos, evaluation/)
│   ├── catalog/            # texto a SQL (dictionary, generator, service), línea de comandos y evaluation/
│   ├── tools/              # lo que el modelo puede pedir: una tool por archivo, registry.py las conecta
│   ├── sql/                # SQL seguro sin IA: validator, executor y línea de comandos
│   ├── search/             # búsqueda híbrida en las fichas: repository (SQL), service y línea de comandos
│   ├── products/           # variantes por sku para tarjetas y tabla: repository (SQL), service y factory
│   ├── contact/            # derivar a un asesor: resumen de la consulta (summarizer), enlace de WhatsApp (link) y service
│   ├── memory/             # memoria: checkpointer y Store en PostgreSQL (checkpointer), preferencias entre conversaciones (store) y su extracción (extractor, models)
│   ├── cache/              # caché en memoria con expiración (ttl) y la clave normalizada (keys); nivel 0
│   ├── telemetry/          # lo que se mide de una petición: RunRecorder (tokens por modelo y SQL) y el callback que los suma
│   ├── moderation/         # moderar la entrada con la API de OpenAI: service sobre una función `check` y factory
│   └── behavior/           # lee y valida behavior-agent/ (models, actions, reader, prompt)
└── loader/                 # carga y mantenimiento de la base (programa aparte, fuera del servidor)
db/                         # SQL de la estructura (NN-*.sql) y semilla del diccionario (seed/)
behavior-agent/             # datos, no paquete: los prompts (.md), policy.yaml y actions.yaml (junto a app/)
evals/                      # datos de evaluación: intent-cases.yaml, injection-cases.yaml y sql-cases.yaml
```

Dónde va cada cosa: si el cliente lo llama, va en `api/`; si lo usan todos, en `common/`; si es del asistente (agente, comportamiento, clasificador, tools), en `assistant/`. `common/` no es un cajón: un módulo con lógica propia no entra.

## Responsabilidades (equivalencia con NestJS)

| Archivo | NestJS | Hace | No hace |
| --- | --- | --- | --- |
| `router.py` | Controller | Recibe la petición, llama al servicio, devuelve el schema | Lógica, SQL |
| `schemas.py` | DTO | Valida entradas y define salidas con Pydantic v2 | Lógica |
| `service.py` | Service | Reglas y orquestación | HTTP, SQL |
| `repository.py` | Repository | Consultas SQL | Reglas |
| `common/` | Módulo global | Settings, logs, errores | Lógica de un tema |

Las dependencias van en una sola dirección: `router → service → repository`.

## Reglas

| Tema | Regla |
| --- | --- |
| Servicios | Se crean cuando hay lógica real. Nunca vacíos por simetría (sería código muerto) |
| Inyección | Con `Depends()`; así las pruebas sustituyen el servicio, el modelo o la base |
| Tema nuevo | Carpeta nueva en `api/` con `router.py` y `schemas.py`, registrada en `main.py` |
| Nombres | Archivos, carpetas e identificadores en inglés; comentarios y mensajes al usuario en español |
| Modelos | Pydantic v2; sin dicts a mano |
| Tamaño | Un módulo largo que mezcla responsabilidades se parte |

## Cajas del asistente

Cada paquete de `assistant/` es una caja: se usa sin saber cómo está hecha.

1. **Se entra por la puerta.** Lo que otros pueden usar está en su `__init__.py`; fuera de la caja no se importan sus archivos. Dentro, los archivos se importan entre sí con normalidad. Las pruebas sí pueden entrar.
2. **Las dependencias van en un solo sentido:**

```
agent → tools → classifier · catalog → sql · search · products · contact · moderation · memory · behavior → llm · progress · intent · telemetry · cache
```

3. **Una pieza es un archivo** y pasa a carpeta solo cuando crece.
4. **Nombres que se reconocen al importar:** la función que construye una tool lleva el prefijo `tool_` (`tool_show_product_cards`, en `tools/show_product_cards.py`, con el nombre que ve el modelo); la clase de un nodo termina en `Node` (`ClassifyNode`); un ayudante del grafo empieza por `node_` (`node_tool_cycle`). Solo `tools/registry.py` importa las tools; lo repetido de ellas (`announce`, `guarded`) vive en `tools/base.py`.

**Una tool nueva:** archivo `tools/<nombre>.py` con `tool_<nombre>(...)` y una línea en `registry.py`. Si necesita lógica, esa va en su propia caja (como `catalog/`, `search/` o `products/`), no dentro de `tools/`.

`tests/test_architecture.py` comprueba las dos primeras y que ninguna tool importe a otra: si fallan, dice qué import sobra.

| Caja | Puerta |
| --- | --- |
| `agent` | `build_agent`, `build_graph`, `REPLY_NODES`, `TOOLS_NODE` |
| `classifier` | `Classifier`, `build_classifier` |
| `tools` | `build_query_tools`, `build_recommendation_tools`, `SHOW_PRODUCT_CARDS`, `SHOW_COMPARISON_TABLE`, `SHOW_ACTIONS`, `INTERFACE_TOOLS`, `ActionButton` |
| `catalog` | `build_catalog`, `CatalogService`, `CatalogUnavailable` |
| `sql` | `validate`, `execute`, `ValidatedSql`, `QueryResult` y sus errores |
| `search` | `build_search`, `SearchService`, `SearchFilters`, `FabricMatch` |
| `products` | `build_products`, `ProductService`, `ProductCard`, `Comparison`, `ON_SALE`, `CURRENCY` |
| `contact` | `build_contact`, `ContactService`, `ContactLink`, `ContactSummary` |
| `moderation` | `build_moderation`, `ModerationService`, `ModerationUnavailable` |
| `cache` | `TtlCache`, `normalize_key` |
| `telemetry` | `RunRecorder`, `current_recorder`, `UsageCallback`, `QueryRun`, `TokenUsage` |
| `memory` | `build_memory`, `Memory`, `OpenedMemory`, `PreferenceStore`, `build_extractor`, `PreferenceExtractor`, `describe_preferences`, `merge_preferences` |
| `behavior` | `load_behavior`, `Behavior`, `build_system_prompt` y sus modelos |

## Dónde nace cada pieza

| Pieza | Change |
| --- | --- |
| `api/health/`, `api/chat/`, `api/conversations/` (routers y schemas) | B7 |
| `assistant/agent/` (modelo, grafo) y `api/chat/service.py` | B8 |
| `assistant/behavior/` y `behavior-agent/` (prompt, límites, reglas, mensajes) | B9 |
| `assistant/classifier/` y `behavior-agent/classifier-prompt.md` (intención con salida estructurada, `ROUTER_MODEL`) | B11 |
| `assistant/classifier/evaluation/` y `evals/intent-cases.yaml` (acierto del clasificador) | B12 |
| Nodos nuevos en `assistant/agent/`; módulos nuevos (clasificador, tools) en `assistant/` | B11 en adelante |
| Router en `assistant/agent/` (`graph.py`, `state.py`, `progress.py`, `factory.py`) | B13 |
| `assistant/tools/` y `agent/nodes/model.py` (ciclo modelo ⇄ tools) | B14 |
| `behavior-agent/actions.yaml`, `behavior/actions.py` y `tools/show_actions.py` (botones) | B15 |
| `assistant/sql/` (validador y ejecutor de solo lectura) | B16 |
| `assistant/catalog/`, `tools/query_catalog.py`, `behavior-agent/sql-prompt.md` y `evals/sql-cases.yaml` | B17 |
| Cajas con puerta, `agent/nodes/`, `llm.py`, `progress.py`, `intent.py` | `reorganizar-en-cajas` |
| `assistant/search/` (filtros, significado y palabras con RRF) | B18 |
| `tools/search_fabrics.py` y el camino `recommendation` (ciclo propio, prompt propio) | B19 |
| `assistant/products/`, `tools/show_product_cards.py`, `tools/show_comparison_table.py` y el botón con `accion` | B20 |
| Una tool por archivo, `tools/base.py`, `catalog/` fuera de `tools/` y `agent/nodes/cycle.py` | `ordenar-tools-nodos` |
| `assistant/contact/`, `agent/nodes/contact.py`, `behavior-agent/contact-prompt.md` y `WHATSAPP_NUMBER` | B21 |
| `assistant/moderation/`, `agent/nodes/moderate.py`, `agent/nodes/fixed_reply.py`, `evals/injection-cases.yaml` y `MODERATION_MODEL` | B22 |
| `agent/nodes/budget.py` (cupo de tools), `api/chat/trace.py` (traza por paso) y el guardado de respuestas fallidas | `limite-rondas-tools` |
| `assistant/memory/store.py`, `agent/nodes/recall.py` y las tablas del Store en el paso `checkpointer` | B28 |
| `agent/nodes/history.py`, el turno único de `api/chat/` y la consulta obligada en la primera ronda | `backend-solido` |
| `api/products/` (catálogo para la web) y el servicio `imagenes` de `infra/local` | B29 |
| `Dockerfile`, `.dockerignore` y `tests/test_container_files.py` (la imagen: dos etapas, sin root, `HEALTHCHECK`) | B27 |
| `assistant/cache/`, `CachePolicy` en `policy.yaml`, `OPENAI_MAX_RETRIES` y `OPENAI_TIMEOUT_SECONDS`, `build_contact_fallback` y el botón de WhatsApp al fallar | B26 |
| `assistant/telemetry/`, `api/executions/`, `common/request_context.py`, los logs JSON de `common/logging.py`, `LOG_FORMAT` y `pricing` de `policy.yaml` | B25 |
| `assistant/memory/`, `agent/nodes/learn.py`, `behavior-agent/preferences-prompt.md`, el recorte en `agent/nodes/model.py` y el `lifespan` de `main.py` | B23 |
| `api/conversations/` (`repository.py`, `service.py`, `factory.py`) y el guardado en `api/chat/service.py` | B24 |
| `api/contract/` (`parts.py` y `events.py`: partes del mensaje y eventos del flujo) | B10 |
| Reorganización en `api/`, `common/` y `assistant/` | `estructura-api-common` |

## Estado actual

`api/executions/` mide cada respuesta (fila de `chat.ejecuciones`, costo con `pricing` y métricas EMF) sin router: lo usa `api/chat/`. `api/health/`, `api/chat/` y `api/conversations/` tienen `router.py` y `schemas.py`; `api/chat/` suma `service.py` (y guarda lo hablado por un protocolo `MessageStore`); `api/conversations/` suma `repository.py`, `service.py` y `factory.py`; `api/contract/` define las partes del mensaje y los eventos del flujo. El agente vive en `assistant/agent/`: clasifica y sigue uno de cuatro caminos; el de consulta redacta con el modelo y usa las tools de `assistant/tools/`, y contacto y fuera de tema no redactan con un modelo (botón de WhatsApp y texto fijo). Antes de clasificar, un nodo de moderación puede desviar el mensaje a un texto fijo. Su comportamiento está en `assistant/behavior/` + `behavior-agent/`: el grafo no tiene texto propio. `common/` reúne settings, logs (JSON con `request_id`), errores, trazas, los errores de validación en español (`validation.py`). La documentación está en `api/docs/` y las opciones de Scalar en `core/scalar/`. Las carpetas de `tests/` imitan a las de `app/`.
