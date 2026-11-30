# Design

## Context

- Ver `proposal.md` (Why). `infra/local` ya crea la base `romantex`, la extensión `vector`, los esquemas con `carga` como dueño, los usuarios y el `USAGE` sobre los esquemas, y ejecuta `backend/db/NN-*.sql` en orden con el usuario de su primera línea `-- usuario: <nombre>` (`carga` por defecto). Este change entrega esos SQL y el comando de carga.
- `db.md` §4 fija columnas, tipos y restricciones, y §5.2 la matriz de permisos. `data/salida/csv/` trae diez CSV (ocho de `negocio` y dos de `rag` sin embeddings ni `tsv`), con rutas de imagen relativas.
- `rag.fragmentos.embedding` es `NOT NULL` (`db.md` §4.2): un fragmento no puede existir sin su vector.
- El backend es un solo proyecto uv (`pyproject.toml` y `uv.lock`, Python 3.12) que comparte con `contrato-partes` y `api-agente`. El código va en el paquete `app/`; el de este change en `app/carga/`.
- El agente solo ve datos reales: el diccionario describe `v_catalogo`, la única vista que consulta el Text-to-SQL.

## Goals / Non-Goals

**Goals:**
- Que `./dev.sh init` seguido de `python -m app.carga todo` deje la base lista para `api-agente`, de forma repetible.
- Que el SQL sea la única definición de la estructura y coincida con `db.md`, y que una prueba lo compruebe.
- Pagar los embeddings una sola vez por texto.

**Non-Goals:**
- El `Dockerfile` y la API (`api-agente`), el contrato de partes, subir imágenes a S3 y el despliegue en AWS.
- Propagar borrados: la carga agrega y actualiza; para quitar una tela se reinicia la base (`./dev.sh reset`).
- Migraciones de versiones: la estructura se crea con `IF NOT EXISTS`, no se altera tablas existentes.

## Decisions

1. **Cinco archivos SQL por esquema, con un solo dueño.** `01-negocio.sql`, `02-rag.sql`, `03-diccionario-datos.sql`, `04-chat.sql` y `05-permisos.sql`, todos `-- usuario: carga`. Las tablas usan `CREATE TABLE IF NOT EXISTS`, la vista `CREATE OR REPLACE VIEW` y la conversación inicial `INSERT … ON CONFLICT DO NOTHING`. Los ids de `negocio`, `rag.documentos` y `rag.fragmentos` son enteros planos porque vienen del CSV; los de `diccionario_datos` y `chat.mensajes` son identidad. *Alternativa descartada:* un solo archivo grande, porque cada esquema cambia por motivos distintos y los permisos dependen de que todas las tablas existan.

2. **Permisos en un archivo aparte, al final, con privilegios por defecto para el checkpointer.** `05-permisos.sql` da `SELECT` a `app` en `negocio`, `rag` y `diccionario_datos`, `SELECT/INSERT/UPDATE/DELETE` en `chat`, y `SELECT` a `sql_lector` en `negocio`. Además fija `ALTER DEFAULT PRIVILEGES IN SCHEMA chat` (tablas y secuencias) para que las tablas `checkpoint*` que cree `carga` después queden accesibles para `app`. *Alternativa descartada:* dar permisos dentro de cada archivo, porque dispersa la matriz que `db.md` §5.2 concentra en un lugar.

3. **Comando `python -m app.carga` con subcomandos que se pueden repetir:** `catalogo`, `embeddings`, `diccionario`, `checkpointer`, `verificar` y `todo` (en ese orden). Conecta como `carga` con `DATABASE_URL_CARGA`; `verificar` también usa `DATABASE_URL_SQL_LECTOR`. Variables: `OPENAI_API_KEY`, `CDN_BASE_URL` (opcional) y `CATALOGO_DIR` (por defecto `../data/salida`). *Alternativa descartada:* scripts sueltos, porque el orden y las dependencias entre pasos se olvidan.

4. **`catalogo` carga `negocio` y `rag.documentos`; `embeddings` carga `rag.fragmentos`.** Un fragmento no puede existir sin embedding, así que el texto y su vector se escriben juntos. Las tablas de `negocio` se cargan con `COPY` a una tabla temporal y `INSERT … ON CONFLICT DO UPDATE` por su llave primaria, en el orden de dependencia, dentro de una transacción. `catalogo` antepone `CDN_BASE_URL` a `imagen_miniatura_url` e `imagen_url`. En `rag.documentos` el `hash` solo se escribe al crear la fila y nunca se pisa en una actualización: representa el texto con el que se calcularon los embeddings vigentes, y solo `embeddings` lo cambia.

5. **Embeddings con hash por documento.** `rag.documentos.hash` guarda el SHA-256 del texto. `embeddings` compara el hash del CSV con el de la base: si coincide y el documento tiene sus cuatro fragmentos, no hace nada; si cambió o faltan fragmentos, borra los fragmentos de ese documento y los inserta con vectores nuevos, todo en una transacción por documento. Los textos se envían a OpenAI en lotes de 100. El modelo es una constante (`text-embedding-3-small`, 1536 dimensiones), no una variable de entorno, porque cambiarlo obliga a regenerar todo (`db.md`). Antes de escribir se valida la API key.

6. **Diccionario desde YAML y datos reales.** `backend/diccionario/v_catalogo.yaml` trae la descripción de la vista y, por columna, su significado y sinónimos; `ejemplos.yaml` trae las preguntas con su SQL y tablas usadas. Los tipos salen del catálogo de PostgreSQL y los valores cerrados (`familia`, `tono`, `tipo_tejido`, `usos`) se leen de la base para que no se desactualicen. Para conservar embeddings se reutiliza el de una fila existente si sus campos de texto no cambiaron; las filas que ya no están en las definiciones se borran. Solo se documenta `v_catalogo`: es la única vista que consulta el Text-to-SQL y `sql_lector` solo lee `negocio`.

7. **Verificación de ejemplos con `sql_lector`.** `verificar` ejecuta cada SQL de ejemplo con `sql_lector` (solo lectura, 3 s) y exige al menos una fila. Así un ejemplo roto o que toque otro esquema falla antes de llegar al prompt del agente.

8. **Checkpointer con `carga`.** `checkpointer` abre una conexión con `search_path=chat` y ejecuta `setup()` de `langgraph-checkpoint-postgres`; `app` no puede crear tablas (`db.md` §5.2).

9. **Pruebas en dos niveles.** Las unitarias no usan red ni base: validación de CSV, prefijo de URL, lógica de hash con embeddings falsos y lectura de YAML. Las de integración usan el PostgreSQL de `infra/local` y crean una base temporal `romantex_test` con el usuario `admin` (con la extensión, los esquemas y el `USAGE` equivalentes a `infra/init/00-init.sh`); se omiten si la base no responde. Una prueba compara las columnas y tipos creados con `db.md` §4. Los embeddings reales no se prueban automáticamente: se verifican a mano con una API key.

10. **Código legible.** Funciones pequeñas con nombres que se explican, sin comentarios que repitan el código ni código sin uso; la lógica de cada paso vive en su módulo (`catalogo`, `embeddings`, `diccionario`, `checkpointer`, `verificacion`) y el CLI solo despacha.

## Risks / Trade-offs

- [Los SQL y el arranque de `infra` pueden desfasarse (esquemas, `USAGE`)] → la prueba de integración replica el arranque y la verificación final con `dev.sh reset` la confirma sobre la base real.
- [Una variación en el CSV (columna nueva) rompe la carga] → la validación previa compara encabezados con `db.md` y se detiene antes de tocar la base.
- [No se propagan borrados del catálogo] → documentado; `./dev.sh reset` y recargar cubren el caso del prototipo.
- [Fallo de OpenAI a mitad de la carga] → una transacción por documento y por tabla del diccionario: nunca quedan filas parciales; repetir el comando continúa donde quedó.
- [Texto de ficha más corto que lo que sugiere `db.md` (150 a 400 palabras)] → los fragmentos tienen de 60 a 250 palabras; `db.md` ya refleja ese rango.
- [Dos changes del backend crean el mismo `pyproject.toml`] → el primero que se aplique lo crea y el siguiente usa `uv add`.

## Migration Plan

Primer change de base de datos; no hay datos previos. Para volver atrás: `./dev.sh reset` (borra el volumen) o `./dev.sh down`. En AWS, `down.sh` hace el respaldo antes de eliminar la base.

## Open Questions

- ¿Qué imagen corre `carga` como tarea temporal de ECS en AWS? Lo resuelve `despliegue-aws` junto con el `Dockerfile` de `api-agente`; este change no crea el `Dockerfile` para que `dev.sh up` siga levantando solo la base.
