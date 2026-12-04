# Patrón del backend

Cómo se organiza el código de `app/`. Cada change nuevo lo sigue; si algo no encaja, se actualiza este archivo en el mismo change.

## Regla principal

**Carpetas por tema, no por capa.** Todo lo de un tema vive junto y cada archivo tiene una sola responsabilidad.

```
app/
├── main.py                 # solo ensambla: create_app(), CORS, routers
├── core/                   # lo compartido: settings, logging, errores
├── <tema>/                 # health, chat, conversations, agent...
│   ├── router.py           # HTTP
│   ├── schemas.py          # modelos Pydantic de entrada y salida
│   ├── service.py          # lógica
│   └── repository.py       # SQL
├── behavior/               # lee y valida behavior-agent/ (models, reader, prompt)
└── loader/                 # carga y mantenimiento de la base (fuera del servidor)
behavior-agent/             # datos, no paquete: system-prompt.md y policy.yaml (junto a app/)
```

## Responsabilidades (equivalencia con NestJS)

| Archivo | NestJS | Hace | No hace |
| --- | --- | --- | --- |
| `router.py` | Controller | Recibe la petición, llama al servicio, devuelve el schema | Lógica, SQL |
| `schemas.py` | DTO | Valida entradas y define salidas con Pydantic v2 | Lógica |
| `service.py` | Service | Reglas y orquestación | HTTP, SQL |
| `repository.py` | Repository | Consultas SQL | Reglas |
| `core/` | Módulo global | Settings, logs, errores | Lógica de un tema |

Las dependencias van en una sola dirección: `router → service → repository`.

## Reglas

| Tema | Regla |
| --- | --- |
| Servicios | Se crean cuando hay lógica real. Nunca vacíos por simetría (sería código muerto) |
| Inyección | Con `Depends()`; así las pruebas sustituyen el servicio, el modelo o la base |
| Tema nuevo | Carpeta nueva con `router.py` y `schemas.py`, registrada en `main.py` |
| Nombres | Archivos, carpetas e identificadores en inglés; comentarios y mensajes al usuario en español |
| Modelos | Pydantic v2; sin dicts a mano |
| Tamaño | Un módulo largo que mezcla responsabilidades se parte |

## Dónde nace cada pieza

| Pieza | Change |
| --- | --- |
| `health/`, `chat/`, `conversations/` (routers y schemas) | B7 |
| `agent/` (modelo, grafo), `chat/service.py` y `chat/sse.py` | B8 |
| `behavior/` y `behavior-agent/` (prompt, límites, reglas, mensajes) | B9 |
| Nodos nuevos en `agent/` | B11 en adelante |
| `conversations/service.py` y `repository.py` | B24 |

## Estado actual

`health/`, `chat/` y `conversations/` tienen `router.py` y `schemas.py`; `chat/` suma `service.py` y `sse.py`. El agente vive en `agent/` (`model.py`, `graph.py`, `studio.py`) y su comportamiento en `behavior/` + `behavior-agent/`: el grafo no tiene texto propio. `docs.py` y `core/` son transversales. `conversations/` sigue sin servicio: nace en B24.
