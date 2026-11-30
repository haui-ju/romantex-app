# fichas-tecnicas Specification

## Purpose

Entrega la ficha técnica de cada tela del catálogo de demostración como texto por secciones en `documentos.csv` y `fragmentos.csv`, que alimentan el esquema `rag`. Toda la información de la tela vive en la base de datos: no se generan PDF.

## Requirements

### Requirement: Texto de la ficha por secciones
Cada tela SHALL tener una fila en `documentos.csv` (título y hash del texto) y exactamente cuatro filas en `fragmentos.csv`, una por sección, en este orden: `descripcion`, `usos`, `especificaciones` y `cuidado`. Cada sección SHALL tener entre 60 y 250 palabras, SHALL ser coherente con las propiedades de la tela en los CSV y SHALL incluir las palabras con que un cliente describiría su necesidad (por ejemplo «mascotas», «terraza», «niños») cuando la propiedad aplique.

#### Scenario: Secciones completas
- **WHEN** se valida una ficha
- **THEN** tiene las cuatro secciones en orden y cada una cae en el rango de palabras

#### Scenario: Coherencia con los datos
- **WHEN** una tela tiene `apto_mascotas` verdadero
- **THEN** su sección de usos o especificaciones menciona el uso con mascotas y el valor Martindale de la tela
