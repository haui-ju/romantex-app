# diccionario-datos Specification

## Purpose
Entrega al agente la descripción de la vista del catálogo y ejemplos pregunta → SQL verificados, para que arme consultas correctas recuperando solo lo pertinente.

## Requirements

### Requirement: Descripción de la vista del catálogo
El diccionario SHALL describir `negocio.v_catalogo` (qué representa una fila) y cada una de sus columnas con su tipo real, su significado y cómo filtrarla. Las columnas con valores cerrados (por ejemplo `familia`, `tono`, `tipo_tejido` y `usos`) SHALL listar los valores exactos presentes en la base, y las columnas SHALL traer los sinónimos con que las nombra un cliente.

#### Scenario: Columnas al día
- **WHEN** se compara el diccionario con las columnas reales de `v_catalogo`
- **THEN** cada columna de la vista está descrita y no hay columnas descritas que ya no existan

#### Scenario: Valores exactos
- **WHEN** se lee la descripción de la columna `familia`
- **THEN** sus valores de ejemplo son los que existen en `negocio.colores`, escritos tal como están en la base

### Requirement: Ejemplos pregunta → SQL verificados
El diccionario SHALL incluir ejemplos de preguntas de clientes con su SQL correcto y las tablas usadas. Cada SQL SHALL ejecutarse sin error con el usuario `sql_lector`, SHALL ser una consulta de solo lectura sobre `negocio` y SHALL devolver al menos una fila.

#### Scenario: Todos los ejemplos corren
- **WHEN** se verifica el diccionario contra la base cargada
- **THEN** cada SQL de ejemplo se ejecuta con `sql_lector` y devuelve filas

#### Scenario: Ejemplo inválido
- **WHEN** un ejemplo contiene una escritura o una consulta a otro esquema
- **THEN** la verificación falla y nombra la pregunta

### Requirement: La base es la fuente de verdad del diccionario
El contenido del diccionario SHALL editarse en `diccionario_datos`. Ningún paso del backend SHALL reemplazar ni borrar descripciones, sinónimos o ejemplos escritos en la base.

#### Scenario: Sinónimo agregado en la base
- **WHEN** se agrega un sinónimo a una columna por SQL y se ejecuta `todo`
- **THEN** el sinónimo se conserva y el modelo del SQL lo recibe

#### Scenario: Ejemplo creado en la base
- **WHEN** se inserta un ejemplo por SQL y se ejecuta `todo`
- **THEN** el ejemplo sigue en la tabla y queda con embedding

### Requirement: Actualización de lo derivado de los datos
`reembed` SHALL actualizar el tipo de cada columna descrita y los valores de ejemplo de las columnas que declaran `modo_valores` a partir de la base, sin tocar descripciones ni sinónimos.

#### Scenario: Color nuevo
- **WHEN** hay variantes con una familia de color nueva y se ejecuta `reembed`
- **THEN** los valores de ejemplo de `familia` la incluyen

### Requirement: Comentarios de la base desde el diccionario
`reembed` SHALL escribir con `COMMENT ON` la descripción de cada tabla o vista descrita y de sus columnas, tomada de `diccionario_datos`, y `verificar` SHALL comprobar que coinciden.

#### Scenario: Descripción editada
- **WHEN** se cambia una descripción en la base y se ejecuta `reembed`
- **THEN** el comentario de la columna es la descripción nueva

### Requirement: Diccionario al día con la vista
`verificar` SHALL fallar, nombrando la columna, si una columna de una tabla descrita no está en el diccionario o si el diccionario describe una que no existe.

#### Scenario: Columna sin describir
- **WHEN** se borra del diccionario la fila de una columna y se ejecuta `verificar`
- **THEN** la verificación falla y la nombra
