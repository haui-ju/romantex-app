## ADDED Requirements

### Requirement: Ver todo y borrar filtros
El catálogo SHALL empezar mostrando todas las telas con la opción de color «Todos» elegida, y con algún filtro o búsqueda activos SHALL ofrecer «Borrar filtros».

#### Scenario: Borrar filtros
- **WHEN** hay un color, un uso o un texto activos y el usuario pulsa «Borrar filtros»
- **THEN** se limpian los tres y vuelven todas las telas

#### Scenario: Color elegido
- **WHEN** el usuario elige un color, en los filtros o en una tela
- **THEN** ese color se distingue por un visto además de su nombre accesible
