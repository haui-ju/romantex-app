# catalogo-visual Specification

## Purpose
Permite al cliente recorrer las telas del catálogo, ver sus colores y abrir la ficha de cada una en computadora y celular.

## Requirements

### Requirement: Portada con una muestra de tela
La portada SHALL mostrar el número de telas y colores, un panel para preguntar al asistente con ejemplos y una muestra de tela destacada con nombre, precio y colores.

#### Scenario: Cambiar el color de la muestra
- **WHEN** el usuario elige un color de la muestra
- **THEN** cambian la foto, el nombre del color, el precio y el color de ambiente

#### Scenario: Cambiar de tela destacada
- **WHEN** el usuario elige una de las telas destacadas
- **THEN** la muestra pasa a esa tela con sus propios colores

### Requirement: Catálogo en mosaico
El catálogo SHALL mostrar cada tela con foto, tipo, nombre, precio por metro y, en pantallas anchas, sus colores sin necesidad de pasar el cursor.

#### Scenario: Elegir un color en el mosaico
- **WHEN** el usuario pulsa un color de una tela
- **THEN** cambian la foto, el color y el precio de esa tela sin abrir el detalle

### Requirement: Filtros y búsqueda
El usuario SHALL poder filtrar por familia de color y por uso y buscar por texto, combinando los tres, sin distinguir mayúsculas ni tildes.

#### Scenario: Filtro por color y uso
- **WHEN** elige la familia «rojo» y el uso «cortinas»
- **THEN** solo ve telas con ese uso y al menos un color rojo, mostrando ese color

#### Scenario: Sin resultados
- **WHEN** ninguna tela cumple los filtros
- **THEN** ve un mensaje que sugiere probar otro color o uso

### Requirement: Detalle de tela
El detalle SHALL mostrar foto grande, colores, precio, stock, datos técnicos, la ficha por secciones y el crédito de la foto con enlace a su fuente. Los datos ausentes SHALL omitirse.

#### Scenario: Abrir y cerrar con teclado
- **WHEN** el usuario abre una tela con Enter y luego pulsa Escape
- **THEN** el detalle se abre con el foco dentro y al cerrar el foco vuelve a la tela

### Requirement: Uso en celular
La vista SHALL funcionar desde 360 px de ancho sin desplazamiento horizontal.

#### Scenario: Pantalla estrecha
- **WHEN** se abre a 390 px de ancho
- **THEN** la muestra queda bajo el panel de pregunta y no hay desplazamiento horizontal

### Requirement: Ver todo y borrar filtros
El catálogo SHALL empezar mostrando todas las telas con la opción de color «Todos» elegida, y con algún filtro o búsqueda activos SHALL ofrecer «Borrar filtros».

#### Scenario: Borrar filtros
- **WHEN** hay un color, un uso o un texto activos y el usuario pulsa «Borrar filtros»
- **THEN** se limpian los tres y vuelven todas las telas

#### Scenario: Color elegido
- **WHEN** el usuario elige un color, en los filtros o en una tela
- **THEN** ese color se distingue por un visto además de su nombre accesible
