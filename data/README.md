# Catálogo de demostración de ROMANTEX

Genera el catálogo de demostración: unas 20 telas con ficha técnica y unas 200 variantes por color. Se basa en el tipo de telas que vende ROMANTEX; **no son datos oficiales de la empresa**.

## Instalación

```bash
uv sync                              # crea .venv e instala lo de pyproject.toml / uv.lock
uv run playwright install chromium   # solo para las pruebas de la hoja de contacto
```

Los comandos se ejecutan con `uv run python -m catalogo ...`. Las dependencias se agregan con `uv add <paquete>` (o `uv add --dev` para las de pruebas) y quedan en `pyproject.toml` y `uv.lock`.

## Uso

```bash
python -m catalogo --help
python -m catalogo generar                 # semilla SQL, fichas en texto y manifiesto
python -m catalogo candidatas              # fotos base candidatas + hoja de contacto
python -m catalogo imagenes                # WebP por variante (exige elecciones.json)
python -m catalogo validar                 # valida todo; código distinto de cero si hay incidencias
python -m catalogo todo                    # generar, imagenes y validar
```

## Flujo de elección de la foto base

1. `python -m catalogo candidatas` guarda las candidatas en `.cache/` y escribe `.cache/hoja-contacto.html`.
2. Abre la hoja de contacto en el navegador, elige una foto por tela y usa «Descargar elecciones.json».
3. Guarda el archivo como `elecciones.json` en esta carpeta y ejecuta `python -m catalogo imagenes`.

## Estructura de `salida/`

| Carpeta o archivo | Contenido |
|---|---|
| `salida/sql/` | La semilla: `01-negocio.sql` (esquema `negocio`) y `02-rag.sql` (`rag.fragmentos`, el texto de las fichas: cuatro secciones por tela). Cada tabla es un `INSERT … ON CONFLICT DO NOTHING`. Los embeddings y el `tsv` no van: los calcula el backend. |
| `salida/imagenes/` | Por variante, `<SKU>.thumb.webp` (400 × 400) y `<SKU>.webp` (1200 px de lado mayor), sin metadatos. |
| `salida/manifiesto.json` | Semilla, fecha de las definiciones, conteos por tabla, hash de cada archivo, créditos de las fotos base y la nota de catálogo de demostración. |
| `salida/csv/` | **Obsoleto.** Se conserva solo porque el backend aún lo lee; el change `semilla-mantenimiento` lo quita. No se actualiza si cambian las definiciones. |

### Orden de ejecución

`01-negocio.sql` y luego `02-rag.sql`, ambos con el usuario `carga` (primera línea de cada archivo). Dentro de `01-negocio.sql` el orden evita violar llaves foráneas: `tipos_tejido`, `fibras`, `usos`, `colores`, `telas`, `tela_fibras`, `tela_usos`, `variantes`.

### Qué hace y qué no hace la semilla

- Se ejecuta **una vez sobre una base vacía**.
- Repetirla no cambia lo que el negocio editó (un precio, un stock), pero **repone lo que haya borrado**.
- Los `id` van explícitos; las secuencias las alinea el backend (change `semilla-mantenimiento`).

### Rutas relativas

Las columnas `imagen_miniatura_url` e `imagen_url` de `variantes` guardan rutas relativas a `salida/`, por ejemplo `imagenes/CHN-PRE-RUBI.webp`. Quien carga la base (el backend) les antepone `CDN_BASE_URL`; así el catálogo no depende del dominio de CloudFront.

### Créditos de las imágenes

Cada variante hereda el autor, la página original y la licencia de la foto base de su tela, con la nota «(color modificado)» (por ejemplo, «CC BY 4.0 (color modificado)»). Solo se usan fotos CC0, de dominio público o CC BY.

## Catálogo de demostración

Las telas, sus propiedades, precios, stock y textos son datos de demostración: se basan en el tipo de telas que vende ROMANTEX, pero **no son datos oficiales de la empresa**. El manifiesto lo declara.

## Reproducibilidad

Con las mismas definiciones, la misma semilla (`20261129` por defecto) y el mismo `elecciones.json`, la salida es la misma. La fecha del manifiesto es la de las definiciones, salvo que se indique `--fecha`.

## Pruebas

```bash
uv run pytest
```

Las pruebas no usan red: las APIs de imágenes se simulan y las fotos base se generan por código. La prueba de la hoja de contacto usa Chromium de Playwright.
