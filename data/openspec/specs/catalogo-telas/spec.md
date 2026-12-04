# catalogo-telas Specification

## Purpose

Genera de forma reproducible el catálogo de demostración de telas y variantes de ROMANTEX y lo entrega como semilla SQL por esquema (`negocio` y `rag`) de `db.md`, validado y descrito por un manifiesto.

## Requirements

### Requirement: Definiciones curadas de las telas
El catálogo SHALL partir de un archivo de definiciones versionado con unas 20 telas. Cada tela SHALL declarar código único, nombre, tipo de tejido, composición en fibras, gramaje en g/m², ancho en cm, ciclos Martindale, solidez a la luz (1 a 8), repelente al agua, antimanchas, apto para mascotas, apto para exterior, instrucciones de lavado, descripción corta, usos y su paleta de colores. Las propiedades técnicas SHALL venir de las definiciones y no de valores aleatorios.

#### Scenario: Tela completa
- **WHEN** se carga el archivo de definiciones
- **THEN** cada tela tiene todos los campos obligatorios y un código único con formato `AAA-AAA` en mayúsculas

#### Scenario: Campo faltante
- **WHEN** una tela de las definiciones no declara su gramaje
- **THEN** la generación se detiene con un error que nombra la tela y el campo

### Requirement: Coherencia técnica por tipo de tejido
La validación SHALL rechazar una tela cuyas propiedades contradigan su tipo o sus marcas: la suma de porcentajes de fibras SHALL ser 100; una tela `apto_exterior` SHALL tener solidez a la luz de 6 o más y ser repelente al agua; una tela `apto_mascotas` SHALL tener 30 000 ciclos Martindale o más y no ser de un tejido con bucles; el gramaje SHALL caer en el rango declarado para su tipo de tejido.

#### Scenario: Fibras que no suman 100
- **WHEN** una tela declara 80 % poliéster y 15 % algodón
- **THEN** la validación falla e indica la tela y la suma obtenida

#### Scenario: Exterior sin solidez suficiente
- **WHEN** una tela marcada para exterior tiene solidez a la luz 4
- **THEN** la validación falla con el motivo

### Requirement: Variantes por color reproducibles
El generador SHALL producir unas 200 variantes (entre 8 y 12 colores por tela, tomados de su paleta). Cada variante SHALL tener SKU único `<CODIGO>-<COLOR>` en mayúsculas y sin tildes, color con nombre comercial, familia, `hex` `#RRGGBB` y tono (`claro`, `medio`, `oscuro`), precio por metro en soles y stock en metros. Con la misma semilla y las mismas definiciones, la salida SHALL ser idéntica byte a byte.

#### Scenario: Misma semilla
- **WHEN** se genera dos veces con la semilla por defecto
- **THEN** los archivos SQL y el manifiesto son idénticos

#### Scenario: Combinación repetida
- **WHEN** una paleta repite un color para la misma tela
- **THEN** la validación falla porque la combinación tela-color debe ser única

### Requirement: Semilla SQL por esquema
La salida SHALL ser una semilla en SQL, sin CSV: `sql/01-negocio.sql` con las tablas de `negocio` de `db.md` (`tipos_tejido`, `fibras`, `usos`, `colores`, `telas`, `tela_fibras`, `tela_usos` y `variantes`), en el orden que respeta las llaves foráneas, y `sql/02-rag.sql` con las filas de `rag.fragmentos`. Cada archivo SHALL empezar con la cabecera `-- usuario: carga` y SHALL insertar cada tabla con una sentencia `INSERT` con las columnas de `db.md`, salvo las que la base genera o calcula (en `fragmentos`: `id`, `embedding` y `tsv`). Las columnas de imagen SHALL guardar rutas relativas (`imagenes/<SKU>.thumb.webp`, `imagenes/<SKU>.webp`); la URL pública la compone quien ejecuta la semilla.

#### Scenario: Integridad referencial
- **WHEN** se validan las tablas de la semilla
- **THEN** toda `tela_id`, `color_id`, `fibra_id`, `uso_id` y `tipo_tejido_id` existe en su tabla y cada color pertenece a una familia permitida

#### Scenario: Columnas de db.md
- **WHEN** se compara la lista de columnas de cada `INSERT` con `db.md`
- **THEN** coinciden nombres y orden, salvo las columnas que la base genera o calcula

#### Scenario: Semilla ejecutable
- **WHEN** se ejecutan los dos archivos, en orden, sobre una base vacía con el esquema de `backend/db/`
- **THEN** no se rechaza ninguna fila y las tablas tienen las filas que declara el manifiesto

### Requirement: Manifiesto del catálogo
La generación SHALL escribir `manifiesto.json` con la semilla, la fecha de generación, los conteos por tabla, el hash de cada archivo de salida y la lista de créditos de imagen, y SHALL declarar que el catálogo es de demostración y no contiene datos oficiales de ROMANTEX.

#### Scenario: Conteos
- **WHEN** termina la generación
- **THEN** el manifiesto lista unas 20 telas y unas 200 variantes, y los conteos coinciden con las filas que inserta cada tabla de la semilla

### Requirement: Validación completa antes de entregar
Un comando de validación SHALL comprobar definiciones, coherencia, semilla SQL, imágenes y fichas, y SHALL terminar con código distinto de cero y una lista de incidencias si algo falla. La comprobación de la semilla SHALL detectar un archivo ausente o distinto de lo que las definiciones y los créditos del manifiesto generarían.

#### Scenario: Catálogo correcto
- **WHEN** se ejecuta la validación sobre una salida completa
- **THEN** termina con código 0 y sin incidencias

#### Scenario: Semilla desactualizada
- **WHEN** se edita a mano un archivo SQL o cambian las definiciones sin volver a generar
- **THEN** la validación falla, nombra el archivo e indica que se vuelva a ejecutar `generar`

### Requirement: La semilla no pisa lo editado
Todo `INSERT` de la semilla SHALL terminar en `ON CONFLICT DO NOTHING` y la semilla SHALL contener solo sentencias `INSERT`: ninguna `UPDATE`, `DELETE` ni `TRUNCATE`. Así, ejecutarla otra vez sobre una base ya cargada no cambia ninguna fila existente, y una edición hecha después en la base (un precio, un stock) sobrevive. Ejecutarla sí repone las filas que alguien hubiera borrado.

#### Scenario: Repetir la semilla
- **WHEN** se ejecuta la semilla dos veces sobre la misma base
- **THEN** los conteos y el contenido no cambian

#### Scenario: Precio editado
- **WHEN** se cambia el precio de una variante en la base y se vuelve a ejecutar la semilla
- **THEN** la variante conserva el precio editado

#### Scenario: Solo inserciones
- **WHEN** se revisan los archivos SQL
- **THEN** no contienen `UPDATE`, `DELETE` ni `TRUNCATE`, y cada `INSERT` termina en `ON CONFLICT DO NOTHING`
