# Spec Delta

## ADDED Requirements

### Requirement: Semilla del diccionario
El paso `semilla` SHALL ejecutar `db/seed/diccionario-datos.sql`, en una transacción y con el usuario `carga`, solo cuando el diccionario está vacío, con independencia de si el catálogo ya tiene datos. La semilla SHALL dejar los embeddings vacíos.

#### Scenario: Base nueva
- **WHEN** se ejecuta `todo` sobre una base recién preparada
- **THEN** el diccionario describe `negocio.v_catalogo` con sus columnas y ejemplos, todos con embedding

#### Scenario: Diccionario ya presente
- **WHEN** el diccionario tiene filas y se ejecuta `semilla`
- **THEN** no cambia ninguna fila del diccionario
