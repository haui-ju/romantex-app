# Design

## Context

Ver `proposal.md`. `rag.fragmentos` ya usa la regla buscada: embedding opcional, trigger que lo vacía al cambiar el texto y `reembed` para los pendientes. El paso `diccionario` lee YAML, saca tipos y valores de la base, calcula embeddings, hace `COMMENT ON` y reemplaza las filas. La recuperación de B17 ordena por embedding y envía todas las columnas de las tablas elegidas. Los SQL de `db/` deben poder repetirse.

## Goals / Non-Goals

**Goals**
- Un solo lugar donde editar y un solo comando después de editar.
- Que una base nueva se arme sola.

**Non-Goals**
- Interfaz de edición, historial de cambios y sincronización entre bases.

## Decisions

**1. Semilla SQL en `backend/db/seed/diccionario-datos.sql`,** generada una vez desde los YAML actuales. Queda fuera de los `NN-*.sql` que ejecuta `init`. `semilla` la corre solo si `diccionario_datos.tablas` está vacía. Alternativa descartada: sembrar con `ON CONFLICT DO NOTHING` en cada corrida, que haría reaparecer lo borrado.

**2. Trigger por tabla,** como el de `rag`: en `tablas` ante cambios de esquema, nombre o descripción; en `columnas` ante nombre, tipo, descripción, valores o sinónimos; en `ejemplos` solo ante la pregunta.

**3. `reembed` hace todo lo posterior a una edición,** en este orden: refrescar tipos y valores (lo que puede vaciar embeddings), calcular pendientes y escribir comentarios. Alternativa descartada: un comando por tarea, que se olvida.

**4. `modo_valores` en la base** reemplaza la clave `values` del YAML; sin ella no se sabría qué columnas listar.

**5. Pendientes y recuperación:** las descripciones editadas llegan al modelo de inmediato, porque se leen en cada pregunta. Una tabla sin embedding sigue siendo elegible (va al final), para que editar su descripción no deje el diccionario «vacío»; un ejemplo sin embedding no se usa hasta `reembed`.

**6. Migración de la base existente:** `03-diccionario-datos.sql` agrega la columna y quita `NOT NULL` de forma repetible. Como las filas actuales no tienen `modo_valores`, la base local se vuelve a sembrar una vez: antes se compara el diccionario con los YAML para no perder ediciones hechas a mano.

**7. `verificar`** deja de leer archivos: compara columnas reales con descritas, comentarios con descripciones, cuenta pendientes y sigue ejecutando los ejemplos con `sql_lector`.

## Risks / Trade-offs

- **Los cambios del diccionario ya no se revisan en git** → es la decisión tomada; los respaldos los conservan.
- **Una edición local no llega a AWS sola** → respaldo y restauración, o repetirla allá; una base nueva solo trae la semilla.
- **La semilla envejece** respecto de la base → solo sirve para bases vacías; se actualiza a mano si conviene.
- **Olvidar `reembed`** deja ejemplos nuevos sin usar → `verificar` lo avisa y el README lo destaca.
- **Un SQL de ejemplo mal escrito en la base** → `verificar` lo ejecuta y nombra la pregunta.

## Migration Plan

1. Esquema y trigger.
2. Semilla y paso `semilla`.
3. `reembed`, `verificar` y recuperación; retirar YAML y paso `diccionario`.
4. Documentos.
5. Aplicar en la base local y verificar.

Reversión: volver al código anterior; la columna nueva y los embeddings opcionales no estorban.
