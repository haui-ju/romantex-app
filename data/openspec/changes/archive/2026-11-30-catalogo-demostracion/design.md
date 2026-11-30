# Design

## Context

Ver `proposal.md` (Why). Restricciones que condicionan el enfoque:

- El esquema `negocio` está fijado en `db.md` (raíz de INN): ocho tablas, nombres en español, `variantes` con columnas de imagen y crédito.
- El RAG necesita texto natural y variado; la búsqueda híbrida filtra por `apto_mascotas`, usos, etc., y luego busca por similitud.
- Las imágenes se sirven desde S3 + CloudFront; el dominio se conoce recién al desplegar.
- Las imágenes salen de Openverse y Wikimedia Commons, que no piden API key. Solo se aceptan CC0, dominio público o CC BY: permiten modificar (recolor) y uso libre; CC BY exige crédito, que aquí se da siempre.

## Goals / Non-Goals

**Goals:**
- Un catálogo que parezca real y que haga lucir los tres caminos del router (consulta, recomendación, contacto).
- Reproducible: mismas definiciones + misma semilla + mismas elecciones = misma salida.
- Que el color de cada imagen coincida con el dato de la variante.

**Non-Goals:**
- Cargar la base o generar embeddings (lo hace `backend`, change `base-de-datos`).
- Subir archivos a S3 (lo hace `infra`).
- Generar texto con un modelo de lenguaje en tiempo de ejecución.

## Decisions

1. **Definiciones curadas en YAML, no propiedades aleatorias.** `data/definiciones/telas.yaml` contiene las ~20 telas con sus propiedades, paleta y textos por sección (redactados durante el apply y revisados). `data/definiciones/tipos.yaml` fija por tipo de tejido el rango de gramaje, si tiene bucles y la consulta de búsqueda de imágenes. El azar (con semilla) solo decide precio por color (±8 % sobre el precio base de la tela) y stock. *Alternativa descartada:* propiedades aleatorias por rango, porque producen combinaciones absurdas y fichas genéricas que empeoran el RAG.

2. **Tipos de tejido previstos** (unos 10): chenille, lino, terciopelo, jacquard, microfibra tipo gamuza, bouclé, lona de algodón, acrílico para exterior, blackout, voile, pana y ecocuero. Usos: tapicería, cortinas, cojines, exterior, ropa de cama, manteles y cabeceras. Familias de color: las de `db.md`.

3. **Un solo script con subcomandos** (`python -m catalogo <subcomando>`): `generar` (CSV de `negocio` y de `rag` + manifiesto parcial), `candidatas` (Openverse y Wikimedia Commons + hoja de contacto), `imagenes` (recolor + WebP), `validar` y `todo` (generar → imagenes → pdf → validar). Estructura: `data/catalogo/` (paquete), `data/definiciones/`, `data/plantillas/ficha.html`, `data/elecciones.json`, `data/salida/{csv,fichas,imagenes}/`, `data/salida/manifiesto.json`, `data/tests/`.

4. **Elección con hoja de contacto.** `candidatas` escribe `data/.cache/hoja-contacto.html`: una fila por tela con sus candidatas, un botón por foto y un botón «Descargar elecciones.json». El usuario guarda ese archivo como `data/elecciones.json` (versionado). Así la elección es explícita y reproducible. *Alternativa descartada:* elegir la primera candidata automáticamente, porque la calidad de la textura es lo que hace creíble la demo.

5. **Recolor en CIELAB.** Se convierte la foto base a Lab, se toma la luminancia como textura (`L - media(L)`), y se compone el color destino: `L' = L_destino + k·(L - media(L))`, `a' = a_destino`, `b' = b_destino`, con `k` ajustado para que las variantes oscuras no pierdan detalle ni las claras se saturen. Luego se vuelve a sRGB. Se exige que la base sea un primer plano de tela que llene el encuadre; la consulta de búsqueda y la elección humana lo garantizan. *Alternativa descartada:* tinte por multiplicación en RGB, que apaga los colores claros y no llega al `hex` declarado.

6. **WebP con Pillow**, sin `exif`, `icc_profile` ni `xmp`; miniatura por recorte cuadrado centrado y reducción LANCZOS; normal con `thumbnail` (no agranda).

7. **Sin PDF.** Toda la información de la tela vive en la base (`negocio` y `rag`); el cliente la ve en tarjetas y tablas del chat. Un PDF por tela duplicaría datos, ocuparía espacio y habría que regenerarlo con cada tela nueva.

8. **Rutas relativas en los CSV.** `imagen_miniatura_url` e `imagen_url` guardan `imagenes/…`. El backend las prefija con `CDN_BASE_URL` al cargar. Así el catálogo no depende del dominio de CloudFront.

9. **Reproducibilidad.** Semilla por defecto fija (`20261129`), orden estable al escribir CSV, JSON con claves ordenadas, la fecha del manifiesto se toma de la fecha de las definiciones (no del reloj) salvo `--fecha`. Los hashes del manifiesto cubren CSV, fichas e imágenes.

10. **Dependencias** en `data/requirements.txt`: Pillow, numpy, PyYAML y, solo para pruebas, playwright (hoja de contacto). Pruebas con pytest, sin red: las APIs de imágenes se simulan y las fotos base de prueba se generan por código.

## Risks / Trade-offs

- [Una foto base con fondo o sombras fuertes se recolorea mal] → la hoja de contacto muestra una vista previa recoloreada de cada candidata con un color de prueba; la elección humana descarta las malas.
- [Límite de solicitudes de las APIs públicas] → una búsqueda por tela y caché en `data/.cache/`; reintento con espera ante 429.
- [Peso del repositorio por las imágenes (≈50 MB)] → ver pregunta abierta sobre versionar `data/salida/`.
- [Textos de ficha muy parecidos entre telas] → la validación mide la similitud entre secciones de telas distintas y avisa si dos secciones se parecen demasiado.

## Migration Plan

Primer change de la carpeta; no hay datos previos. Para volver atrás basta borrar `data/salida/`.

## Open Questions

- ¿Se versiona `data/salida/` (CSV, fichas e imágenes) o solo las definiciones y `elecciones.json`, regenerando la salida antes de desplegar? Por defecto se versiona, para que backend e infra no tengan que volver a descargar imágenes. No cambia las tareas.
