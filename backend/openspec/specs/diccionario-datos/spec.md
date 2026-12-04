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

### Requirement: Diccionario regenerable desde definiciones
El contenido del diccionario SHALL salir de definiciones versionadas y de la base cargada, y la carga SHALL poder repetirse reemplazando lo existente sin duplicar filas.

#### Scenario: Repetir la carga
- **WHEN** se ejecuta dos veces la carga del diccionario
- **THEN** el número de filas es el mismo y los embeddings de lo que no cambió se conservan

### Requirement: Una definición por tabla
El diccionario SHALL definir cada tabla o vista descrita en un archivo YAML propio dentro de `dictionary/tables/`, nombrado `<esquema>.<tabla>.yaml`, y los ejemplos pregunta → SQL SHALL vivir aparte en `dictionary/examples.yaml`. Cada archivo SHALL validarse con un modelo Pydantic al leerlo, y una definición con claves desconocidas, campos obligatorios ausentes o un nombre de archivo que no coincide con su esquema y tabla SHALL rechazarse nombrando el archivo.

#### Scenario: Definición válida
- **WHEN** existe `dictionary/tables/negocio.v_catalogo.yaml` con descripción y columnas completas
- **THEN** la carga del diccionario la lee y la guarda sin errores

#### Scenario: Definición inválida
- **WHEN** un archivo de `dictionary/tables/` omite la descripción de una columna o trae una clave desconocida
- **THEN** la carga falla antes de escribir en la base y el mensaje nombra el archivo

### Requirement: Descripciones como comentarios de la base
Al cargar el diccionario, la carga SHALL escribir con `COMMENT ON` la descripción de cada tabla o vista y de cada una de sus columnas, tomadas del mismo YAML, y la verificación SHALL comprobar que cada comentario existe y es igual al del YAML.

#### Scenario: Comentarios escritos
- **WHEN** se ejecuta el paso `diccionario` sobre la base cargada
- **THEN** `negocio.v_catalogo` y cada una de sus columnas tienen como comentario la descripción de su YAML

#### Scenario: Comentario desactualizado
- **WHEN** alguien cambia a mano el comentario de una columna y se ejecuta `verificar`
- **THEN** la verificación falla y nombra la columna

#### Scenario: Repetir la carga
- **WHEN** se ejecuta dos veces el paso `diccionario`
- **THEN** los comentarios quedan iguales y no se llama al servicio de embeddings
