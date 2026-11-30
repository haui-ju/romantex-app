# Backend

Base de datos y API del asistente de ROMANTEX. Este README cubre la base de datos y su carga; la API (`api-agente`) y el contrato de las partes (`contrato-partes`) se documentan cuando se construyan.

Requisitos: Python 3.12 y [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

## Base de datos

- `db/NN-*.sql`: tablas, vista, índices y permisos de `db.md`. Los ejecuta `infra/local/dev.sh init` en orden numérico, cada uno con el usuario de su primera línea `-- usuario: <nombre>` (`carga` por defecto). Se pueden ejecutar varias veces.
- `diccionario/`: descripción de la vista `negocio.v_catalogo` (`v_catalogo.yaml`) y ejemplos pregunta → SQL (`ejemplos.yaml`).
- `app/carga/`: comando que llena la base.

## Carga inicial

Con la base levantada y los SQL ejecutados (`cd ../infra/local && ./dev.sh up && ./dev.sh init`):

```bash
export DATABASE_URL_CARGA=postgresql://carga:<clave>@127.0.0.1:5432/romantex
export DATABASE_URL_SQL_LECTOR=postgresql://sql_lector:<clave>@127.0.0.1:5432/romantex
export OPENAI_API_KEY=<tu clave>
uv run python -m app.carga todo
```

| Paso | Qué hace |
|---|---|
| `catalogo` | Carga los CSV de `../data/salida/csv/` en `negocio` y los documentos de `rag`, anteponiendo `CDN_BASE_URL` a las rutas de imagen |
| `embeddings` | Calcula con `text-embedding-3-small` los embeddings de las fichas; solo recalcula las fichas cuyo hash cambió |
| `diccionario` | Carga el diccionario de `v_catalogo` y sus ejemplos, reutilizando los embeddings que no cambiaron |
| `checkpointer` | Crea las tablas de memoria de LangGraph en el esquema `chat` |
| `verificar` | Comprueba conteos, embeddings, permisos y que cada ejemplo del diccionario corre con `sql_lector` |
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
```

Las pruebas de integración usan la base de `infra/local` y crean y borran la base temporal `romantex_test`; si la base no responde, se omiten. Los embeddings se simulan: no hace falta clave de OpenAI.
