# esquema-bd Specification

## Purpose
Define las tablas, la vista, los índices y los permisos por tabla de los cuatro esquemas de la base `romantex`, tal como los fija `db.md`, para que la API lea y escriba solo lo que le corresponde.

## Requirements

### Requirement: Tablas y vista del esquema negocio
La base SHALL tener en `negocio` las tablas `tipos_tejido`, `telas`, `fibras`, `tela_fibras`, `usos`, `tela_usos`, `colores` y `variantes`, con las columnas, tipos, restricciones y llaves de `db.md` §4.1, y la vista `v_catalogo` con una fila por variante y todos los datos planos.

#### Scenario: Estructura creada
- **WHEN** se ejecutan los SQL del backend sobre la base inicializada
- **THEN** existen las ocho tablas y la vista, y cada columna tiene el tipo y las restricciones de `db.md`

#### Scenario: Restricción de dominio
- **WHEN** se intenta insertar una variante con una combinación tela-color repetida o un `hex` que no cumple el formato `#RRGGBB`
- **THEN** la base rechaza la fila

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

### Requirement: Tablas del diccionario y del chat
La base SHALL tener en `diccionario_datos` las tablas `tablas`, `columnas` y `ejemplos` con sus embeddings e índices, y en `chat` las tablas `conversaciones`, `mensajes` y `ejecuciones` de `db.md` §4.3 y §4.4. Al terminar los SQL, `chat.conversaciones` SHALL tener la conversación `id = 1` con `usuario_id = 1`.

#### Scenario: Conversación inicial
- **WHEN** terminan de ejecutarse los SQL del backend, aunque se ejecuten dos veces
- **THEN** existe exactamente una conversación con `id = 1`

#### Scenario: Solo mensajes del asistente se miden
- **WHEN** se inserta una ejecución cuyo `mensaje_id` no existe en `chat.mensajes`
- **THEN** la base la rechaza

### Requirement: Permisos por tabla según la matriz de db.md
Los permisos SHALL coincidir con `db.md` §5.2: `app` lee `negocio`, `rag` y `diccionario_datos` y lee y escribe `chat`, incluidas las tablas que cree el checkpointer después; `sql_lector` solo lee `negocio`; `carga` es dueño de todo. Ningún otro usuario SHALL tener acceso a las tablas.

#### Scenario: app lee el catálogo y no lo modifica
- **WHEN** `app` consulta `negocio.v_catalogo` y luego intenta borrar una fila de `negocio.telas`
- **THEN** la consulta funciona y el borrado se rechaza por falta de permiso

#### Scenario: sql_lector no ve el historial
- **WHEN** `sql_lector` consulta `chat.mensajes`
- **THEN** la base rechaza la consulta por falta de permiso

#### Scenario: Tablas del checkpointer
- **WHEN** el checkpointer crea sus tablas en `chat` con el usuario `carga`
- **THEN** `app` puede leer y escribir en ellas sin pasos adicionales

### Requirement: Ejecución repetible
Los SQL del backend SHALL poder ejecutarse más de una vez sobre la misma base sin errores y sin duplicar objetos ni datos, y SHALL ejecutarse en orden numérico con el usuario que declara cada archivo.

#### Scenario: Segunda ejecución
- **WHEN** se ejecutan de nuevo los SQL sobre una base ya preparada
- **THEN** terminan sin errores y la estructura y los datos no cambian
