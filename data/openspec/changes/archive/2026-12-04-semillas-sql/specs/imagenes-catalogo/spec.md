## MODIFIED Requirements

### Requirement: Crédito por variante
Cada variante SHALL registrar autor, URL de la página original y licencia de su foto base con la nota «(color modificado)», por ejemplo «CC BY 4.0 (color modificado)», en su fila de la semilla de `negocio.variantes`, y el manifiesto SHALL listar los créditos por foto base.

#### Scenario: Crédito heredado
- **WHEN** se lee una variante de la semilla
- **THEN** `imagen_autor`, `imagen_fuente_url` e `imagen_licencia` no están vacíos y coinciden con la foto base de su tela
