# Backend

API y base de datos del asistente de ROMANTEX (FastAPI + LangChain + LangGraph sobre PostgreSQL con pgvector). Requiere Python 3.12 y [uv](https://docs.astral.sh/uv/).

## Antes de empezar

```bash
cd ../infra/local && ./dev.sh up && ./dev.sh init   # base de datos (ver su README)
cd ../../backend
uv sync
cp .env.example .env    # claves de la base en ../infra/local/.env
```

Si la base está vacía, cárgala con el [loader](#loader).

## Servidor

```bash
uv run fastapi dev            # http://127.0.0.1:8000 (con recarga); --port para otro puerto
```

| Ruta | Qué hace |
| --- | --- |
| `GET /health` | `{"estado": "ok"}` |
| `POST /chat` | Responde en streaming (SSE) con el agente; 503 si no está configurado |
| `GET /conversations/1/messages` | Esqueleto: `{"mensajes": []}` (B24 lo hace real) |
| `/docs` | Documentación con Scalar (necesita internet para cargar su JS) |

```bash
curl -N -X POST localhost:8000/chat -H 'content-type: application/json' -d '{"mensaje":"hola"}'
```

La respuesta usa el UI Message Stream Protocol del AI SDK (cabecera `x-vercel-ai-ui-message-stream: v1`); `useChat` la lee sin código propio:

```
data: {"type":"start","messageId":"msg_…"}
data: {"type":"start-step"}
data: {"type":"data-status","data":{"etiqueta":"Entendiendo tu consulta…"},"transient":true}
data: {"type":"text-start","id":"txt_…"}
data: {"type":"text-delta","id":"txt_…","delta":"Hola"}   (uno por trozo)
data: {"type":"text-end","id":"txt_…"}
data: {"type":"finish-step"}
data: {"type":"finish","finishReason":"stop"}
data: [DONE]
```

El agente clasifica la intención y sigue uno de cuatro caminos. El de **consulta** redacta con `ANSWER_MODEL` y puede usar [tools](#tools-del-agente) (todavía no consulta la base); recomendación, contacto y fuera de tema **responden por ahora un texto provisional** de `policy.yaml`.

Si la clasificación falla, el flujo trae `{"type":"error","errorText":"…"}` y cierra con `finish` (`"finishReason":"error"`). De las partes `data-*` definidas en `app/api/contract/` se emiten `data-status` y `data-actions`; tarjetas, tabla y contacto llegan después. Cada petición queda en el log de la terminal.

| Variable (`.env`) | Por defecto | Uso |
| --- | --- | --- |
| `CORS_ORIGIN` | `http://localhost:3000` | Único origen aceptado |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` o `ERROR` |
| `OPENAI_API_KEY`, `ROUTER_MODEL`, `ANSWER_MODEL` | vacías | Clave, modelo que clasifica y modelo que redacta. Sin ellas el servidor arranca, pero `/chat` responde 503 |
| `FAKE_LLM` | `false` | `true`: sin OpenAI; todo es consulta y se responde un texto fijo. Solo para pruebas y ensayos de carga |
| `LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT` | apagado | Trazas de cada ejecución en LangSmith (solo local) |

### Cambiar cómo habla el asistente

El comportamiento vive en `behavior-agent/`, no en el código:

| Archivo | Qué define |
| --- | --- |
| `system-prompt.md` | Quién es, qué puede y no puede hacer y cómo responde. Los comentarios `<!-- -->` no se envían al modelo. La usa el camino de consulta |
| `classifier-prompt.md` | Prompt del clasificador de intención: define `consulta`, `recomendacion`, `contacto` y `fuera_de_tema` con ejemplos |
| `actions.yaml` | Diccionario de acciones: los únicos botones que el agente puede ofrecer |
| `policy.yaml` | Solo lo que es política: `version` (del perfil), `limits.max_message_chars` (largo máximo), `rules` (prohibiciones firmes, se agregan al prompt) y `messages` (`model_error`, el avance `understanding_status` y `placeholder_replies`, la respuesta de cada intención) |

Edita, **reinicia el servidor** (`fastapi dev` no recarga con `.md` ni `.yaml`) y mira el cambio. Si un archivo está mal (falta, está vacío, tiene una clave desconocida o un valor inválido), el servidor no arranca y el error nombra el archivo y el campo. Las reglas orientan al modelo, no lo obligan: la defensa real llega con la moderación (B22).

### Probar el clasificador de intención

Es el primer nodo del grafo. También se prueba aparte, con frases sueltas y OpenAI real (necesita `OPENAI_API_KEY` y `ROUTER_MODEL` en `.env`).

```bash
uv run python -m app.assistant.classifier "¿Qué telas rojas tienen?" "Algo para un sofá, tengo gatos" \
  "Quiero cotizar 200 metros" "¿Quién ganó el mundial?"
# ¿Qué telas rojas tienen? → consulta  ·  … → recomendacion  ·  … → contacto  ·  … → fuera_de_tema
```

### Medir el acierto del clasificador

Clasifica las frases de `evals/intent-cases.yaml` y compara con la intención esperada. Usa OpenAI real y **gasta saldo** (una llamada por frase): se lanza a mano, nunca en CI.

```bash
uv run python -m app.assistant.classifier.evaluation
```

Imprime el modelo, la versión del perfil, el acierto global y por intención y las frases mal clasificadas. Sale con `0` si midió todo (aunque el acierto sea bajo), `1` si alguna llamada falló y `2` si la configuración o el archivo son inválidos.

- **Agregar frases:** una entrada con `phrase` y `expected` en el YAML. No copies los ejemplos de `classifier-prompt.md`.
- **Comparar modelos:** la variable de entorno manda sobre `.env`: `ROUTER_MODEL=gpt-6-luna uv run python -m app.assistant.classifier.evaluation`.

### Tools del agente

Una tool es una función que el modelo puede **pedir**; la ejecuta el grafo y el resultado vuelve al modelo (máximo 3 rondas por mensaje). Hay una de ejemplo, `meters_to_yards`, y la de botones.

```bash
curl -N -X POST localhost:8000/chat -H 'content-type: application/json' -d '{"mensaje":"¿Cuántas yardas son 20 metros?"}'
```

Para agregar otra: un archivo en `app/assistant/tools/` con la función decorada con `@tool`, su schema Pydantic y un docstring que diga **cuándo usarla** (el modelo lo lee); luego súmala a `build_tools` en `registry.py`.

### Botones (diccionario de acciones)

El modelo solo puede ofrecer los botones de `behavior-agent/actions.yaml`, con la tool `show_actions`: elige el `id` y los parámetros, y el texto sale del archivo. Un id inventado o un parámetro inválido se descarta y queda en el log. Los botones llegan después del texto (máximo 3):

```
data: {"type":"data-actions","data":{"botones":[{"etiqueta":"Recomiéndame una tela","prompt":"Quiero que me recomiendes una tela"}]}}
```

Para agregar uno: una entrada en `actions.yaml` (la cabecera explica cada campo), sube `version` en `policy.yaml` y reinicia.

### SQL seguro (todavía sin el modelo)

La pieza que ejecutará el SQL que escriba el modelo (B17). Necesita `DATABASE_URL_SQL_LECTOR` en `.env` y la base levantada y cargada.

```bash
uv run python -m app.assistant.sql "SELECT tela, color, precio_metro FROM negocio.v_catalogo ORDER BY precio_metro LIMIT 5"
# ataques: todos se rechazan
uv run python -m app.assistant.sql "DROP TABLE negocio.telas"
uv run python -m app.assistant.sql "SELECT * FROM chat.mensajes"
uv run python -m app.assistant.sql "SELECT pg_sleep(60)"
```

Dos candados: el **validador** (una sola consulta de lectura, tablas escritas como `negocio.<nombre>`, solo funciones conocidas, `LIMIT` de como máximo 200) y el usuario **`sql_lector`** (sin permiso de escritura ni sobre otros esquemas, y 3 s de tiempo máximo).

### Ver el agente por dentro

| Herramienta | Cómo |
| --- | --- |
| LangSmith | `LANGSMITH_TRACING=true` y la clave en `.env`; reinicia y mira el proyecto `LANGSMITH_PROJECT` |
| LangGraph Studio | `uv run langgraph dev`; abre el enlace «Studio UI» que imprime (pide cuenta de LangSmith) |

## Pruebas y calidad

```bash
uv run pytest                                  # sin base, omite las de integración
uv run ruff check && uv run ruff format --check
uv run pyright
```

| Variable | Uso |
| --- | --- |
| `DB_HOST`, `DB_PORT`, `DB_NAME` | Conexión de las pruebas |
| `DB_<ROL>_USER`, `DB_<ROL>_PASSWORD` | `ROL` = `ADMIN`, `CARGA`, `APP`, `SQL_LECTOR` |
| `REQUIRE_DATABASE=1` | Sin base, falla en vez de omitir |

Las variables mandan sobre `../infra/local/.env`.

## CI

`../.github/workflows/backend.yml`: PRs y pushes a `dev` y `main` que toquen `backend/`, `data/salida/`, `infra/local/init/` o el flujo. Sin secretos de GitHub ni OpenAI.

| Comprobación | Qué hace |
| --- | --- |
| `quality` | ruff, formato y pyright |
| `tests` | pytest contra `pgvector/pgvector:pg17`, con `REQUIRE_DATABASE=1` |
| `secrets` | gitleaks sobre todo el historial |

- **Protección de ramas** (la activas tú): exige `quality`, `tests` y `secrets` en `dev` y `main`.
- **Dependabot** (`../.github/dependabot.yml`): semanal hacia `dev`, `uv` y acciones.

### pre-commit

```bash
# desde project/app/, una sola vez
uv tool install pre-commit
pre-commit install --install-hooks && pre-commit install --hook-type pre-push
pre-commit run --all-files
```

| Hook | Cuándo |
| --- | --- |
| ruff (lint y formato), gitleaks | Cada commit |
| pyright | Antes de cada push |

Versiones: ruff igual a `uv.lock`; gitleaks igual en `.pre-commit-config.yaml` y en `GITLEAKS_VERSION` del flujo.

## Loader

```bash
uv run python -m app.loader todo      # repetible; la semilla solo corre con la base vacía
uv run python -m app.loader <paso>
```

| Paso | Qué hace | OpenAI |
| --- | --- | :-: |
| `semilla` | Ejecuta `../data/salida/sql` (sin vectores), solo si no hay telas | No |
| `reembed` | Vectoriza los fragmentos vacíos (`--force`: todos) | Sí |
| `diccionario` | Diccionario, ejemplos y `COMMENT ON` | Sí |
| `checkpointer` | Tablas de memoria de LangGraph | No |
| `verificar` | Invariantes, vectores, permisos y comentarios | No |
| `todo` | Los cinco, en ese orden | Sí |

### La base es la fuente de verdad

| Quiero… | Hago |
| --- | --- |
| Cambiar precio o stock | `UPDATE negocio.variantes` |
| Agregar una tela | `INSERT` en `telas` sin `id`, luego `tela_fibras` (suman 100), `tela_usos`, `variantes` y 4 fichas en `rag.fragmentos` (`descripcion`, `usos`, `especificaciones`, `cuidado`); después `reembed` y `verificar` |
| Corregir una ficha | `UPDATE` de `contenido`; el vector queda vacío hasta `reembed` |
| Cambiar de modelo | `EMBEDDING_MODEL` y `reembed --force` (otra dimensión: cambia `vector(1536)` en `db/`) |
| Cambiar de CDN | `UPDATE` de `imagen_miniatura_url` e `imagen_url` |

Las fichas no mencionan precio ni stock. Las imágenes no se suben aquí.

### Empezar de cero

```bash
cd ../infra/local && ./dev.sh reset   # borra los datos
cd ../../backend && uv run python -m app.loader todo   # vuelve a pagar los vectores
```
