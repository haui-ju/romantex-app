# Tasks

> Rutas relativas a `project/app/data/`. Sin git. Sin API keys: las fuentes de imágenes son públicas.

## 1. Base del proyecto

- [x] 1.1 Crear `requirements.txt` (Pillow, numpy, PyYAML, pytest y, solo para pruebas, playwright), el paquete `catalogo/` con `__main__.py` y subcomandos vacíos (`generar`, `candidatas`, `imagenes`, `validar`, `todo`) y un `README.md` de uso (instalación, `playwright install chromium`, flujo de elección). Verificar: `python -m catalogo --help` lista los cinco subcomandos.
- [x] 1.2 Crear `definiciones/tipos.yaml` con unos 12 tipos de tejido (rango de gramaje, si tiene bucles, consulta de búsqueda de imágenes) y los catálogos de usos, fibras y familias de color de `db.md`. Verificar: prueba que carga el archivo y comprueba que las familias coinciden con las de `db.md`.

## 2. Definiciones y datos (`catalogo-telas`)

- [x] 2.1 Escribir `definiciones/telas.yaml` con unas 20 telas coherentes: código, nombre, tipo, fibras, gramaje, ancho, Martindale, solidez a la luz, marcas (repelente, antimanchas, mascotas, exterior), lavado, descripción corta, usos, precio base, paleta de 8 a 12 colores (nombre, familia, `hex`, tono) y los textos de las cuatro secciones de la ficha. Cubrir los tres caminos del router (telas para mascotas, exterior, cortinas, colores rojos, etc.). Verificar: `python -m catalogo validar --solo-definiciones` sin incidencias.
- [x] 2.2 Implementar la carga y la validación de definiciones: campos obligatorios, código único `AAA-AAA`, fibras que suman 100, reglas de exterior y mascotas, gramaje dentro del rango del tipo, colores únicos por tela, `hex` válido. Verificar: pruebas en `tests/test_definiciones.py` con un caso válido y uno por regla que falla.
- [x] 2.3 Implementar `generar`: ids estables, SKU `<CODIGO>-<COLOR>` sin tildes, precio por color (±8 % con semilla) y stock con semilla; escribir los CSV en `salida/csv/` con las columnas de `db.md` y rutas relativas de imagen. Verificar: prueba de integridad referencial y de encabezados contra `db.md`, y prueba de que dos ejecuciones dan CSV idénticos.
- [x] 2.4 Escribir `salida/manifiesto.json` (semilla, fecha de las definiciones, conteos, hashes, créditos, nota de catálogo de demostración) con claves ordenadas. Verificar: prueba de que los conteos coinciden con las filas de los CSV.

## 3. Fichas (`fichas-tecnicas`)

- [x] 3.1 Generar `documentos.csv` y `fragmentos.csv` (una fila por sección, cuatro por tela, en orden) con el texto de la ficha. Verificar: prueba de orden, de rango de 60 a 250 palabras por sección y de coherencia (mascotas y Martindale, exterior y solidez a la luz).
- [x] 3.2 Agregar a `validar` el aviso de secciones demasiado parecidas entre telas distintas (similitud de palabras por encima de un umbral). Verificar: prueba con dos fichas casi iguales que dispara el aviso.

## 4. Imágenes (`imagenes-catalogo`)

- [x] 4.1 Implementar `candidatas`: búsqueda en Openverse y Wikimedia Commons (3 a 5 por tela, consulta del tipo y de la tela), solo licencias CC0, dominio público o CC BY, caché en `.cache/candidatas/` y reintento ante 429. Verificar: pruebas con las APIs simuladas (licencias NC/ND descartadas; segunda llamada usa la caché; cada candidata trae autor, licencia y URL).
- [x] 4.2 Escribir `.cache/hoja-contacto.html`: candidatas por tela con autor, vista previa recoloreada con un color de prueba, botón de elección y botón «Descargar elecciones.json». Verificar: abrir la hoja con las candidatas simuladas y comprobar que el JSON descargado tiene una entrada por tela elegida.
- [x] 4.3 Implementar el recolor en CIELAB (luminancia como textura, `a` y `b` del destino) y comprobar el ΔE. Verificar: prueba con una foto base sintética que da ΔE ≤ 12 para un rojo, un gris oscuro y un beige, y conserva la desviación de luminancia.
- [x] 4.4 Implementar `imagenes`: exige `elecciones.json` (lista las telas pendientes), descarga la foto base elegida a la caché, genera `salida/imagenes/<SKU>.thumb.webp` (400 × 400, q75) y `<SKU>.webp` (1200 px máx., q80, sin agrandar), sin EXIF ni XMP, y completa los créditos en `variantes.csv` y en el manifiesto. Verificar: pruebas de tamaños, ausencia de metadatos, telas pendientes y créditos no vacíos.
- [x] 4.5 Ejecutar el flujo real con el usuario: `candidatas` con su key, el usuario elige en la hoja de contacto y guarda `elecciones.json`, luego `imagenes`. Verificar: hay dos WebP por variante y el usuario revisa una muestra de 10 tarjetas.

## 5. Integración

- [x] 5.1 Implementar `validar` completo (definiciones, CSV, fichas, imágenes, manifiesto) con código de salida distinto de cero si hay incidencias, y `todo` (generar → imagenes → validar). Verificar: `python -m catalogo todo` termina con código 0 sobre la salida real.
- [x] 5.2 Correr toda la batería sin red: `pytest tests/`. Verificar: todas las pruebas pasan.
- [x] 5.3 Documentar en `README.md` la estructura de `salida/`, las rutas relativas que el backend prefija con `CDN_BASE_URL` y que el catálogo es de demostración. Verificar: el README describe cada carpeta de `salida/` y el orden de carga de los CSV.

## Workflow follow-up

- Archivar con `/opsx:archive catalogo-demostracion` (desde `project/app/data`).
- Siguiente: `backend` change `base-de-datos` carga `salida/csv/` (negocio y rag, con el texto de las fichas); `infra` sube `salida/imagenes/` a S3.
