# Spec Delta

## ADDED Requirements

### Requirement: Embeddings del diccionario invalidados al editar
Los embeddings de `diccionario_datos` SHALL poder estar vacíos. Al cambiar un texto que forma parte de lo vectorizado, la base SHALL vaciar el embedding de esa fila, salvo que la misma sentencia escriba uno nuevo.

#### Scenario: Sinónimo cambiado
- **WHEN** se actualizan los sinónimos de una columna
- **THEN** su embedding queda vacío y el de las demás no cambia

#### Scenario: SQL de un ejemplo
- **WHEN** se cambia solo el SQL de un ejemplo
- **THEN** su embedding se conserva, porque se calcula de la pregunta

### Requirement: Modo de valores de ejemplo
`diccionario_datos.columnas` SHALL tener `modo_valores`, vacío o uno de `distintos` o `distintos_de_lista`, que indica cómo obtener sus valores de ejemplo. Los SQL SHALL poder aplicarse sobre una base que ya tenía el diccionario sin perder filas.

#### Scenario: Base existente
- **WHEN** se ejecutan los SQL sobre una base con el esquema anterior
- **THEN** se agrega la columna, los embeddings admiten vacío y las filas se conservan
