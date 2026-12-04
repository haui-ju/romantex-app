# Tasks

## 1. Escritor de la semilla

- [x] 1.1 `catalogo/generar.py`: quitar `documentos` y las columnas `id` y `documento_id` de `fragmentos` (queda `tela_id`, `seccion`, `contenido`); reemplazar `ORDEN_CARGA` por el reparto de tablas en `01-negocio.sql` y `02-rag.sql`; quitar `escribir_csv`, `leer_csv` y `_celda`
- [x] 1.2 Crear `catalogo/semilla_sql.py` (y `catalogo/tablas.py` con las columnas, el esquema y el archivo de cada tabla): `literal` por tipo de columna (texto con comillas duplicadas, booleanos, enteros, numéricos sin comillas, `NULL`), `texto_sql(tablas)` que devuelve `{archivo: texto}` con la cabecera `-- usuario: carga` y un `INSERT … ON CONFLICT DO NOTHING` por tabla, y `escribir_sql(tablas, destino)`
- [x] 1.3 `generar()` escribe `salida/sql/` con el escritor nuevo; `catalogo/fichas.py` pierde `titulo` y `hash_ficha`
- [x] 1.4 `generar.aplicar_creditos(tablas, creditos)`: pone autor, fuente y licencia en las variantes de cada tela con crédito
- [x] 1.5 Pruebas (`tests/test_generar.py`, `tests/test_fichas.py`): formato del SQL, escape de comillas, booleanos y numéricos, `NULL`, solo `INSERT` y todos con `ON CONFLICT DO NOTHING`, mismo resultado con la misma semilla, otra semilla cambia precios y stock, encabezados contra `db.md` (en `fragmentos` sin `id`, `embedding` ni `tsv`), 20 telas, 200 variantes y 80 fragmentos

## 2. Imágenes y manifiesto

- [x] 2.1 `catalogo/imagenes.py`: reconstruir las tablas con la semilla y la fecha del manifiesto, conservar los créditos previos de las telas que no se regeneran, aplicar los nuevos y reescribir el SQL y el manifiesto; ya no importa `csv`
- [x] 2.2 `catalogo/manifiesto.py`: conteos y créditos desde las tablas en memoria y hashes de `sql/` e `imagenes/`; la firma recibe las tablas
- [x] 2.3 Pruebas (`tests/test_manifiesto.py`, `tests/test_imagenes.py`): conteos, claves ordenadas, hash de cada SQL, créditos en la semilla y en el manifiesto, créditos previos conservados con `--telas`

## 3. Validación

- [x] 3.1 `catalogo/validar.py`: reemplazar `validar_csv` por la validación de la semilla (archivo ausente, archivo distinto de lo esperado con el mensaje de volver a ejecutar `generar`, integridad referencial, SKU y pares únicos) y adaptar `validar_fichas` (sin documentos ni hash; agrega que no mencione precio ni stock) y `validar_manifiesto`
- [x] 3.2 Pruebas (`tests/test_validar.py`): catálogo completo sin incidencias, SQL editado a mano, SQL ausente, definiciones cambiadas sin regenerar, ficha con precio, imagen faltante, créditos vacíos, hash del manifiesto desactualizado, código de salida de la CLI

## 4. Comandos y documentación

- [x] 4.1 `catalogo/comandos.py` y `__main__.py`: mensajes y ayudas de `generar`, `imagenes`, `validar` y `todo` sin CSV
- [x] 4.2 `data/README.md`: estructura de `salida/` con `sql/`, orden de ejecución, que la semilla no pisa lo editado y repone lo borrado (se ejecuta una vez sobre base vacía), y que `salida/csv/` queda obsoleto hasta el change 4
- [x] 4.3 Corregir el Purpose de `openspec/specs/catalogo-telas` y `fichas-tecnicas` (el sync no lo modifica) para que no mencionen CSV ni `documentos.csv`
- [x] 4.4 Regenerar `salida/sql/` y el manifiesto con `generar` y `validar` (sin tocar las imágenes ya hechas) y comprobar que las imágenes y sus créditos siguen completos

## 5. Verificación

- [x] 5.1 `uv run pytest` en `data/` sin fallos ni omitidas inesperadas
- [x] 5.2 Verificación real contra PostgreSQL con el esquema de `backend/db/` (base de pruebas desechable): ejecutar `01-negocio.sql` y `02-rag.sql` sobre una base vacía y comparar conteos con el manifiesto (20, 200, 80); ejecutarlas otra vez y comprobar que nada cambia; cambiar un precio, repetir la semilla y comprobar que el precio sigue; borrar una variante, repetir y comprobar que se repone
- [x] 5.3 Anotar en la fila B5 de `pasos-app.md` el pendiente del `identity` y las secuencias, y marcar B4 con el avance de este change

## Workflow follow-up

- `/opsx:archive semillas-sql`, y luego proponer el change 4 (`semilla-mantenimiento`) en `project/app/backend/`.
