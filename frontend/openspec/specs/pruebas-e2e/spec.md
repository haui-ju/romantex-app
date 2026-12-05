# pruebas-e2e Specification

## Purpose
Detecta en un navegador real que los recorridos principales del cliente siguen funcionando, de forma rápida y repetible.

## Requirements

### Requirement: Pruebas aisladas
Los recorridos SHALL ejecutarse sobre el sitio compilado con la configuración, la API y las imágenes simuladas, y no SHALL contactar servicios externos ni modificar archivos de entorno.

#### Scenario: Sin backend
- **WHEN** se ejecuta `pnpm e2e` sin API ni base levantadas
- **THEN** todos los recorridos pueden pasar

### Requirement: Recorridos cubiertos
Las pruebas SHALL cubrir catálogo con filtros y su borrado, ficha con teclado, asesor con una respuesta en streaming y sus componentes, fallos de la API y del agente, y la vista a 390 px.

#### Scenario: El asesor deja de dibujar una parte
- **WHEN** un cambio hace que las tarjetas de una respuesta no aparezcan
- **THEN** la prueba del asesor falla
