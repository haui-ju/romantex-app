# sitio-estatico Specification

## Purpose
El frontend de ROMANTEX se entrega como un sitio estático que se puede alojar en S3 + CloudFront sin servidor propio.

## Requirements

### Requirement: Exportación estática
La compilación del frontend SHALL producir en `out/` un sitio completo de archivos estáticos, sin necesitar un servidor de aplicación para servirlo.

#### Scenario: Compilar y servir
- **WHEN** se ejecuta `pnpm build` y se sirve `out/` con un servidor de archivos
- **THEN** la página inicial carga con sus estilos y sin errores en la consola

### Requirement: Página inicial base
El sitio SHALL mostrar en español, como página inicial, la vista de catálogo con la marca ROMANTEX y la nota de que es un catálogo de demostración.

#### Scenario: Abrir el sitio
- **WHEN** el usuario abre la raíz del sitio
- **THEN** ve la marca ROMANTEX, el catálogo y la nota, y el documento declara el idioma `es`
