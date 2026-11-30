# Proposal

## Why

El asistente responde con datos de la base: el catálogo para el Text-to-SQL, las fichas para la búsqueda por significado y el diccionario para armar el SQL. Hoy `infra/local` crea la base `romantex`, los cuatro esquemas, los usuarios y el acceso a los esquemas, pero no hay ninguna tabla, ni datos, ni embeddings. Sin este change no se puede construir la API (`api-agente`) ni probar nada contra la base. El SQL de las tablas y los permisos por tabla es del backend (`infra` solo lo ejecuta), y la carga con embeddings necesita código del backend porque llama a OpenAI.

## What Changes

- **SQL de la base** en `backend/db/NN-*.sql`, ejecutado por `infra/local/dev.sh init` (y por la tarea de inicialización de AWS), con las tablas, la vista `negocio.v_catalogo`, los índices y los permisos por tabla de `db.md` §4 y §5.2:
  - `negocio`: `tipos_tejido`, `telas`, `fibras`, `tela_fibras`, `usos`, `tela_usos`, `colores`, `variantes` y la vista.
  - `rag`: `documentos` y `fragmentos` (con `vector(1536)`, índice HNSW, `tsv` generado e índice GIN).
  - `diccionario_datos`: `tablas`, `columnas` y `ejemplos`, con índices HNSW.
  - `chat`: `conversaciones` (con la fila `id = 1`), `mensajes` y `ejecuciones`.
  - Permisos por tabla: `app` lee tres esquemas y lee y escribe `chat`; `sql_lector` solo lee `negocio`. Las tablas `checkpoint*` heredan los permisos de `app` mediante privilegios por defecto.
- **Carga inicial** con el usuario `carga`, como comando `python -m app.carga` (Python 3.12, uv):
  - `catalogo`: lee `data/salida/csv/` y llena `negocio` y el texto de `rag` (`documentos` y `fragmentos`), prefijando `CDN_BASE_URL` a las rutas de imagen.
  - `embeddings`: calcula con `text-embedding-3-small` los embeddings de `rag.fragmentos` y del diccionario; no recalcula lo que no cambió (hash del texto).
  - `diccionario`: llena `diccionario_datos` desde definiciones curadas en YAML y datos reales de la base.
  - `checkpointer`: ejecuta `setup()` de `langgraph-checkpoint-postgres` en el esquema `chat`.
  - `todo` y `verificar`: encadenan los pasos y comprueban conteos, embeddings, permisos y que los SQL de ejemplo corren con `sql_lector`.
- **Dependencias y proyecto:** `backend/pyproject.toml` y `uv.lock` (compartidos con los demás changes del backend), Python 3.12.
- **Fuera de alcance:** el `Dockerfile` y la API (`api-agente`), el contrato de las partes (`contrato-partes`), subir imágenes a S3 y el despliegue (`despliegue-aws`).

## Capabilities

### New Capabilities
- `esquema-bd`: tablas, vista, índices y permisos por tabla de los cuatro esquemas, la conversación inicial y las tablas del checkpointer.
- `carga-catalogo`: carga repetible del catálogo (CSV) y del texto de las fichas en `negocio` y `rag`.
- `embeddings`: cálculo y almacenamiento de los embeddings de las fichas y del diccionario, sin recalcular lo que no cambió.
- `diccionario-datos`: diccionario de la vista del catálogo y ejemplos pregunta → SQL validados contra la base.

### Modified Capabilities
<!-- Ninguna: la capacidad `entorno-local` de infra no cambia; solo ejecuta los SQL de este change. -->

## Impact

- **Código nuevo en `backend/`:** `db/` (SQL), `app/carga/` (comando de carga), `diccionario/` (definiciones YAML), `tests/`, `pyproject.toml` y `uv.lock`.
- **Consumidores:** `api-agente` lee estas tablas; `infra` ejecuta `backend/db/*.sql` y, en AWS, corre `carga` en una tarea temporal.
- **Datos de entrada:** `data/salida/csv/` (diez CSV del change archivado `catalogo-demostracion`). Las imágenes se sirven desde S3 + CloudFront y la base solo guarda sus rutas.
- **Dependencias:** psycopg 3, pgvector, openai, langgraph-checkpoint-postgres, PyYAML y pytest.
- **Externo:** API de embeddings de OpenAI (unos 130 textos en total; costo despreciable). Necesita `OPENAI_API_KEY`.
- **Documentación:** `infra/local/README.md` debe mencionar `DATABASE_URL_CARGA`, que usa el comando de carga.
