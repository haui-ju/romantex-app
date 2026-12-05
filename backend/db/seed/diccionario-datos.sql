-- usuario: carga
-- Semilla del diccionario de datos. El paso `semilla` la ejecuta solo si el diccionario está vacío: después la
-- base es la fuente de verdad (se edita allí y luego `reembed`). Los embeddings y los valores de ejemplo de las
-- columnas con `modo_valores` los completa `reembed`.

INSERT INTO diccionario_datos.tablas (esquema, nombre, descripcion) VALUES
('negocio', 'v_catalogo',
 'Catálogo de telas de ROMANTEX con una fila por variante, es decir, una tela en un color. Reúne en una sola fila los datos de la tela (tipo de tejido, composición, resistencia, usos, cuidado), del color y del precio, y es la vista que se consulta para responder preguntas sobre qué telas hay, cuánto cuestan y qué características tienen.');

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'variante_id', 'integer',
  'Identificador numérico de la variante (la tela en un color).',
  ARRAY['id de variante', 'código interno']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'sku', 'text',
  'Código único de la variante, formado por el código de la tela y el color en mayúsculas, por ejemplo CHN-PRE-RUBI.',
  ARRAY['código', 'referencia', 'código de producto']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'tela_id', 'smallint',
  'Identificador numérico de la tela; las variantes de una misma tela comparten este valor.',
  ARRAY['id de tela']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'tela', 'text',
  'Nombre comercial de la tela, por ejemplo Chenille Premium. Se filtra por nombre exacto o con ILIKE.',
  ARRAY['nombre de la tela', 'modelo', 'producto']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'codigo_tela', 'text',
  'Código corto de la tela, de la forma AAA-AAA, por ejemplo CHN-PRE.',
  ARRAY['código de tela']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'tipo_tejido', 'text',
  'Tipo de tejido de la tela, como chenille, lino, terciopelo o blackout. Escrito en minúsculas inicial mayúscula tal como está en la base.',
  ARRAY['tejido', 'tipo de tela', 'clase de tela']::text[], 'distintos'
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'color', 'text',
  'Nombre comercial del color de la variante, por ejemplo Rubí o Azul Marino. Se filtra por nombre exacto.',
  ARRAY['tono comercial', 'nombre del color']::text[], 'distintos'
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'familia', 'text',
  'Color general para buscar por palabra corriente, como rojo, azul o gris. Es el campo para preguntas del tipo «telas rojas». Los valores van en minúscula.',
  ARRAY['color', 'color general', 'gama']::text[], 'distintos'
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'hex', 'character(7)',
  'Código exacto del color en formato',
  ARRAY['código de color', 'color exacto']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'tono', 'text',
  'Intensidad del color, uno de claro, medio u oscuro.',
  ARRAY['claridad', 'intensidad', 'matiz']::text[], 'distintos'
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'precio_metro', 'numeric(8,2)',
  'Precio por metro en soles (PEN). Sirve para filtrar y ordenar por precio.',
  ARRAY['precio', 'costo', 'cuánto cuesta', 'valor por metro']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'stock_metros', 'numeric(8,1)',
  'Metros disponibles de la variante. Sirve para saber si hay existencias suficientes.',
  ARRAY['stock', 'disponibilidad', 'existencias', 'metros disponibles']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'activo', 'boolean',
  'Verdadero si la variante está a la venta.',
  ARRAY['disponible', 'a la venta', 'vigente']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'fibras', 'text',
  'Composición de la tela como texto con porcentajes, por ejemplo «85 % poliéster, 15 % algodón». Se busca con ILIKE sobre el nombre de la fibra.',
  ARRAY['composición', 'material', 'de qué está hecha']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'usos', 'text[]',
  'Lista de usos recomendados de la tela, como tapicería, cortinas, cojines, exterior, ropa de cama, manteles o cabeceras. Se filtra con = ANY(usos).',
  ARRAY['para qué sirve', 'aplicación', 'destino']::text[], 'distintos_de_lista'
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'gramaje_gm2', 'integer',
  'Peso de la tela en gramos por metro cuadrado. A mayor gramaje, tela más gruesa.',
  ARRAY['peso', 'grosor', 'gramaje']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'ancho_cm', 'integer',
  'Ancho útil del rollo en centímetros.',
  ARRAY['ancho', 'medida del rollo']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'martindale_ciclos', 'integer',
  'Resistencia a la abrasión en ciclos Martindale. Más de 30 000 ciclos se considera uso intenso.',
  ARRAY['resistencia', 'durabilidad', 'abrasión', 'aguante']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'solidez_luz', 'smallint',
  'Solidez del color a la luz en una escala de 1 a 8. Valores de 6 o más resisten el sol.',
  ARRAY['resistencia al sol', 'resistencia a la luz', 'no se destiñe']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'repelente_agua', 'boolean',
  'Verdadero si la tela repele el agua.',
  ARRAY['impermeable', 'resistente al agua', 'repele líquidos']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'antimanchas', 'boolean',
  'Verdadero si la tela tiene acabado antimanchas.',
  ARRAY['resistente a manchas', 'fácil de limpiar']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'apto_mascotas', 'boolean',
  'Verdadero si la tela es apta para hogares con mascotas, es decir, resistente y sin bucles que enganchen las uñas.',
  ARRAY['para mascotas', 'para gatos', 'para perros', 'pet friendly']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'apto_exterior', 'boolean',
  'Verdadero si la tela es apta para exterior, con buena solidez a la luz y repelente al agua.',
  ARRAY['para terraza', 'para jardín', 'para piscina', 'de exterior', 'intemperie']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'lavado', 'text',
  'Instrucciones de cuidado y lavado de la tela.',
  ARRAY['cuidado', 'limpieza', 'cómo se lava', 'mantenimiento']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'descripcion_corta', 'text',
  'Descripción de una línea de la tela, la que se muestra en las tarjetas.',
  ARRAY['resumen', 'descripción']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'imagen_miniatura_url', 'text',
  'Dirección de la miniatura de 400 por 400 de la variante, para mostrar en tarjetas.',
  ARRAY['foto pequeña', 'miniatura']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, sinonimos, modo_valores)
SELECT id, 'imagen_url', 'text',
  'Dirección de la imagen grande de la variante.',
  ARRAY['foto', 'imagen']::text[], NULL
FROM diccionario_datos.tablas WHERE esquema = 'negocio' AND nombre = 'v_catalogo';

INSERT INTO diccionario_datos.ejemplos (pregunta, sql, tablas_usadas) VALUES
('¿Qué telas rojas tienen?',
 'SELECT DISTINCT tela, color, precio_metro FROM negocio.v_catalogo WHERE familia = ''rojo'' AND activo ORDER BY tela, color LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('Muéstrame telas para exterior',
 'SELECT DISTINCT tela, tipo_tejido, precio_metro FROM negocio.v_catalogo WHERE apto_exterior ORDER BY tela LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('Telas del catálogo con uso en tapicería',
 'SELECT DISTINCT tela, tipo_tejido, martindale_ciclos FROM negocio.v_catalogo WHERE ''tapicería'' = ANY(usos) ORDER BY martindale_ciclos DESC LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('Telas del catálogo con uso en cortinas',
 'SELECT DISTINCT tela, tipo_tejido, ancho_cm FROM negocio.v_catalogo WHERE ''cortinas'' = ANY(usos) ORDER BY tela LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('Telas aptas para mascotas',
 'SELECT DISTINCT tela, martindale_ciclos, antimanchas FROM negocio.v_catalogo WHERE apto_mascotas ORDER BY martindale_ciclos DESC LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('¿Cuáles son las telas más baratas?',
 'SELECT tela, color, precio_metro FROM negocio.v_catalogo WHERE activo ORDER BY precio_metro ASC LIMIT 10',
 ARRAY['negocio.v_catalogo']::text[]),
('Telas de menos de 50 soles el metro',
 'SELECT DISTINCT tela, MIN(precio_metro) AS desde FROM negocio.v_catalogo WHERE precio_metro < 50 GROUP BY tela ORDER BY desde LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('¿Qué colores tiene el Chenille Premium?',
 'SELECT color, familia, precio_metro, stock_metros FROM negocio.v_catalogo WHERE tela = ''Chenille Premium'' ORDER BY color',
 ARRAY['negocio.v_catalogo']::text[]),
('¿Cuánto cuesta la tela Terciopelo Real en azul?',
 'SELECT color, precio_metro FROM negocio.v_catalogo WHERE tela = ''Terciopelo Real'' AND familia = ''azul''',
 ARRAY['negocio.v_catalogo']::text[]),
('¿Hay telas antimanchas?',
 'SELECT DISTINCT tela, tipo_tejido FROM negocio.v_catalogo WHERE antimanchas ORDER BY tela LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('¿Qué telas repelen el agua?',
 'SELECT DISTINCT tela, antimanchas FROM negocio.v_catalogo WHERE repelente_agua ORDER BY tela LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('Telas de lino',
 'SELECT DISTINCT tela, fibras FROM negocio.v_catalogo WHERE fibras ILIKE ''%lino%'' ORDER BY tela LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('¿Qué telas tienen más de 50 000 ciclos Martindale?',
 'SELECT DISTINCT tela, martindale_ciclos FROM negocio.v_catalogo WHERE martindale_ciclos > 50000 ORDER BY martindale_ciclos DESC LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('Telas gruesas para tapicería',
 'SELECT DISTINCT tela, gramaje_gm2 FROM negocio.v_catalogo WHERE ''tapicería'' = ANY(usos) AND gramaje_gm2 >= 340 ORDER BY gramaje_gm2 DESC LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('¿Qué telas tienen un ancho de al menos 280 cm?',
 'SELECT DISTINCT tela, ancho_cm FROM negocio.v_catalogo WHERE ancho_cm >= 280 ORDER BY ancho_cm DESC LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('¿Qué telas hay en colores oscuros?',
 'SELECT DISTINCT tela, color FROM negocio.v_catalogo WHERE tono = ''oscuro'' ORDER BY tela, color LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('¿Qué tipos de tela venden?',
 'SELECT DISTINCT tipo_tejido FROM negocio.v_catalogo ORDER BY tipo_tejido',
 ARRAY['negocio.v_catalogo']::text[]),
('Telas de color beige para cojines',
 'SELECT DISTINCT tela, color FROM negocio.v_catalogo WHERE familia = ''beige'' AND ''cojines'' = ANY(usos) ORDER BY tela, color LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('¿Cuántas variantes tiene cada tela?',
 'SELECT tela, COUNT(*) AS variantes FROM negocio.v_catalogo GROUP BY tela ORDER BY variantes DESC, tela LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('Telas para exterior con buena resistencia al sol',
 'SELECT DISTINCT tela, solidez_luz FROM negocio.v_catalogo WHERE apto_exterior AND solidez_luz >= 7 ORDER BY solidez_luz DESC LIMIT 20',
 ARRAY['negocio.v_catalogo']::text[]),
('¿Qué stock hay de la variante CHN-PRE-RUBI?',
 'SELECT sku, stock_metros FROM negocio.v_catalogo WHERE sku = ''CHN-PRE-RUBI''',
 ARRAY['negocio.v_catalogo']::text[]),
('Compara Chenille Premium con Terciopelo Real',
 'SELECT DISTINCT tela, tipo_tejido, gramaje_gm2, martindale_ciclos, solidez_luz, antimanchas, apto_mascotas FROM negocio.v_catalogo WHERE tela IN (''Chenille Premium'', ''Terciopelo Real'')',
 ARRAY['negocio.v_catalogo']::text[]);
