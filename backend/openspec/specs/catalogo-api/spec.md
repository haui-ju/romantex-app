# catalogo-api Specification

## Purpose
Entregar a la página web el catálogo de telas a la venta y el detalle de cada variante, leídos de la base en el momento.

## Requirements

### Requirement: Lista del catálogo
`GET /products` SHALL responder `{"telas": [...]}` con todas las telas que tengan al menos una variante a la venta, sin paginar. Cada tela SHALL llevar `codigo`, `nombre`, `tipo_tejido`, `descripcion_corta`, `usos`, `repelente_agua`, `antimanchas`, `apto_mascotas`, `apto_exterior` y `variantes`.

#### Scenario: Telas con sus colores
- **WHEN** se pide la lista
- **THEN** cada variante trae `sku`, `color`, `familia`, `hex`, `tono`, `precio_metro`, `moneda` `PEN`, `stock_metros`, `imagen_miniatura_url` e `imagen_url`

#### Scenario: Variante inactiva
- **WHEN** una variante no está a la venta
- **THEN** no aparece, y una tela sin ninguna a la venta tampoco

### Requirement: Detalle de una variante
`GET /products/{sku}` SHALL responder `tela` (los campos de la lista sin `variantes`, más `fibras`, `gramaje_gm2`, `ancho_cm`, `martindale_ciclos`, `solidez_luz` y `lavado`), `variante` (con `credito`: `autor`, `fuente_url`, `licencia`), `otros_colores` (`sku`, `color`, `hex`, `imagen_miniatura_url`) y `ficha` (`seccion`, `texto`). Los campos nulos en la base SHALL ir como `null`.

#### Scenario: Detalle completo
- **WHEN** se pide un SKU a la venta
- **THEN** `otros_colores` trae las demás variantes a la venta de esa tela, sin la pedida, y `ficha` sus secciones en orden

#### Scenario: No disponible
- **WHEN** el SKU no existe o no está a la venta
- **THEN** responde 404 con un mensaje en español

### Requirement: Mismo criterio de venta que el chat
Una variante SHALL estar a la venta en estos endpoints exactamente cuando puede mostrarse en una tarjeta del chat.

#### Scenario: Sin existencias
- **WHEN** una variante activa tiene `stock_metros` 0
- **THEN** aparece, con ese stock

### Requirement: Base no disponible
Sin `DATABASE_URL_APP` o si la base no responde, ambos endpoints SHALL responder 503 con un mensaje en español, sin datos de conexión.

#### Scenario: Base caída
- **WHEN** la base no responde
- **THEN** responde 503 y el log registra el fallo sin la contraseña
