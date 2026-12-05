# Backend

Comandos desde `project/app/backend`. Cómo está ordenado el código: [PATRON.md](PATRON.md).

## Primera vez

```bash
cd ../infra/local && ./dev.sh up && ./dev.sh init && cd ../../backend
uv sync
cp .env.example .env                       # completar claves (base: ../infra/local/.env)
uv run python -m app.loader todo           # usa OpenAI
```

## Día a día

| Comando | Para qué |
| --- | --- |
| `cd ../infra/local && ./dev.sh up` | Encender la base |
| `docker stop romantex-local-db-1` | Apagar la base |
| `uv run fastapi dev` | Servidor en `:8000` (documentación en `/docs`) |
| `uv run langgraph dev` | Ver el grafo en LangGraph Studio |

```bash
curl -N -X POST localhost:8000/chat -H 'content-type: application/json' -d '{"mensaje":"¿Qué telas rojas tienen?"}'
```

## Probar cada pieza

| Comando (`uv run python -m …`) | Para qué | OpenAI |
| --- | --- | :-: |
| `app.assistant.classifier "Quiero cotizar"` | Ver la intención de una frase | Sí |
| `app.assistant.classifier.evaluation` | Acierto del clasificador; con `--casos evals/injection-cases.yaml`, los intentos de inyección de prompt | Sí |
| `app.assistant.sql "SELECT nombre FROM negocio.telas"` | Probar el SQL seguro | No |
| `app.assistant.catalog "¿Qué telas rojas tienen?"` | Pregunta → SQL → filas | Sí |
| `app.assistant.catalog.evaluation` | Acierto del texto a SQL | Sí |
| `app.assistant.search "sofá con gatos"` | Buscar en las fichas. Filtros: `--mascotas --exterior --antimanchas --repele-agua --uso cortinas --familia rojo --precio-max 60 --limite 3` | Sí |

## Logs y métricas
- Cada petición recibe un `request_id` que sale en todas sus líneas de log y en la cabecera `X-Request-Id`.
- `LOG_FORMAT=json` (por defecto) escribe una línea JSON por registro, para CloudWatch; `LOG_FORMAT=text` es legible en la terminal.
- Al terminar cada respuesta se escribe una línea de métricas EMF (`Romantex/Asistente`: latencia, primer texto, tokens, costo y errores) y, con base, una fila en `chat.ejecuciones`. El costo usa los precios de `pricing` en `behavior-agent/policy.yaml`; sin precio queda en NULL.

## Caché y reintentos
- Los resultados de la consulta del catálogo y de la búsqueda de fichas se guardan en memoria 1 h (`cache` en `behavior-agent/policy.yaml`); repetir una pregunta salta el embedding, el SQL y la base (el modelo igual redacta). Con una caché hit, `chat.ejecuciones.desde_cache` queda en `true`.
- Las llamadas a OpenAI reintentan ante errores pasajeros (`OPENAI_MAX_RETRIES`, `OPENAI_TIMEOUT_SECONDS` en `.env`) y los reintentos salen en el log. Si la respuesta falla igual, el cliente recibe el error y el botón de WhatsApp con su mensaje. Para ensayarlo sin gastar: `OPENAI_BASE_URL=http://127.0.0.1:1/v1 uv run fastapi dev`.

- Las preferencias del cliente se guardan entre conversaciones (`chat.store`). Necesitan `EMBEDDING_MODEL` y las tablas (`checkpointer`).

## Catálogo para la web
- `GET /products` (telas a la venta con sus colores) y `GET /products/{sku}` (detalle, ficha, otros colores y créditos). Solo necesitan `DATABASE_URL_APP`.
- En local las URL de imagen son rutas relativas (`imagenes/<SKU>.webp`): `./dev.sh up` las sirve en `http://localhost:8080/`. En AWS la semilla antepone `CDN_BASE_URL`.

## Imagen Docker
- `cd ../infra/local && ./dev.sh up` construye la imagen (`backend/Dockerfile`) y levanta la base y la API en `:8000`. La imagen corre sin root, con `HEALTHCHECK` sobre `/health` y logs JSON.
- `./dev.sh scan` revisa la imagen y el Dockerfile con Trivy (falla con vulnerabilidades altas o críticas que tengan arreglo); `./dev.sh build-arm64` la construye para ARM64 (necesita emulación: el comando sale impreso si falta).
- Prueba de carga con `FAKE_LLM=true` (sin OpenAI ni base): ver [../infra/loadtest/](../infra/loadtest/README.md).

## Base de datos

| Comando (`uv run python -m app.loader …`) | Para qué | OpenAI |
| --- | --- | :-: |
| `reembed` | **Después de editar la base** (`--force`: recalcula todo) | Sí |
| `verificar` | Comprobar que la base esté sana | No |
| `semilla` | Cargar datos iniciales donde esté vacío | No |
| `checkpointer` | Crear tablas de memoria (conversación y preferencias) | No |
| `todo` | Los cuatro | Sí |

| Quiero | Edito en la base |
| --- | --- |
| Precio o stock | `negocio.variantes` |
| Tela nueva | `negocio.telas`, `tela_fibras` (suman 100), `tela_usos`, `variantes` y 4 filas en `rag.fragmentos` |
| Ficha | `rag.fragmentos.contenido` |
| Que entienda una palabra | `diccionario_datos.columnas.sinonimos` |
| Que acierte una pregunta | fila en `diccionario_datos.ejemplos` |

```bash
cd ../infra/local && ./dev.sh reset        # borra la base y empieza de cero
```

## Comportamiento (`behavior-agent/`)

Tras editar: subir `version` en `policy.yaml` y reiniciar el servidor.

| Archivo | Qué es |
| --- | --- |
| `system-prompt.md` | Cómo habla |
| `classifier-prompt.md` | Cómo decide la intención |
| `sql-prompt.md` | Cómo escribe el SQL |
| `recommendation-prompt.md` | Cómo recomienda telas con las fichas |
| `contact-prompt.md` | Cómo resume la consulta para el asesor (el número va en `WHATSAPP_NUMBER`) |
| `preferences-prompt.md` | Cómo extrae las preferencias del cliente (se guardan como datos, no como instrucciones) |
| `actions.yaml` | Botones permitidos |
| `policy.yaml` | Límites, reglas y textos fijos |

## Calidad

| Comando | Para qué |
| --- | --- |
| `uv run pytest` | Pruebas (sin base omite algunas) |
| `uv run ruff check && uv run ruff format --check` | Estilo |
| `uv run pyright` | Tipos |
| `uv tool install pre-commit && pre-commit install --install-hooks` | Revisión automática en cada commit (una vez) |
