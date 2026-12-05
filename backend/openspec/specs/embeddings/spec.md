# embeddings Specification

## Purpose
Calcula y guarda los embeddings de las fichas y del diccionario con un único modelo fijo, y evita volver a pagarlos cuando el texto no cambió.

## Requirements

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

### Requirement: Cálculo por lotes y errores claros
Los textos SHALL enviarse al servicio en lotes. Si falta la API key o el servicio falla, el comando SHALL detenerse con un mensaje que lo explique y SHALL dejar la base sin embeddings parciales de la tabla afectada.

#### Scenario: Sin API key
- **WHEN** se pide calcular embeddings sin `OPENAI_API_KEY`
- **THEN** el comando termina con error que indica la variable faltante y no modifica la base

#### Scenario: Falla del servicio
- **WHEN** el servicio responde con error a mitad del cálculo
- **THEN** el comando termina con error y las filas ya guardadas de esa tabla siguen siendo válidas y completas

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

### Requirement: Verificación de fragmentos sin vector
El paso `verificar` SHALL fallar si quedan fragmentos sin embedding, indicando cuántos son y que `reembed` los completa.

#### Scenario: Pendientes tras un alta
- **WHEN** hay fragmentos sin embedding y se ejecuta `verificar`
- **THEN** la verificación falla y dice cuántos fragmentos faltan y que se corrige con `reembed`

### Requirement: Verificación del diccionario sin vector
`verificar` SHALL fallar si quedan filas del diccionario sin embedding, indicando cuántas y que `reembed` las completa.

#### Scenario: Descripción editada sin recalcular
- **WHEN** se edita una descripción y se ejecuta `verificar`
- **THEN** falla e indica que falta ejecutar `reembed`
