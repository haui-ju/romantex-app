# Tasks

## 1. Esquema `rag`

- [x] 1.1 Reescribir `backend/db/02-rag.sql`: quitar `documentos`; `fragmentos` con `id` identity, `tela_id` FK `ON DELETE CASCADE`, `seccion` NOT NULL con `CHECK`, `contenido`, `embedding vector(1536)` nullable, `tsv` generado y `UNIQUE (tela_id, seccion)`; índices HNSW y GIN, sin el btree de `tela_id`
- [x] 1.2 Agregar al mismo archivo la función y el trigger que dejan `embedding = NULL` si cambia `contenido` y el `embedding` no cambió en la misma sentencia (repetibles: `CREATE OR REPLACE` y `DROP TRIGGER IF EXISTS`)
- [x] 1.3 Actualizar `tests/schema/` (`test_rag_dictionary_schema`, `test_permissions`) al esquema nuevo y confirmar que `test_db_md_schema` pasa contra `db.md`
- [x] 1.4 Pruebas del esquema: `UNIQUE (tela_id, seccion)` rechaza el duplicado; la FK rechaza una tela inexistente; borrar una tela borra su ficha; `id` se asigna solo; el `CHECK` rechaza una sección ajena; `tsv` se calcula solo; un fragmento sin vector se acepta y una consulta de similitud con `embedding IS NOT NULL` no lo devuelve
- [x] 1.5 Pruebas del trigger: cambiar `contenido` deja `NULL`; actualizar otra columna conserva el vector; cambiar `contenido` y `embedding` juntos conserva el vector nuevo

## 2. Paso `reembed`

- [x] 2.1 `embeddings/repository.py`: leer los fragmentos pendientes (todos con `force`) y guardar los vectores comprobando que el texto no cambió; quitar `is_current`, `replace_fragments` y `INSERT_FRAGMENT`
- [x] 2.2 `embeddings/service.py`: `reembed(settings, embed, force)` que calcula en lotes, guarda en una transacción y devuelve cuántos fragmentos calculó; sin pendientes no llama al servicio; ya no importa `catalog`
- [x] 2.3 `steps.py` y `__main__.py`: `Step.REEMBED = "reembed"` en lugar de `embeddings`, opción `--force` solo en ese paso, `todo` en el orden `catalogo`, `reembed`, `diccionario`, `checkpointer`, `verificar`, texto de ayuda y mensaje «reembed: N fragmentos calculados»
- [x] 2.4 Reescribir `tests/embeddings/test_fragments.py` y ajustar `test_steps.py` y `test_cli.py`: ficha insertada por SQL queda con 1536 dimensiones, nada pendiente no llama al servicio, `--force` recalcula todo, una edición de texto recalcula solo ese fragmento, un texto cambiado durante el cálculo no se guarda, sin `EMBEDDING_MODEL` falla nombrando la variable

## 3. `catalogo` transitorio

- [x] 3.1 `catalog/source.py`: quitar `documentos` de las tablas; validar `fragmentos.csv` por columnas mínimas (`tela_id`, `seccion`, `contenido`) y el resto con encabezado exacto
- [x] 3.2 `catalog/repository.py` y `service.py`: quitar `NOT_UPDATED` y `documentos`; cargar los fragmentos como texto con `ON CONFLICT (tela_id, seccion) DO UPDATE … WHERE contenido IS DISTINCT FROM`, después de `telas`
- [x] 3.3 Ajustar `tests/catalog/`: 20 telas y 80 fragmentos sin vector tras `catalogo`; segunda carga idéntica no cambia nada ni los vectores; un texto nuevo en el CSV deja ese fragmento vacío; un CSV sin las columnas mínimas se rechaza nombrando el archivo

## 4. `verificar`

- [x] 4.1 `verification/embeddings.py`: separar `rag.fragmentos` (falla con «N fragmentos sin vector; ejecuta reembed», mide dimensiones solo en los que tienen vector, tabla no vacía) del resto; `verification/counts.py` sin `documentos`
- [x] 4.2 Ajustar `tests/verification/`: con fragmentos vacíos falla nombrando la cantidad y `reembed`; completo pasa

## 5. Documentación y verificación

- [x] 5.1 `backend/README.md`: tabla de pasos con `reembed`, cuándo ejecutarlo (tras insertar o editar fichas; `--force` al cambiar de modelo), que `todo` lo incluye, el aviso de recrear la base local (`./dev.sh reset`) y que el modo CSV es transitorio
- [x] 5.2 `uv run ruff check`, `ruff format --check`, `pyright` y `pytest` limpios, con la suite completa contra la base local (confirmar en el resumen que las pruebas de integración corrieron, no que se omitieron)
- [x] 5.3 Verificación real en `infra/local`: `./dev.sh reset`, `todo`; luego insertar una ficha por SQL, `reembed` y comprobar el vector; editar su texto y comprobar el `NULL`; `reembed` otra vez; confirmar que cambiar un precio en `negocio.variantes` no toca ningún vector
- [x] 5.4 Marcar B3 en `pasos-app.md` (repo del informe) y revisar que `db.md` y el SQL coinciden

## Workflow follow-up

- `/opsx:archive rag-reembed`, y luego proponer el change 3 (`semillas-sql`) en `project/app/data/`.
