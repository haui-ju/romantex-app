## Context

Existe la base de F1 (`src/config`, `src/query`, tokens en `src/styles/design-system`). La referencia visual aprobada es la maqueta `INN/temp/design-f2/` (HTML, CSS y JS sin framework, fuera del repositorio). Los endpoints ya responden en `localhost:8000`; las imágenes llegan relativas y en local las sirve `localhost:8080`.

## Goals / Non-Goals

**Goals:** reproducir la maqueta con componentes tipados y dejar un solo punto que F3 cambie para pasar a la API.

**Non-Goals:** cliente HTTP, estados de carga y error del catálogo (F3), `useChat` (F4).

## Decisions

- **Datos de ejemplo reales:** `src/catalog/fixtures/` guarda la respuesta de `/products` y la de un detalle por tela, capturadas de la API. `src/catalog/schema.ts` (Zod) las describe como `backend/app/api/products/schemas.py`, incluidos los nulos.
- **Un solo origen:** `src/catalog/source.ts` expone `getProducts()` y `getProduct(sku)`, asíncronas y consumidas con TanStack Query. El detalle de otro color combina la ficha de su tela con la variante de la lista. F3 reemplaza el interior por `fetch`.
- **Filtros:** funciones puras en `src/catalog/filters.ts`, probadas con `node --test`; ya filtran sobre los datos de ejemplo porque F3 no las cambia.
- **Estructura:** `src/components/{header,hero,catalog,detail,advisor}/`; el color de ambiente lo fija la muestra de la portada con un hook que escribe `--ambient` en `:root`.
- **Estilos:** un CSS Module por componente, portado de la maqueta, con los tokens como variables; Tailwind queda para lo base y shadcn. Los tokens se recopian de `export/` de la corrida `05-12-2026-16-45-34-fork`.
- **Seda:** WebGL sin librerías (`hero/silk/`: sombreador y bucle por separado); se pausa fuera de pantalla.
- **Detalle:** `Dialog` de shadcn (foco y Escape resueltos). **Asesor:** panel no modal propio.
- **Fuentes:** Inter e Instrument Serif con `next/font`.
- **Imágenes:** `<img>` normal con `loading="lazy"`; `resolveImageUrl(ruta, imagesUrl)` es el único lugar que las completa.
- **Créditos:** el detalle muestra autor, licencia y enlace (`credito.fuente_url`), exigidos por CC BY.

## Risks / Trade-offs

- [Los datos de ejemplo envejecen] → F3 los retira.
- [Algunas fotos base son flojas (`BLK-TOT`, `CHN-PRE`, `TER-REA`, `JAC-*`)] → quedan al final del mosaico; reemplazarlas es tarea de `data/`.
- [El orden y las telas destacadas están fijados por código de tela] → si un código no está en la respuesta, se omite y se usa el orden de la API.
- [La corrida de diseño usada no es la vigente del informe] → su `preview.html` y las figuras las actualiza otra sesión.
