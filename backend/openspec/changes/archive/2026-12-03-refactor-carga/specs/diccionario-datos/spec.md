## ADDED Requirements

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
