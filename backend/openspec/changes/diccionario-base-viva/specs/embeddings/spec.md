# Spec Delta

## ADDED Requirements

### Requirement: Verificación del diccionario sin vector
`verificar` SHALL fallar si quedan filas del diccionario sin embedding, indicando cuántas y que `reembed` las completa.

#### Scenario: Descripción editada sin recalcular
- **WHEN** se edita una descripción y se ejecuta `verificar`
- **THEN** falla e indica que falta ejecutar `reembed`

## MODIFIED Requirements

### Requirement: Embeddings de los fragmentos y del diccionario
Cada fila de `diccionario_datos.tablas`, `diccionario_datos.columnas`, `diccionario_datos.ejemplos` y `rag.fragmentos` SHALL guardar un embedding de 1536 dimensiones una vez calculado, y puede estar vacío mientras no se haya calculado. El modelo SHALL ser uno solo para toda la base y SHALL leerse de la variable de entorno `EMBEDDING_MODEL`, sin valor por defecto.

#### Scenario: Todo con embedding
- **WHEN** termina la carga completa
- **THEN** ninguna fila de esas cuatro tablas tiene el embedding vacío y todas tienen 1536 dimensiones

#### Scenario: Modelo fijo
- **WHEN** se revisa la configuración disponible
- **THEN** existe una sola variable, `EMBEDDING_MODEL`, que fija el modelo de toda la base, y sin ella el cálculo termina con un error que la nombra y no modifica la base

### Requirement: No recalcular lo que no cambió
El cálculo SHALL conservar el embedding de toda fila que ya lo tiene y SHALL calcular solo el de las filas con el embedding vacío. Una fila cuyo texto cambió SHALL contar como vacía (ver `esquema-bd`).

#### Scenario: Segunda ejecución sin cambios
- **WHEN** se ejecuta el cálculo otra vez sin haber cambiado nada
- **THEN** no se hace ninguna llamada al servicio de embeddings

#### Scenario: Una ficha modificada
- **WHEN** cambia el texto de un solo fragmento y se ejecuta el cálculo
- **THEN** solo se recalcula el embedding de ese fragmento

### Requirement: Paso reembed
El comando SHALL ofrecer un paso `reembed` que calcule los embeddings pendientes de los fragmentos y del diccionario y avise cuántos calculó. Con la opción `--force` SHALL recalcularlos todos, para cuando cambia el modelo. Sin fragmentos pendientes SHALL terminar sin error y sin llamar al servicio. El paso SHALL formar parte de `todo`, después de `semilla`.

#### Scenario: Ficha insertada por SQL
- **WHEN** se inserta un fragmento por SQL sin embedding y se ejecuta `reembed`
- **THEN** el fragmento queda con un embedding de 1536 dimensiones y el comando informa que calculó uno

#### Scenario: Nada pendiente
- **WHEN** todos los fragmentos tienen embedding y se ejecuta `reembed`
- **THEN** el comando informa que calculó cero y no llama al servicio

#### Scenario: Recalcular todo
- **WHEN** se ejecuta `reembed --force`
- **THEN** todos los fragmentos se recalculan, aunque ya tuvieran embedding
