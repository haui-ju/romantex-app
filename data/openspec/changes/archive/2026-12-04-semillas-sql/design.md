# Design

## Context

Estado actual de `data/catalogo/`, leído del código:

- `generar.construir` arma en memoria `{tabla: [filas]}` de forma determinista (semilla `20261129` para precio y stock) y `escribir_csv` las guarda; `documentos` lleva `titulo` y `hash` (`fichas.titulo`, `fichas.hash_ficha`) y `fragmentos` lleva `id` y `documento_id`.
- `imagenes.ejecutar` lee `telas`, `colores` y `variantes` de los CSV, genera los WebP, escribe autor, fuente y licencia en cada variante y reescribe `variantes.csv`; después reescribe el manifiesto.
- `manifiesto` calcula conteos, créditos (de `variantes.csv`) y hashes (de `csv/` e `imagenes/`).
- `validar.validar_csv` lee los CSV, comprueba encabezado e integridad; `validar_fichas` revisa documentos, secciones, palabras, texto y hash.
- `salida/` está versionada en git (411 archivos). El loader del backend y sus pruebas leen `salida/csv/` hasta el change 4.
- El esquema `rag` ya es el de `rag-reembed`: solo `fragmentos`, con `id` generado y `embedding` nullable.
- Las tablas de `negocio` tienen `id` sin `identity`; la semilla trae los suyos explícitos.

Ver `proposal.md` para la motivación.

## Goals / Non-Goals

**Goals:**
- Que la salida sean dos archivos SQL que cualquiera pueda leer y ejecutar con `psql`, reproducibles byte a byte.
- Que repetir la semilla nunca pise lo editado en la base.
- Que `generar`, `imagenes`, `manifiesto` y `validar` funcionen sin CSV y sin código muerto.

**Non-Goals:**
- Ejecutar la semilla desde el backend, borrar `salida/csv/` o reorganizar el loader (change 4).
- Renombrar al inglés el paquete `catalogo`: es un refactor aparte. Los archivos nuevos siguen la convención del paquete.
- Agregar PostgreSQL como dependencia de `data/`.

## Decisions

1. **Dos archivos por esquema, no uno por tabla.** `01-negocio.sql` y `02-rag.sql` se ejecutan en ese orden con un solo comando cada uno, y el número refleja la dependencia (los fragmentos necesitan las telas). Cabecera `-- usuario: carga`, la misma convención que `backend/db/` para decir con qué rol se ejecutan.
2. **`ON CONFLICT DO NOTHING` sin objetivo, en todas las tablas** (también en `fragmentos`): sin indicar la columna, ignora cualquier conflicto de llave primaria o de unicidad (`sku`, `codigo`, `(tela_id, color_id)`), que es lo que se quiere. Alternativa descartada: `DO UPDATE` como hacía la carga del CSV; pisaría un precio editado. Se acepta que la semilla **repone lo que se borró**: por eso el backend la ejecutará una sola vez, sobre una base vacía.
3. **Una sentencia `INSERT … VALUES` por tabla**, con una fila por línea. Es legible, el diff de git muestra qué fila cambió y no hace falta `COPY`. Con 200 variantes y 80 fragmentos no hay problema de tamaño.
4. **Literales por tipo de columna.** Texto entre comillas simples con la comilla duplicada; booleanos `true`/`false`; enteros sin comillas; `precio_metro` y `stock_metros` sin comillas (las tablas en memoria los guardan como texto con formato fijo, `12.30`); vacíos del origen como `NULL` donde la columna admite nulos (`martindale_ciclos`). Los textos de las fichas no llevan saltos de línea (se normalizan los espacios), así que no hay escapes especiales.
5. **El SQL se produce como texto puro** (`texto_sql(tablas)` devuelve `{archivo: texto}`) y se escribe aparte. Así `validar` puede comparar lo que hay en disco con lo que se generaría, sin leer el SQL de vuelta ni necesitar un analizador.
6. **`imagenes` reconstruye las tablas y reescribe el SQL.** Con la semilla y la fecha del manifiesto vuelve a llamar a `construir` (determinista), aplica los créditos (los que ya estaban en el manifiesto para las telas que `--telas` no regenera, más los nuevos) y reescribe el SQL y el manifiesto. Los créditos del manifiesto son la fuente de verdad entre corridas; ya no se guardan en una columna de un CSV.
7. **`validar` sin CSV.** Reconstruye las tablas con `construir` más los créditos del manifiesto, compara cada archivo SQL con el texto esperado (y, si difiere, dice que hay que volver a ejecutar `generar`), y mantiene las comprobaciones de integridad sobre las tablas y de las fichas (cuatro secciones en orden, 60 a 250 palabras, texto igual al de las definiciones). Se agrega una comprobación nueva: las fichas no mencionan precio ni stock.
8. **La prueba contra PostgreSQL no vive en `data/`.** `data/` no tiene `psycopg` ni conoce el esquema; agregarlo duplicaría el soporte de pruebas del backend. Aquí se comprueba el formato (solo `INSERT`, todos con `ON CONFLICT DO NOTHING`, comillas escapadas, determinismo) y se verifica a mano contra la base local. La prueba automática (semilla sobre base vacía, doble ejecución, precio editado que sobrevive) la escribe el change 4, que es quien ejecuta la semilla.
9. **`salida/csv/` queda intacto.** Se vuelve obsoleto en cuanto cambien las definiciones. El README de `data/` lo dice, y el change 4 lo borra.

## Pendiente para el change 4 (`semilla-mantenimiento`)

Las tablas de `negocio` guardan `id` sin `identity`: una tela nueva por SQL tendría que inventar su número. El change 4 debe pasar esos `id` a `GENERATED BY DEFAULT AS IDENTITY` (admite los explícitos de la semilla) y alinear cada secuencia con el mayor `id` (`setval`) después de ejecutar la semilla, además de actualizar `db.md`. La semilla de este change solo hace `INSERT` con sus `id` explícitos y no toca secuencias. Se anota en la fila B5 de `pasos-app.md`.

## Risks / Trade-offs

- **Entre este change y el 4, el loader del backend sigue usando los CSV viejos.** Si alguien cambia las definiciones y regenera, el backend no verá el cambio. Es una ventana corta y consciente; la fila B4/B5 de `pasos-app.md` la documenta.
- **`ON CONFLICT DO NOTHING` oculta errores de datos**: una fila con el `sku` repetido se ignora sin avisar. Por eso `validar` comprueba unicidad antes (SKU y pares tela-color) y la prueba manual confirma que los conteos de la base coinciden con el manifiesto.
- **Un archivo SQL grande en git** (unas 300 líneas) genera diffs más ruidosos que un CSV si cambia el orden. El orden es el de las definiciones, que es estable.
