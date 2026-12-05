# Proposal

## Why

El diccionario de datos se puede editar en dos lugares: los YAML del código y la base. Al ejecutar el paso `diccionario`, el YAML pisa sin avisar lo editado en la base y borra los ejemplos que solo estaban allí, y un texto editado en la base conserva un embedding calculado para el texto anterior. El catálogo y las fichas ya siguen la regla «la base es la fuente de verdad»; el diccionario debe seguirla también.

## What Changes

- **La base manda:** el diccionario se edita directamente en `diccionario_datos`.
- **Semilla SQL del diccionario** (`db/seed/diccionario-datos.sql`): el paso `semilla` la ejecuta solo si el diccionario está vacío.
- **Embeddings pendientes:** al cambiar un texto, un trigger deja su embedding vacío.
- **Un solo comando después de editar:** `uv run python -m app.loader reembed` actualiza los tipos y valores de ejemplo desde los datos reales, calcula los embeddings pendientes (fichas y diccionario) y escribe los `COMMENT ON`. Queda documentado en el README.
- **Nueva columna** `diccionario_datos.columnas.modo_valores`, que dice cómo obtener los valores de ejemplo de cada columna.
- **BREAKING:** se eliminan los YAML de `dictionary/`, el paso `diccionario` y su lector.
- `verificar` compara el diccionario con las columnas reales de la vista, los comentarios con la base y avisa de embeddings pendientes.
- `db.md` y `solucion.md` se actualizan con la regla nueva.
- **Fuera de alcance:** una pantalla para editar el diccionario, historial de cambios, y llevar ediciones locales a AWS (lo cubren respaldo y restauración).

## Capabilities

### New Capabilities

### Modified Capabilities
- `diccionario-datos`: la base es la fuente de verdad; desaparecen las definiciones en YAML.
- `embeddings`: `reembed` cubre también el diccionario, cuyos embeddings pueden estar vacíos.
- `carga-catalogo`: la semilla incluye el diccionario.
- `esquema-bd`: embeddings opcionales, columna `modo_valores` y trigger en el diccionario.
- `evaluacion-texto-a-sql`: las preguntas no se copian de los ejemplos de la semilla.

## Impact

- **Base:** `db/03-diccionario-datos.sql`, `db/seed/diccionario-datos.sql`.
- **Loader:** `semilla`, `reembed`, `verificar`; se retira el paso `diccionario`.
- **API:** la recuperación del diccionario tolera embeddings pendientes.
- **Documentos:** README, `PATRON.md`, `pasos-app.md`, `../../../db.md`, `../../../solucion.md`.
- **Tu base local:** hay que aplicar el SQL y volver a sembrar el diccionario (cuesta recalcular sus embeddings una vez).
- **Se pierde:** revisar en git los cambios del diccionario.
