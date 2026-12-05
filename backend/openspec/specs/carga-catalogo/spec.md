# carga-catalogo Specification

## Purpose
Carga el catálogo de demostración y el texto de las fichas desde la semilla SQL de `data` a las tablas de `negocio` y `rag`, una sola vez sobre base vacía, con las rutas de imagen listas para servirse desde la CDN y una verificación por invariantes de la base viva.

## Requirements

### Requirement: Rutas de imagen con la base de la CDN
La semilla SHALL guardar en `variantes` la URL completa de cada imagen, anteponiendo la base configurada (`CDN_BASE_URL`) a las rutas relativas del SQL, en la misma transacción que la semilla. Si no hay base configurada, SHALL guardar la ruta relativa tal cual.

#### Scenario: Con base configurada
- **WHEN** `CDN_BASE_URL` es `https://cdn.ejemplo.net` y la ruta de la semilla es `imagenes/CHN-PRE-RUBI.webp`
- **THEN** la base guarda `https://cdn.ejemplo.net/imagenes/CHN-PRE-RUBI.webp`

#### Scenario: Sin base configurada
- **WHEN** no hay `CDN_BASE_URL`
- **THEN** la base guarda `imagenes/CHN-PRE-RUBI.webp`

### Requirement: Semilla SQL del catálogo
El paso `semilla` SHALL ejecutar con el usuario `carga`, en este orden, `01-negocio.sql` y `02-rag.sql` de la carpeta `sql` del catálogo (`CATALOGO_DIR`), dentro de una sola transacción. Los `id` de la semilla SHALL conservarse. Los fragmentos SHALL quedar solo como texto (tela, sección y contenido), con el embedding vacío: el cálculo es del paso `reembed` (capacidad `embeddings`). Si falta alguno de los dos archivos, el paso SHALL terminar con error que nombra el archivo y no modificar la base.

#### Scenario: Semilla sobre base vacía
- **WHEN** se ejecuta `semilla` sobre la base con la estructura creada y sin telas
- **THEN** `negocio.telas` tiene 20 filas, `negocio.variantes` tiene 200 y `rag.fragmentos` tiene 80, todas sin embedding, y el paso informa que cargó la semilla

#### Scenario: Archivo de la semilla ausente
- **WHEN** falta `02-rag.sql` en la carpeta `sql` del catálogo
- **THEN** el paso termina con error que nombra `02-rag.sql` y la base no cambia

### Requirement: La semilla corre una sola vez
El paso `semilla` SHALL ejecutarse solo cuando `negocio.telas` está vacía. Si ya tiene filas, SHALL informar que la base ya tiene datos y no ejecutar ningún SQL. Repetir `todo` SHALL conservar, por tanto, lo que el negocio haya editado o borrado.

#### Scenario: Segunda ejecución
- **WHEN** se ejecuta `semilla` otra vez sobre una base ya sembrada
- **THEN** informa que no hizo nada y ningún conteo cambia

#### Scenario: Precio editado
- **WHEN** se cambia por SQL el `precio_metro` de una variante y se ejecuta `semilla` y luego `todo`
- **THEN** la variante conserva el precio editado y `negocio.v_catalogo` lo devuelve

#### Scenario: Fila borrada
- **WHEN** se borra una variante por SQL y se ejecuta `semilla` o `todo`
- **THEN** la variante sigue borrada

### Requirement: Secuencias alineadas tras la semilla
Tras ejecutar la semilla, el paso SHALL dejar la secuencia de cada tabla de `negocio` con `id` generado en el mayor `id` existente, de modo que un `INSERT` sin `id` obtenga un valor libre.

#### Scenario: Alta por SQL sin id
- **WHEN** después de la semilla se inserta una tela, y luego una variante, sin indicar `id`
- **THEN** ambas filas se crean con `id` mayor que los de la semilla, sin error de llave duplicada

### Requirement: Verificación por invariantes
El paso `verificar` SHALL comprobar invariantes de la base y no conteos de archivos: `negocio.telas` no vacía, cada tela con sus cuatro secciones en `rag.fragmentos`, las fibras de cada tela sumando 100 %, y las secuencias de `negocio` iguales o mayores que el mayor `id` de su tabla. Cada problema SHALL nombrar la tabla y, cuando aplique, la tela. Una tela agregada por SQL con todos sus datos SHALL no hacer fallar la verificación.

#### Scenario: Base sembrada y completa
- **WHEN** se ejecuta `verificar` tras `todo`
- **THEN** termina bien

#### Scenario: Tela con una sección menos
- **WHEN** se borra el fragmento `usos` de una tela y se ejecuta `verificar`
- **THEN** falla y nombra la tela y la sección que falta

#### Scenario: Fibras que no suman 100
- **WHEN** el porcentaje de una fibra de una tela se cambia de modo que la suma no es 100
- **THEN** `verificar` falla y nombra la tela

#### Scenario: Secuencia desalineada
- **WHEN** se inserta una fila con un `id` mayor que la secuencia de su tabla
- **THEN** `verificar` falla y nombra la tabla

#### Scenario: Tela nueva por SQL
- **WHEN** se agrega una tela con su fibra, su variante y sus cuatro fichas, y se ejecuta `reembed` y luego `verificar`
- **THEN** la verificación termina bien

### Requirement: Semilla del diccionario
El paso `semilla` SHALL ejecutar `db/seed/diccionario-datos.sql`, en una transacción y con el usuario `carga`, solo cuando el diccionario está vacío, con independencia de si el catálogo ya tiene datos. La semilla SHALL dejar los embeddings vacíos.

#### Scenario: Base nueva
- **WHEN** se ejecuta `todo` sobre una base recién preparada
- **THEN** el diccionario describe `negocio.v_catalogo` con sus columnas y ejemplos, todos con embedding

#### Scenario: Diccionario ya presente
- **WHEN** el diccionario tiene filas y se ejecuta `semilla`
- **THEN** no cambia ninguna fila del diccionario
