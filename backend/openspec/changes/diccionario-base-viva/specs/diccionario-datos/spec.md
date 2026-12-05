# Spec Delta

## ADDED Requirements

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

## REMOVED Requirements

### Requirement: Diccionario regenerable desde definiciones
**Reason**: Regenerarlo desde archivos pisaba lo editado en la base.
**Migration**: Se siembra una sola vez con `semilla`; después se edita en la base y se ejecuta `reembed`.

### Requirement: Una definición por tabla
**Reason**: Desaparecen los YAML de `dictionary/`.
**Migration**: Su contenido pasa a `db/seed/diccionario-datos.sql`.

### Requirement: Descripciones como comentarios de la base
**Reason**: Los comentarios salían del YAML.
**Migration**: Ver «Comentarios de la base desde el diccionario».
