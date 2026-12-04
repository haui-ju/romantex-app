## MODIFIED Requirements

### Requirement: Estructura por responsabilidad y nombres en inglés
El código del backend SHALL organizarse en subpaquetes por tema, con un archivo por responsabilidad (modelos, lectura, repositorio, servicio), y SHALL nombrar en inglés sus archivos, carpetas, clases, funciones y variables. El paquete `app/loader` SHALL separar la semilla inicial (`seed/`) de las tareas de mantenimiento repetibles (`maintenance/`: `embeddings`, `dictionary`, `checkpointer` y `verification`), con lo compartido (`database`, configuración y errores) fuera de ambos. Los comentarios, docstrings y mensajes al usuario SHALL estar en español. Los identificadores de la base de datos SHALL aparecer solo dentro de cadenas SQL.

#### Scenario: Sin nombres en español en el código
- **WHEN** se listan los archivos y los identificadores Python de `app/` y `tests/`
- **THEN** ninguno está en español, salvo los nombres de pasos del comando (`semilla`, `reembed`, `diccionario`, `verificar`, `todo`) y los de la base dentro de cadenas SQL

#### Scenario: Un módulo, una responsabilidad
- **WHEN** se revisa un archivo de `app/loader/`
- **THEN** contiene una sola de estas responsabilidades: modelos, lectura, repositorio SQL o servicio

### Requirement: Pydantic en los bordes
La configuración desde variables de entorno, las definiciones leídas de YAML y los ejemplos del diccionario SHALL modelarse con Pydantic v2 (`pydantic-settings` para la configuración), no con dicts a mano ni dataclasses. Los nombres de las variables de entorno SHALL conservarse.

#### Scenario: Variable faltante
- **WHEN** falta `DATABASE_URL_CARGA` y se ejecuta el paso `semilla`
- **THEN** el comando sale con código 2 y el mensaje en español nombra la variable

### Requirement: Comportamiento de la carga sin cambios
La carga SHALL ejecutarse como `python -m app.loader <paso>` y `todo` SHALL ejecutar, en este orden, `semilla`, `reembed`, `diccionario`, `checkpointer` y `verificar`, con los mismos códigos de salida que antes (1 si la verificación falla, 2 por configuración, origen o conexión) y la reutilización de embeddings vigentes.

#### Scenario: Carga completa
- **WHEN** se ejecuta `python -m app.loader todo` sobre la base con la estructura creada y sin datos
- **THEN** los cinco pasos terminan bien y la base queda con 20 telas, 200 variantes y 80 fragmentos con vector

#### Scenario: Segunda carga
- **WHEN** se repite la carga completa
- **THEN** `semilla` informa que no hizo nada, no cambia ningún conteo y no se llama al servicio de embeddings
