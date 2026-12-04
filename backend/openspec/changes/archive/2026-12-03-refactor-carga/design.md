## Context

`app/carga/` tiene 12 módulos planos (~600 líneas) con nombres en español, `Config` como dataclass, dicts para el YAML y para las filas, y `diccionario.py` (173 líneas) que mezcla modelos, lectura de YAML, consultas a la vista, SQL de guardado y orquestación. Hay 16 archivos de prueba; los de integración usan la base de `infra/local` (`romantex_test`). No hay linter ni verificador de tipos. `ruff` y `pyright` ya están instalados en la máquina, pero no declarados en el proyecto.

## Goals / Non-Goals

**Goals:**
- Estructura por responsabilidad, nombres en inglés, Pydantic v2 en los bordes, `ruff` y `pyright` limpios.
- Diccionario con un YAML por tabla y `COMMENT ON` verificado.
- Mismo comportamiento: las pruebas actuales (traducidas) deben pasar sin cambiar lo que comprueban.

**Non-Goals:**
- Describir más tablas que `negocio.v_catalogo`, cambiar el esquema SQL, CI, Docker o la API.
- Modelar con Pydantic cada fila de CSV: las columnas se descubren de la base (`information_schema`), así que se siguen validando contra ella.

## Decisions

**1. Paquete `app/loader/` con subpaquetes.** Se evita el nombre `loading` (ambiguo) y `seed` (la carga también crea embeddings). Estructura:

```
app/loader/
  __main__.py          # CLI: parser y códigos de salida
  steps.py             # ORDER y run_step (orquestación de pasos)
  settings.py          # LoaderSettings (pydantic-settings)
  errors.py            # excepciones esperadas, un solo lugar
  database/            # connection.py, introspection.py (columnas y llave primaria)
  catalog/             # source.py (CSV), images.py (URL de CDN), repository.py (COPY + upsert), service.py
  embeddings/          # client.py (Embedder, OpenAI), batching.py, repository.py, service.py
  dictionary/          # models.py, reader.py, view_inspector.py, repository.py, comments.py, service.py
  checkpointer/        # setup.py
  verification/        # counts.py, embeddings.py, permissions.py, examples.py, comments.py, service.py
```
Alternativa descartada: dejar el paquete plano y solo traducir nombres; no resuelve `diccionario.py` y el change `contrato-partes` copiaría el mismo estilo.

**2. Pasos del comando en español.** `catalogo`, `embeddings`, `diccionario`, `checkpointer`, `verificar`, `todo` son texto de interfaz y aparecen en el README y en la futura tarea de AWS; se conservan. Internamente un `StrEnum` `Step` los mapea a funciones.

**3. Configuración con `pydantic-settings`.** `LoaderSettings` lee las mismas variables (`DATABASE_URL_CARGA`, `DATABASE_URL_SQL_LECTOR`, `OPENAI_API_KEY`, `CDN_BASE_URL`, `CATALOGO_DIR`) con alias, quita espacios y la barra final de la CDN. `require(*fields)` conserva el mensaje en español y lanza `IncompleteSettings`. Las pruebas pasan un diccionario de entorno con `LoaderSettings.from_env(mapping)` para no tocar `os.environ`.

**4. Diccionario: YAML por tabla, claves en inglés.** `dictionary/tables/negocio.v_catalogo.yaml` y `dictionary/examples.yaml`. Modelos Pydantic con `extra="forbid"`: `TableDefinition` (schema, name, description, columns: `dict[str, ColumnDefinition]`), `ColumnDefinition` (description, synonyms, values: `ValuesMode | None` con `distinct` y `distinct_from_list`) y `ExampleDefinition`. Un validador comprueba que el nombre del archivo sea `<schema>.<name>.yaml`. Los errores de Pydantic se envuelven en `InvalidDictionary` con el nombre del archivo. Los modelos de fila (`TableEntry`, `ColumnEntry`, `ExampleEntry`, con `texto()` → `embedding_text()` y el embedding) son Pydantic también, separados de las definiciones. El texto que se vectoriza no cambia, así que los embeddings guardados siguen vigentes.

**5. `COMMENT ON` desde el YAML.** `dictionary/comments.py` genera `COMMENT ON VIEW|TABLE` y `COMMENT ON COLUMN` con `psycopg.sql` (`Identifier` y `Literal`; `COMMENT ON` no admite parámetros). Se ejecuta en la misma transacción que `guardar`. El tipo de objeto (vista o tabla) se lee de `pg_class.relkind`. `verification/comments.py` compara `obj_description` y `col_description` con el YAML. Alternativa descartada: ponerlos en `db/*.sql`, porque duplicaría la descripción que ya está en el YAML.

**6. Calidad.** `pyproject.toml`: `ruff` con `line-length = 120` y reglas `E, F, I, UP, B, SIM, ANN`; se ignora `ANN401` (el `Any` se usa a propósito en el vector de pgvector y en un validador de pydantic) y `ANN` en `tests/`. `pyright` en modo `standard`; en `tests/` se desactiva `reportOptionalSubscript` porque un `fetchone()` vacío haría fallar la aserción igual. El SQL dinámico (nombres de tablas que salen de constantes) pasa por `database.queries.dynamic_sql`, el único lugar que convierte un `str` en `LiteralString` para psycopg.

**7. Pruebas.** Se renombran y se agrupan en carpetas espejo (`tests/catalog/`, `tests/dictionary/`…) con helpers en `tests/support/` (`database_env.py`, `fakes.py`). Cada prueba conserva lo que comprueba; solo cambia el nombre (en inglés) y el import. Se agregan pruebas de: modelos del diccionario (clave desconocida, nombre de archivo), `COMMENT ON` y su verificación, y `LoaderSettings`.

**8. Migración del comando.** No hay alias `app.carga`: nadie lo usa fuera del README, y mantenerlo contradice el objetivo. README e `infra/local/README.md` se actualizan en el mismo change.

## Risks / Trade-offs

- **Regresión silenciosa al mover SQL** → se mueve el SQL sin reescribirlo y se corre la suite completa contra `romantex_test` más una carga real `todo` con el vectorizador falso comparando conteos (20 telas, 200 variantes, 27 columnas, 22 ejemplos) antes y después.
- **Cambiar claves del YAML invalida hashes** → los embeddings se calculan del texto armado, no del YAML; una prueba compara `embedding_text()` con valores de la versión anterior.
- **`COMMENT ON` requiere ser dueño** → `carga` es dueño de la vista (así lo crea `db/01-negocio.sql`); si falla, el error de PostgreSQL se muestra sin ocultarlo.
- **Reglas de `ruff` demasiado estrictas** → se empieza con el conjunto indicado y se ajusta solo con justificación escrita en `pyproject.toml`.

## Migration Plan

1. Agregar dependencias y configuración de `ruff` y `pyright`.
2. Crear `app/loader/` y mover módulo por módulo (`database`, `settings`, `errors`, `catalog`, `embeddings`, `dictionary`, `checkpointer`, `verification`, `steps`, CLI) con sus pruebas.
3. Mover el diccionario a `dictionary/`.
4. Agregar `COMMENT ON` y su verificación.
5. Borrar `app/carga/` y `diccionario/`, actualizar README, correr suite, `ruff`, `pyright` y una carga completa.

Reversión: el change es solo de código; se revierte con git sin tocar datos (los comentarios de la base son inocuos).

## Open Questions

Ninguna. Supuestos registrados: el paquete se llama `loader`; los pasos del CLI siguen en español; solo se describe `negocio.v_catalogo`.
