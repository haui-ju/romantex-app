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
| `POST /chat` | Esqueleto: respuesta fija (B8 la cambia por el agente) |
| `GET /conversations/1/messages` | Esqueleto: `{"mensajes": []}` (B24 lo hace real) |
| `/docs` | Documentación con Scalar (necesita internet para cargar su JS) |

```bash
curl -X POST localhost:8000/chat -H 'content-type: application/json' -d '{"mensaje":"hola"}'
```

El log de cada petición sale en la terminal. Los campos de `/chat` y del historial son provisionales hasta B10.

| Variable (`.env`) | Por defecto | Uso |
| --- | --- | --- |
| `CORS_ORIGIN` | `http://localhost:3000` | Único origen aceptado |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` o `ERROR` |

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
