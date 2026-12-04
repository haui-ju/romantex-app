# imagenes-catalogo Specification

## Purpose

Produce las imágenes del catálogo de demostración a partir de fotos con licencia libre (CC0 o CC BY) de Openverse y Wikimedia Commons, elegidas por el usuario, recoloreadas al color exacto de cada variante y con crédito, en dos tamaños WebP.

## Requirements

### Requirement: Candidatas desde bancos con licencia libre
Para cada tela, el generador SHALL buscar entre 3 y 5 fotos candidatas en las APIs públicas de Openverse y Wikimedia Commons (sin API key) con una consulta declarada en las definiciones, aceptando solo licencias CC0, dominio público o CC BY, SHALL guardarlas en `data/.cache/` con su id, fuente, autor, licencia, URL de la página y URL de la imagen, y SHALL escribir una hoja de contacto HTML que muestre las candidatas por tela con su licencia.

#### Scenario: Licencia no permitida
- **WHEN** un resultado de la búsqueda tiene licencia no comercial, sin derivadas o desconocida (por ejemplo CC BY-NC o CC BY-ND)
- **THEN** se descarta y no aparece en la hoja de contacto

#### Scenario: Caché
- **WHEN** se vuelven a pedir candidatas para una tela que ya las tiene en caché
- **THEN** no se repite la solicitud salvo que se pida explícitamente

### Requirement: Elección humana de la foto base
La foto base de cada tela SHALL ser la que elige el usuario en la hoja de contacto, registrada en un archivo de elecciones versionado (tela → fuente e id de la foto). El generador de imágenes SHALL negarse a construir las imágenes de una tela sin elección.

#### Scenario: Tela sin elegir
- **WHEN** se construyen imágenes y una tela no tiene foto elegida
- **THEN** el comando lista las telas pendientes y no genera imágenes de ellas

### Requirement: Recolor fiel al dato
La imagen de cada variante SHALL derivarse de la foto base de su tela recoloreada al `hex` de la variante, conservando la textura y la iluminación de la foto. El color medio de la imagen resultante SHALL quedar cerca del `hex` declarado (diferencia ΔE de CIELAB menor o igual a 12).

#### Scenario: Variante roja
- **WHEN** se construye la imagen de una variante con `hex` `#9B1B30`
- **THEN** su color medio está a ΔE ≤ 12 de `#9B1B30` y la imagen conserva la variación de luminancia de la foto base

### Requirement: Dos tamaños WebP sin metadatos
Cada variante SHALL tener `imagenes/<SKU>.thumb.webp` de 400 × 400 (recorte cuadrado centrado, calidad 75) e `imagenes/<SKU>.webp` de 1200 px en el lado mayor (calidad 80, sin agrandar si la base es menor). Ninguna imagen SHALL conservar metadatos EXIF, XMP ni ICC distintos de sRGB.

#### Scenario: Tamaños
- **WHEN** se inspeccionan las imágenes de una variante
- **THEN** la miniatura mide 400 × 400, la normal mide como máximo 1200 px en su lado mayor y ninguna tiene EXIF

### Requirement: Crédito por variante
Cada variante SHALL registrar autor, URL de la página original y licencia de su foto base con la nota «(color modificado)», por ejemplo «CC BY 4.0 (color modificado)», en su fila de la semilla de `negocio.variantes`, y el manifiesto SHALL listar los créditos por foto base.

#### Scenario: Crédito heredado
- **WHEN** se lee una variante de la semilla
- **THEN** `imagen_autor`, `imagen_fuente_url` e `imagen_licencia` no están vacíos y coinciden con la foto base de su tela
