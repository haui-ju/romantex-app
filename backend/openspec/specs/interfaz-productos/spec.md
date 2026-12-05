# interfaz-productos Specification

## Purpose
Mostrar telas concretas como tarjetas o tabla comparativa, con los datos puestos por el sistema y no por el modelo.

## Requirements

### Requirement: Consulta de variantes por sku
El sistema SHALL ofrecer un servicio que, dado una lista de skus, devuelva las variantes de `negocio.v_catalogo` que existen y están a la venta (`activo`), con los datos de tarjeta (id, sku, nombre, color, precio por metro, moneda `PEN`, imágenes) y de comparación. Los skus desconocidos o inactivos SHALL omitirse. El servicio SHALL conservar el orden pedido y no repetir.

#### Scenario: Skus válidos e inválidos
- **WHEN** se piden `CHN-PRE-RUBI` y `NO-EXISTE`
- **THEN** solo se devuelve la variante de `CHN-PRE-RUBI`

#### Scenario: Base no disponible
- **WHEN** la base no responde
- **THEN** el servicio falla con un error propio sin datos de conexión

### Requirement: Tool de tarjetas de producto
El modelo SHALL pedir tarjetas con `show_product_cards(skus)`, con entre 1 y 6 skus. Los datos de cada tarjeta SHALL salir de la base, no del modelo. La tool SHALL decirle al modelo qué skus mostró y cuáles descartó.

#### Scenario: Tarjetas con un sku inventado
- **WHEN** el modelo pide un sku válido y uno inexistente
- **THEN** se muestra una tarjeta y el modelo recibe que el otro sku se descartó

#### Scenario: Todo descartado
- **WHEN** ningún sku existe
- **THEN** no se muestra ninguna tarjeta y el modelo recibe el motivo

### Requirement: Tool de tabla comparativa
El modelo SHALL pedir una tabla con `show_comparison_table(skus)`, con entre 2 y 4 skus. La tabla SHALL tener una columna por variante, con el nombre de la tela y el color, y filas fijas con precio, ancho, composición, gramaje, Martindale y características (antimanchas, mascotas, exterior, repelente). Con menos de 2 variantes válidas no SHALL mostrarse tabla.

#### Scenario: Comparar tres telas
- **WHEN** el modelo pide la tabla de 3 skus válidos
- **THEN** la parte tiene 3 columnas y cada fila 3 valores

#### Scenario: Una sola válida
- **WHEN** solo 1 de los 2 skus pedidos existe
- **THEN** no se muestra tabla y el modelo recibe que no se pudo comparar

### Requirement: Entrega de tarjetas y tabla
`POST /chat` SHALL enviar `data-product_cards` y `data-comparison_table` después del texto y antes de `data-actions`, una sola parte de cada tipo, sin repetir skus, y no SHALL enviarlas si la respuesta falla.

#### Scenario: Orden de las partes
- **WHEN** el modelo pide tarjetas y botones y luego redacta
- **THEN** el flujo trae el texto, `data-product_cards`, `data-actions` y `finish`

### Requirement: Tools de interfaz disponibles solo con la base
Las tools de interfaz SHALL ofrecerse a consulta y recomendación solo si el servicio de variantes está configurado.

#### Scenario: Sin configuración
- **WHEN** falta la configuración de la base
- **THEN** el modelo no recibe `show_product_cards` ni `show_comparison_table` y el servidor arranca igual

### Requirement: Skus al alcance del modelo
`search_fabrics` SHALL listar bajo cada tela sus variantes a la venta con sku, color y precio. El prompt del SQL SHALL pedir un `sku` de ejemplo por tela (una fila por tela) y un `sku` por variante solo cuando la pregunta sea por colores o variantes concretas.

#### Scenario: Ficha con variantes
- **WHEN** la búsqueda devuelve una tela
- **THEN** el texto para el modelo incluye sus skus
