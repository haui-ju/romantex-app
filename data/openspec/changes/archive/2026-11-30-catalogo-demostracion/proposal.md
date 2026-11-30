# Proposal

## Why

El asistente necesita un catálogo con forma real para demostrar el Text-to-SQL, la búsqueda híbrida y las tarjetas con imagen, y ROMANTEX no entregó datos oficiales. Este change genera un catálogo de demostración coherente y reproducible (unas 20 telas y 200 variantes por color, con fichas técnicas e imágenes con crédito) que cargan el backend (`base-de-datos`) y la infraestructura (S3 + CloudFront).

## What Changes

- Nuevo generador en `data/` (Python) con un solo punto de entrada y subcomandos: generar datos y fichas, buscar candidatas de imagen, construir imágenes, validar y un `todo` que encadena los pasos que no requieren elección humana.
- **Definiciones curadas** de las ~20 telas (tipo de tejido, composición, propiedades técnicas, usos, paleta de colores y textos de ficha por sección) en un archivo versionado; el script solo deriva variantes, precios y stock con semilla fija.
- **CSV por tabla** de `negocio` según `db.md`: `tipos_tejido`, `telas`, `fibras`, `tela_fibras`, `usos`, `tela_usos`, `colores`, `variantes`, más `documentos` y `fragmentos` de `rag`, con rutas relativas para las imágenes.
- **Fichas técnicas**: texto por secciones (`descripcion`, `usos`, `especificaciones`, `cuidado`) en `documentos.csv` y `fragmentos.csv` para el esquema `rag`. No se generan PDF: toda la información vive en la base de datos.
- **Imágenes**: candidatas de Openverse y Wikimedia Commons (3 a 5 por tela, solo CC0, dominio público o CC BY) en una hoja de contacto HTML para que el usuario elija una foto base por tela; recolor por código al `hex` de cada variante; WebP sin metadatos en miniatura 400 × 400 y normal de 1200 px; crédito por variante.
- **Validaciones** de coherencia (fibras que suman 100, combinación tela-color única, `hex` válido, reglas por tipo de tejido) y `manifiesto.json` con conteos, semilla, hashes y créditos.
- No hace falta ninguna API key; las descargas quedan en `data/.cache/` (ignorado por git).

## Capabilities

### New Capabilities

- `catalogo-telas`: generación reproducible de telas, variantes y tablas de `negocio` en CSV, con sus validaciones de coherencia y el manifiesto.
- `imagenes-catalogo`: búsqueda de candidatas en Openverse y Wikimedia Commons, elección de la foto base por el usuario, recolor por variante, WebP en dos tamaños y créditos.
- `fichas-tecnicas`: texto de cada ficha por secciones para el RAG.

### Modified Capabilities

Ninguna (es el primer change de esta carpeta).

## Impact

- **Código nuevo:** `data/` (generador, definiciones, pruebas) y `data/salida/` con CSV, fichas, imágenes y manifiesto.
- **Dependencias:** Pillow, NumPy y PyYAML (Playwright solo para probar la hoja de contacto); red solo para las APIs de Openverse y Wikimedia Commons.
- **Consumidores:** `backend` (`base-de-datos`: carga de `negocio` y de `rag`) e `infra` (sube `imagenes/` a S3). Ambos componen la URL final con la base de CloudFront.
- **Externo:** APIs públicas de Openverse y Wikimedia Commons (sin key; una búsqueda por tela y fuente).
- **Texto:** el catálogo se declara de demostración; no son datos oficiales de ROMANTEX.
