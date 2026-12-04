## MODIFIED Requirements

### Requirement: Estructura por responsabilidad y nombres en inglés
El código del backend SHALL organizarse en subpaquetes por tema, con un archivo por responsabilidad (modelos, lectura, repositorio, servicio), y SHALL nombrar en inglés sus archivos, carpetas, clases, funciones y variables. Los comentarios, docstrings y mensajes al usuario SHALL estar en español. Los identificadores de la base de datos SHALL aparecer solo dentro de cadenas SQL.

#### Scenario: Sin nombres en español en el código
- **WHEN** se listan los archivos y los identificadores Python de `app/` y `tests/`
- **THEN** ninguno está en español, salvo los nombres de pasos del comando (`catalogo`, `reembed`, `diccionario`, `verificar`, `todo`) y los de la base dentro de cadenas SQL

#### Scenario: Un módulo, una responsabilidad
- **WHEN** se revisa un archivo de `app/loader/`
- **THEN** contiene una sola de estas responsabilidades: modelos, lectura, repositorio SQL o servicio
