# tema-visual Specification

## Purpose
El sitio usa el sistema de diseño del proyecto para verse igual que el resto de la solución, solo en modo oscuro.

## Requirements

### Requirement: Tokens del sistema de diseño
El sitio SHALL usar los colores, tipografía Inter, radios, sombras y efectos (`--efecto-*`) exportados por el sistema de diseño, y los componentes base SHALL tomar de ellos su apariencia.

#### Scenario: Colores y fuente
- **WHEN** se abre la página inicial
- **THEN** el fondo es `#0E0E0F`, el texto `#F2F2F2`, el acento `#F59E0B` y la fuente Inter

### Requirement: Solo modo oscuro
El sitio SHALL mostrarse en modo oscuro sin importar la preferencia del sistema operativo.

#### Scenario: Sistema en modo claro
- **WHEN** el navegador prefiere el modo claro
- **THEN** el sitio se sigue viendo oscuro
