## ADDED Requirements

### Requirement: Acción para hablar con un asesor
El diccionario SHALL incluir `contact_advisor`, con el texto «Hablar con un asesor» y el mensaje «Quiero hablar con un asesor», sin parámetros. Al pulsarse, el mensaje SHALL pasar de nuevo por el router y llegar al camino de contacto.

#### Scenario: Acción disponible
- **WHEN** se carga el diccionario del repositorio
- **THEN** contiene `contact_advisor` sin parámetros y con un `prompt`

#### Scenario: Ida y vuelta por el router
- **WHEN** se clasifica el mensaje de la acción `contact_advisor`
- **THEN** la intención es `contacto`
