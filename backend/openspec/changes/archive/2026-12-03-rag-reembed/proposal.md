# Proposal

## Why

El `rag` actual obliga a que cada ficha llegue con su vector ya calculado (`embedding NOT NULL`), y decide qué recalcular con un `hash` que viene de un CSV. Eso impide el modelo de «base viva» acordado en `base-viva-documentos`: insertar una tela y su ficha por SQL, editar un texto o cambiar de modelo, y que el sistema calcule solo lo que falta. Este change deja el esquema `rag` y el cálculo de vectores listos para eso; las semillas SQL y el nuevo flujo de carga llegan en los dos changes siguientes.

## What Changes

- **BREAKING (esquema):** `backend/db/02-rag.sql` elimina `rag.documentos` (y su `hash`). `rag.fragmentos` queda con `id` generado, `tela_id` con FK a `negocio.telas` y `ON DELETE CASCADE`, `seccion` con `CHECK`, `contenido`, `embedding vector(1536)` **nullable** y `tsv` generado, con `UNIQUE (tela_id, seccion)`. Índices HNSW y GIN; ya no hay btree en `tela_id`.
- Un **trigger** deja `embedding = NULL` cuando cambia `contenido`.
- Paso nuevo **`reembed`** (reemplaza a `embeddings`): calcula el vector de los fragmentos con `embedding IS NULL`; `--force` los recalcula todos. Informa cuántos calculó y no falla si no hay pendientes.
- `catalogo` deja de cargar `documentos` y carga los fragmentos desde `fragmentos.csv` solo como texto (`tela_id`, `seccion`, `contenido`), con `embedding` vacío. Es **transitorio**: el CSV desaparece en `semillas-sql` y `semilla-mantenimiento`.
- `verificar` falla si quedan fragmentos sin vector y nombra cuántos.
- La spec `embeddings` dejaba escrito que el modelo «no se configura por entorno»; el código ya lo lee de `EMBEDDING_MODEL` desde B2. Se corrige.
- `backend/README.md` explica qué ejecutar y cuándo; las pruebas cubren el trigger, `reembed`, `--force`, el `UNIQUE`, el `CASCADE` y la búsqueda con filas vacías.

Fuera de alcance: semillas SQL (`semillas-sql`), quitar el CSV del loader (`semilla-mantenimiento`), el endpoint de alta y los vectores del diccionario (siguen `NOT NULL`).

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `esquema-bd`: el esquema `rag` pasa a una tabla, `fragmentos`, con las restricciones nuevas.
- `embeddings`: el vector de un fragmento puede estar vacío hasta `reembed`; se recalcula por vacío o por `--force`, no por `hash`; el modelo sale del entorno.
- `carga-catalogo`: el catálogo ya no carga `documentos`, y las fichas entran como texto sin vector.
- `calidad-codigo`: `reembed` se suma a los nombres de pasos permitidos.

## Impact

- Código: `backend/db/02-rag.sql`, `backend/app/loader/` (`catalog/`, `embeddings/`, `verification/`, `steps.py`, `__main__.py`), tests de `catalog/`, `embeddings/`, `schema/`, `verification/` y `test_steps.py`, y `backend/README.md`.
- Base local: hay que correr `./dev.sh reset` en `infra/local` (el esquema cambia y aún no hay migraciones) y recargar con `todo`; se vuelven a pagar los 80 vectores.
- `data/` no cambia en este change. El change `ci-backend` ya propuesto no se ve afectado.
