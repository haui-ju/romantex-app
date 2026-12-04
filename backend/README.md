# Backend

Base de datos y API del asistente de ROMANTEX. Este README cubre la base de datos y su carga; la API (`api-agente`) y el contrato de las partes (`contrato-partes`) se documentan cuando se construyan.

Requisitos: Python 3.12 y [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

## Base de datos

- `db/NN-*.sql`: tablas, vista, índices y permisos de `db.md`. Los ejecuta `infra/local/dev.sh init` en orden numérico, cada uno con el usuario de su primera línea `-- usuario: <nombre>` (`carga` por defecto). Se pueden ejecutar varias veces.
- `dictionary/`: el diccionario de datos. `tables/<esquema>.<tabla>.yaml` describe una tabla o vista (hoy `negocio.v_catalogo`) y `examples.yaml` trae los ejemplos pregunta → SQL. Las claves están en inglés y los textos en español.
- `app/loader/`: comando que llena la base, un subpaquete por responsabilidad:

| Subpaquete | Responsabilidad |
|---|---|
| `settings.py`, `errors.py`, `steps.py`, `__main__.py` | Configuración (`pydantic-settings`), errores esperados, orden de los pasos y comando |
| `database/` | Conexión, consultas de apoyo y lectura de columnas y llave primaria |
| `catalog/` | Lectura de los CSV, URL de imágenes y carga con `COPY` y upsert |
| `embeddings/` | Cliente de OpenAI, lotes y embeddings de las fichas |
| `dictionary/` | Modelos Pydantic, lectura del YAML, guardado, `COMMENT ON` y embeddings |
| `checkpointer/` | Tablas de memoria de LangGraph |
| `verification/` | Conteos, embeddings, permisos, comentarios y ejemplos |

## Carga inicial

Con la base levantada y los SQL ejecutados (`cd ../infra/local && ./dev.sh up && ./dev.sh init`):

```bash
cp .env.example .env   # una sola vez; completa las claves de infra/local/.env y OPENAI_API_KEY
uv run python -m app.loader todo
```

El comando lee `backend/.env` (ignorado por git). Las variables reales del entorno tienen prioridad sobre el archivo, así que en AWS (donde ECS las inyecta desde SSM) no hace falta ningún `.env`.

| Paso | Qué hace |
|---|---|
| `catalogo` | Carga los CSV de `../data/salida/csv/` en `negocio` y los documentos de `rag`, anteponiendo `CDN_BASE_URL` a las rutas de imagen |
| `embeddings` | Calcula con `text-embedding-3-small` los embeddings de las fichas; solo recalcula las fichas cuyo hash cambió |
| `diccionario` | Carga el diccionario de `v_catalogo` y sus ejemplos, escribe sus descripciones como `COMMENT ON` y reutiliza los embeddings que no cambiaron |
| `checkpointer` | Crea las tablas de memoria de LangGraph en el esquema `chat` |
| `verificar` | Comprueba conteos, embeddings, permisos, que los comentarios de la base coincidan con el YAML y que cada ejemplo corre con `sql_lector` |
| `todo` | Ejecuta los cinco pasos en ese orden |

Todos los pasos se pueden repetir. La carga agrega y actualiza; para quitar datos, `./dev.sh reset` y volver a cargar.

| Variable | Uso |
|---|---|
| `DATABASE_URL_CARGA` | Conexión como `carga` (obligatoria en todos los pasos) |
| `DATABASE_URL_SQL_LECTOR` | Conexión como `sql_lector` (solo `verificar`) |
| `OPENAI_API_KEY` | Clave para los embeddings (`embeddings` y `diccionario`) |
| `CDN_BASE_URL` | Base de las URL de imagen; sin ella se guardan las rutas relativas |
| `CATALOGO_DIR` | Carpeta con `csv/` (por defecto `../data/salida`) |

## Pruebas

```bash
uv run pytest
uv run ruff check && uv run ruff format --check
uv run pyright
```

Las pruebas de integración usan la base de `infra/local` y crean y borran la base temporal `romantex_test`; si la base no responde, se omiten. Los embeddings se simulan: no hace falta clave de OpenAI.

`ruff` (lint y formato) y `pyright` deben terminar sin errores; la configuración está en `pyproject.toml`.
