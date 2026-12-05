# tema-visual Specification

## Purpose
El sitio usa el sistema de diseño del proyecto para verse igual que el resto de la solución, solo en modo oscuro.

## Requirements

### Requirement: Tokens del sistema de diseño
El sitio SHALL usar los colores, tipografías (Inter para el texto, Instrument Serif para titulares), radios, sombras y efectos (`--efecto-*`) exportados por el sistema de diseño, y los componentes base SHALL tomar de ellos su apariencia.

#### Scenario: Colores y fuente
- **WHEN** se abre la página inicial
- **THEN** el fondo es `#0B0A09`, el texto `#F4EFE7`, el acento `#F59E0B`, los titulares usan Instrument Serif y el texto Inter

### Requirement: Solo modo oscuro
El sitio SHALL mostrarse en modo oscuro sin importar la preferencia del sistema operativo.

#### Scenario: Sistema en modo claro
- **WHEN** el navegador prefiere el modo claro
- **THEN** el sitio se sigue viendo oscuro

### Requirement: Movimiento reducido y respaldo
El sitio SHALL detener las animaciones cuando el usuario pide reducir movimiento y SHALL mostrar un fondo estático del mismo color si el navegador no admite WebGL.

#### Scenario: Reducir movimiento
- **WHEN** el sistema pide reducir movimiento
- **THEN** la seda de la portada queda quieta
