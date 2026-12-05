# Patrón del backend

Cómo se organiza el código de `app/`. Cada change nuevo lo sigue; si algo no encaja, se actualiza este archivo en el mismo change.

## Regla principal

**Carpetas por tema, no por capa.** Todo lo de un tema vive junto y cada archivo tiene una sola responsabilidad.

```
app/
├── main.py                 # solo ensambla: create_app(), CORS, routers
├── api/                    # endpoints: lo que el cliente llama por HTTP
│   ├── contract/           # formato de la respuesta: partes del mensaje y eventos del flujo (lo usan varios temas)
│   └── <tema>/             # health, chat, conversations, docs
│       ├── router.py       # HTTP
│       ├── schemas.py      # modelos Pydantic de entrada y salida
│       ├── service.py      # lógica
│       └── repository.py   # SQL
├── common/                 # lo compartido: settings, logging, errores, trazas
├── core/                   # configuración de herramientas del servidor
│   └── scalar/             # opciones de Scalar (config.py); su ruta /docs está en api/docs/
├── assistant/              # el cerebro del asistente
│   ├── agent/              # grafo y su estado, armado del agente y modelos (y nodos nuevos)
│   ├── classifier/         # clasifica la intención del mensaje (models, service, línea de comandos)
│   │   └── evaluation/     # mide su acierto a mano (reader, service, report, línea de comandos)
│   ├── behavior/           # lee y valida behavior-agent/ (models, actions, reader, prompt)
│   ├── tools/              # funciones que el modelo puede pedir: un archivo por tool y registry.py
│   ├── sql/                # SQL seguro: validator (qué se acepta), executor (sql_lector) y línea de comandos
│   └── text_to_sql/        # pregunta → diccionario → SQL → filas (dictionary, generator, service, evaluation/)
└── loader/                 # carga y mantenimiento de la base (programa aparte, fuera del servidor)
db/                         # SQL de la estructura (NN-*.sql) y semilla del diccionario (seed/)
behavior-agent/             # datos, no paquete: system-prompt.md, classifier-prompt.md, policy.yaml y actions.yaml (junto a app/)
evals/                      # datos de evaluación: intent-cases.yaml y sql-cases.yaml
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
| `assistant/tools/` y `assistant/agent/data_query.py` (ciclo modelo ⇄ tools) | B14 |
| `behavior-agent/actions.yaml`, `behavior/actions.py` y `tools/actions.py` (botones) | B15 |
| `assistant/sql/` (validador y ejecutor de solo lectura) | B16 |
| `assistant/text_to_sql/`, `tools/catalog.py`, `behavior-agent/sql-prompt.md` y `evals/sql-cases.yaml` | B17 |
| `api/conversations/service.py` y `repository.py` | B24 |
| `api/contract/` (`parts.py` y `events.py`: partes del mensaje y eventos del flujo) | B10 |
| Reorganización en `api/`, `common/` y `assistant/` | `estructura-api-common` |

## Estado actual

`api/health/`, `api/chat/` y `api/conversations/` tienen `router.py` y `schemas.py`; `api/chat/` suma `service.py`; `api/contract/` define las partes del mensaje y los eventos del flujo. El agente vive en `assistant/agent/` (`model.py`, `graph.py`, `data_query.py`, `state.py`, `progress.py`, `factory.py`, `studio.py`): clasifica y sigue uno de cuatro caminos: el de consulta redacta con el modelo y usa las tools de `assistant/tools/`; los otros tres son de relleno. Su comportamiento está en `assistant/behavior/` + `behavior-agent/`: el grafo no tiene texto propio. `common/` reúne settings, logs, errores, trazas, los errores de validación en español (`validation.py`). La documentación está en `api/docs/` y las opciones de Scalar en `core/scalar/`. `api/conversations/` sigue sin servicio: nace en B24. Las carpetas de `tests/` imitan a las de `app/`.
