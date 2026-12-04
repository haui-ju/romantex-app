## MODIFIED Requirements

### Requirement: Tablas del esquema rag con búsqueda híbrida
La base SHALL tener en `rag` una sola tabla, `fragmentos`, con la ficha de cada tela partida en secciones (`descripcion`, `usos`, `especificaciones`, `cuidado`). Cada fragmento SHALL pertenecer a una tela existente, SHALL poder guardar su embedding de 1536 dimensiones o dejarlo vacío, y SHALL tener un texto indexado para palabras exactas en español. Una tela SHALL tener como máximo un fragmento por sección. Los índices SHALL permitir búsqueda por similitud y por texto. La tabla `documentos` SHALL no existir.

#### Scenario: Ficha única por tela
- **WHEN** se intenta crear un segundo fragmento de la misma sección para la misma tela
- **THEN** la base lo rechaza

#### Scenario: Fragmento de una tela inexistente
- **WHEN** se inserta un fragmento con un `tela_id` que no existe en `negocio.telas`
- **THEN** la base lo rechaza

#### Scenario: Borrar una tela borra su ficha
- **WHEN** se borra una tela que tiene fragmentos
- **THEN** sus fragmentos desaparecen con ella

#### Scenario: Identificador generado
- **WHEN** se inserta un fragmento sin enviar `id`
- **THEN** la base le asigna uno distinto de los existentes

#### Scenario: Sección fuera de la lista
- **WHEN** se inserta un fragmento con una sección distinta de las cuatro permitidas
- **THEN** la base lo rechaza

#### Scenario: Texto indexado automáticamente
- **WHEN** se inserta un fragmento con su contenido
- **THEN** su texto indexado se calcula solo, sin que quien inserta lo envíe

#### Scenario: Fragmento sin vector
- **WHEN** se inserta un fragmento sin embedding
- **THEN** la base lo acepta, la búsqueda de texto lo encuentra y una búsqueda por similitud que excluya los vacíos no falla ni lo devuelve

#### Scenario: Cambio de texto invalida el vector
- **WHEN** cambia el `contenido` de un fragmento que tenía embedding
- **THEN** su embedding queda vacío

#### Scenario: Otra columna no invalida el vector
- **WHEN** se actualiza un fragmento sin cambiar su `contenido`
- **THEN** su embedding se conserva
