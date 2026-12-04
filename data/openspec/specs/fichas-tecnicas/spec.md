# fichas-tecnicas Specification

## Purpose

Entrega la ficha técnica de cada tela del catálogo de demostración como texto por secciones en `rag.fragmentos` de la semilla SQL. Toda la información de la tela vive en la base de datos: no se generan PDF.

## Requirements

### Requirement: Texto de la ficha por secciones
Cada tela SHALL tener exactamente cuatro filas en `rag.fragmentos` de la semilla, una por sección, en este orden: `descripcion`, `usos`, `especificaciones` y `cuidado`. Cada fila SHALL llevar la tela, la sección y el texto, y SHALL no llevar embedding: lo calcula el backend (`reembed`). No SHALL haber documento, título ni hash de la ficha. Cada sección SHALL tener entre 60 y 250 palabras, SHALL ser coherente con las propiedades de la tela en la semilla y SHALL incluir las palabras con que un cliente describiría su necesidad (por ejemplo «mascotas», «terraza», «niños») cuando la propiedad aplique. El texto no SHALL mencionar precio ni stock, porque esos datos viven solo en `negocio` y cambian sin que se recalcule ningún embedding.

#### Scenario: Secciones completas
- **WHEN** se valida una ficha
- **THEN** tiene las cuatro secciones en orden y cada una cae en el rango de palabras

#### Scenario: Coherencia con los datos
- **WHEN** una tela tiene `apto_mascotas` verdadero
- **THEN** su sección de usos o especificaciones menciona el uso con mascotas y el valor Martindale de la tela

#### Scenario: Sin precio ni stock
- **WHEN** se valida una ficha
- **THEN** ninguna sección menciona precio, soles ni stock

#### Scenario: Sin vector en la semilla
- **WHEN** se lee el `INSERT` de `rag.fragmentos`
- **THEN** no incluye las columnas `id`, `embedding` ni `tsv`
