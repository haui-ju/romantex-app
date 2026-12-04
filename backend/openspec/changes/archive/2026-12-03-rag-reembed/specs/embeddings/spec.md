## MODIFIED Requirements

### Requirement: Embeddings de los fragmentos y del diccionario
Cada fila de `diccionario_datos.tablas`, `diccionario_datos.columnas` y `diccionario_datos.ejemplos` SHALL guardar un embedding de 1536 dimensiones. Cada fila de `rag.fragmentos` SHALL guardar un embedding de 1536 dimensiones una vez calculado, y puede estar vacío mientras no se haya calculado. El modelo SHALL ser uno solo para toda la base y SHALL leerse de la variable de entorno `EMBEDDING_MODEL`, sin valor por defecto.

#### Scenario: Todo con embedding
- **WHEN** termina la carga completa
- **THEN** ninguna fila de esas cuatro tablas tiene el embedding vacío y todas tienen 1536 dimensiones

#### Scenario: Modelo fijo
- **WHEN** se revisa la configuración disponible
- **THEN** existe una sola variable, `EMBEDDING_MODEL`, que fija el modelo de toda la base, y sin ella el cálculo termina con un error que la nombra y no modifica la base

### Requirement: No recalcular lo que no cambió
El cálculo de los fragmentos SHALL conservar el embedding de todo fragmento que ya lo tiene y SHALL calcular solo el de los fragmentos con el embedding vacío. Un fragmento cuyo texto cambió SHALL contar como vacío (ver `esquema-bd`).

#### Scenario: Segunda ejecución sin cambios
- **WHEN** se ejecuta el cálculo otra vez sin haber cambiado nada
- **THEN** no se hace ninguna llamada al servicio de embeddings

#### Scenario: Una ficha modificada
- **WHEN** cambia el texto de un solo fragmento y se ejecuta el cálculo
- **THEN** solo se recalcula el embedding de ese fragmento

## ADDED Requirements

### Requirement: Paso reembed
El comando SHALL ofrecer un paso `reembed` que calcule los embeddings de los fragmentos que no lo tienen y avise cuántos calculó. Con la opción `--force` SHALL recalcular los de todos los fragmentos, para cuando cambia el modelo. Sin fragmentos pendientes SHALL terminar sin error y sin llamar al servicio. El paso SHALL formar parte de `todo`, antes del diccionario.

#### Scenario: Ficha insertada por SQL
- **WHEN** se inserta un fragmento por SQL sin embedding y se ejecuta `reembed`
- **THEN** el fragmento queda con un embedding de 1536 dimensiones y el comando informa que calculó uno

#### Scenario: Nada pendiente
- **WHEN** todos los fragmentos tienen embedding y se ejecuta `reembed`
- **THEN** el comando informa que calculó cero y no llama al servicio

#### Scenario: Recalcular todo
- **WHEN** se ejecuta `reembed --force`
- **THEN** todos los fragmentos se recalculan, aunque ya tuvieran embedding

### Requirement: Verificación de fragmentos sin vector
El paso `verificar` SHALL fallar si quedan fragmentos sin embedding, indicando cuántos son y que `reembed` los completa.

#### Scenario: Pendientes tras un alta
- **WHEN** hay fragmentos sin embedding y se ejecuta `verificar`
- **THEN** la verificación falla y dice cuántos fragmentos faltan y que se corrige con `reembed`
