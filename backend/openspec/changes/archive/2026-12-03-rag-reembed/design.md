# Design

## Context

Estado actual del backend (B2), leído del código:

- `db/02-rag.sql` define `rag.documentos` (con `hash`) y `rag.fragmentos` con `documento_id`, `tela_id` sin FK y `embedding NOT NULL`.
- El paso `embeddings` lee `documentos.csv` y `fragmentos.csv`, salta las fichas cuyo `hash` y cantidad de fragmentos coinciden, calcula todo en lotes y reemplaza los fragmentos de cada documento (`embeddings/service.py`, `repository.py`).
- `catalogo` carga 8 tablas de `negocio` más `documentos` con upsert (`catalog/`); `verificar` compara los conteos con los CSV y exige 1536 dimensiones (`verification/`).
- Los tests de integración crean el esquema desde los SQL de `backend/db/`; `db.md` ya describe el `rag` nuevo (change `base-viva-documentos`) y `test_db_md_schema` compara columnas y tipos contra él.
- El cliente de OpenAI ya reintenta 2 veces por defecto; el loader no agrega reintentos propios.
- La spec `embeddings` dice que el modelo «no se configura por entorno», pero desde B2 el código lo lee de `EMBEDDING_MODEL` (sin valor por defecto, vía `settings.require`).

Ver `proposal.md` para la motivación.

## Goals / Non-Goals

**Goals:**
- `rag.fragmentos` como única tabla de `rag`, con integridad y trigger, igual que `db.md` §4.2.
- `reembed` que calcule solo lo vacío, con `--force`, sin depender de ningún CSV.
- Que la carga completa (`todo`) siga funcionando con los CSV actuales mientras llegan los changes siguientes, sin dejar código muerto.

**Non-Goals:**
- Semillas SQL, quitar el CSV del loader y renombrar el paquete (changes 3 y 4).
- Un endpoint de alta, ni vectores calculados al guardar.
- Un sistema de migraciones: aún no hay base desplegada; el esquema se recrea.
- Cambiar el diccionario: sus tres tablas siguen con `embedding NOT NULL`.

## Decisions

1. **El esquema se reescribe en `02-rag.sql`, sin migración.** El desarrollo local recrea la base con `./dev.sh reset` (cuesta recalcular 80 vectores). Alternativa descartada: un script `ALTER` para bases ya creadas; no existe ninguna fuera de local y las migraciones llegarán con el despliegue.
2. **Trigger `BEFORE UPDATE OF contenido`**, solo cuando `contenido` cambia **y** quien actualiza no cambió también el `embedding`. Así un texto editado por SQL deja el vector en `NULL`, pero un cálculo que escribe texto y vector juntos (el endpoint de alta futuro) no se anula a sí mismo. El trigger usa `CREATE OR REPLACE` y `DROP TRIGGER IF EXISTS` para que los SQL se puedan repetir. Lo ejecuta `carga` (dueño); `app` solo lee.
3. **`reembed` calcula en una sola corrida y guarda en una sola transacción.** Lee `(id, contenido)` de los vacíos (todos con `--force`), vectoriza todo en lotes con `compute_embeddings` (ya existente) y actualiza con `WHERE id = … AND contenido = …`: si alguien editó el texto mientras se calculaba, ese vector se descarta y el fragmento sigue vacío para la próxima corrida. Conserva la garantía de la spec («sin embeddings parciales»); con `--force` evita mezclar dos modelos. Alternativa descartada: confirmar por lote (reanudable si falla a la mitad); se reconsidera si los volúmenes crecen. Sin bloqueos entre dos `reembed` simultáneos: lo peor es un cálculo repetido.
4. **El paso se llama `reembed`** (reemplaza a `embeddings`) y la opción `--force` existe solo ahí; `todo` no la acepta. `todo` pasa a: `catalogo`, `reembed`, `diccionario`, `checkpointer`, `verificar`. El diccionario conserva su propio cálculo dentro de `diccionario`.
5. **`catalogo` transitorio.** Hasta `semilla-mantenimiento` los CSV siguen siendo la fuente: se deja de cargar `documentos`; `fragmentos.csv` se carga solo con `tela_id`, `seccion` y `contenido` mediante `INSERT … ON CONFLICT (tela_id, seccion) DO UPDATE SET contenido = EXCLUDED.contenido WHERE contenido IS DISTINCT FROM EXCLUDED.contenido`. Un texto nuevo en el CSV dispara el trigger y `reembed` recalcula solo ese. Ese `DO UPDATE` contradice la regla de las semillas (`DO NOTHING`), pero se acepta porque desaparece junto con el CSV. La validación exige encabezado exacto en `negocio` y, en `fragmentos.csv`, al menos esas tres columnas (el CSV conserva `id` y `documento_id` hasta `semillas-sql`). Alternativas descartadas: dejar `documentos` solo para el CSV (contradice el esquema) o cargar con vectores desde `catalogo` (mantiene el cálculo mezclado con la carga).
6. **`verificar` por vacíos.** `rag.fragmentos` se revisa aparte: falla si hay filas con `embedding IS NULL` («N fragmentos sin vector; ejecuta `reembed`»), mide dimensiones solo sobre las que lo tienen y sigue exigiendo que la tabla no esté vacía. Los conteos contra los CSV se mantienen (transitorio) para las 9 tablas que siguen en CSV.
7. **Pruebas contra Postgres real y un embedder falso**, como hoy. Se agregan casos para el trigger (cambia texto → `NULL`; otra columna → se conserva; texto y vector juntos → se conserva), `reembed` (ficha por SQL, nada pendiente, `--force`, texto editado durante el cálculo), restricciones (`UNIQUE`, FK, `CASCADE`, `CHECK`, identidad) y una consulta de similitud que excluye vacíos.

## Risks / Trade-offs

- **Una búsqueda por similitud sin `WHERE embedding IS NOT NULL` podría devolver filas vacías al final** (en un recorrido secuencial, `NULL` ordena último). Hoy no existe la búsqueda; B12 (`nodo-recomendacion`) debe incluir el filtro. Se deja una prueba que lo demuestra.
- **Recrear la base local** descarta los vectores ya pagados (80 fragmentos, centavos). Se avisa en el README y en las tareas.
- **Una falla a mitad de `reembed`** repite el cálculo completo de esa corrida. Con 4 000 textos es poco dinero; se acepta.
- **Código transitorio** (`load_fragments`, validación parcial del CSV, conteos): desaparece en `semilla-mantenimiento`. Queda anotado en el README del loader.
