# catalogo-telas Specification

## Purpose

Genera de forma reproducible el catálogo de demostración de telas y variantes de ROMANTEX y lo entrega como CSV por tabla del esquema `negocio` de `db.md`, validado y descrito por un manifiesto.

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
- **THEN** los CSV y el manifiesto son idénticos

#### Scenario: Combinación repetida
- **WHEN** una paleta repite un color para la misma tela
- **THEN** la validación falla porque la combinación tela-color debe ser única

### Requirement: CSV por tabla de negocio
La salida SHALL incluir un CSV UTF-8 por tabla de `negocio` de `db.md` (`tipos_tejido`, `telas`, `fibras`, `tela_fibras`, `usos`, `tela_usos`, `colores`, `variantes`) y de `rag` (`documentos` y `fragmentos`, sin las columnas `embedding` y `tsv`, que calcula el backend) con exactamente sus columnas y llaves, de modo que se carguen en orden sin violar llaves foráneas. Las columnas de imagen SHALL guardar rutas relativas (`imagenes/<SKU>.thumb.webp`, `imagenes/<SKU>.webp`); la URL pública la compone quien carga la base.

#### Scenario: Integridad referencial
- **WHEN** se validan los CSV
- **THEN** toda `tela_id`, `color_id`, `fibra_id`, `uso_id` y `tipo_tejido_id` existe en su tabla y cada color pertenece a una familia permitida

#### Scenario: Columnas de db.md
- **WHEN** se compara el encabezado de `variantes.csv` con `db.md`
- **THEN** coinciden nombres y orden de columnas, salvo `id`, que el CSV también incluye

### Requirement: Manifiesto del catálogo
La generación SHALL escribir `manifiesto.json` con la semilla, la fecha de generación, los conteos por tabla, el hash de cada archivo de salida y la lista de créditos de imagen, y SHALL declarar que el catálogo es de demostración y no contiene datos oficiales de ROMANTEX.

#### Scenario: Conteos
- **WHEN** termina la generación
- **THEN** el manifiesto lista unas 20 telas y unas 200 variantes, y los conteos coinciden con las filas de cada CSV

### Requirement: Validación completa antes de entregar
Un comando de validación SHALL comprobar definiciones, coherencia, CSV, imágenes y fichas, y SHALL terminar con código distinto de cero y una lista de incidencias si algo falla.

#### Scenario: Catálogo correcto
- **WHEN** se ejecuta la validación sobre una salida completa
- **THEN** termina con código 0 y sin incidencias
