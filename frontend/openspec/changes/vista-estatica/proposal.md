## Why

La base está lista y la dirección visual quedó aprobada en una maqueta (`INN/temp/design-f2/`). Falta llevarla al frontend como vista fija, con datos de ejemplo de la misma forma que los endpoints de productos, para que F3 solo cambie el origen de los datos.

## What Changes

- Vista central con cabecera y buscador, portada «muestrario vivo» (seda animada, panel de pregunta y muestra de tela), catálogo en mosaico con filtros y detalle de tela con ficha y crédito de la foto.
- Chat flotante abajo a la derecha: botón «Asesor» y panel con una conversación de ejemplo.
- Datos de ejemplo capturados de `GET /products` y `GET /products/{sku}`, validados con esquemas.
- `IMAGES_URL` opcional en `.env` y `config.json` para anteponerla a las rutas de imagen relativas.
- Colores, tipografía de titulares (Instrument Serif) y reglas de la web de la corrida de diseño `05-12-2026-16-45-34-fork`.
- **BREAKING** (solo interno): desaparece la página mínima con la URL de la API.

Fuera de alcance: llamar a la API (F3), enviar mensajes o leer el historial (F4), Playwright (F5).

## Capabilities

### New Capabilities
- `catalogo-visual`: portada, catálogo filtrable y detalle de tela.
- `asesor-flotante`: botón y panel del asistente sobre la vista.

### Modified Capabilities
- `tema-visual`: neutros cálidos, titulares en Instrument Serif y movimiento reducido.
- `configuracion-ejecucion`: URL de imágenes.
- `sitio-estatico`: la página inicial pasa a ser la vista de catálogo.

## Impact

Solo `frontend/`. Para ver las fotos en local hace falta el servidor de imágenes (`infra/local/dev.sh up`). Sin dependencias nuevas.
