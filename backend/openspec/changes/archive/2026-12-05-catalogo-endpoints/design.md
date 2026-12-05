# Design

## Context

`negocio.v_catalogo` tiene casi todo en plano; los créditos de la foto están solo en `negocio.variantes` y la ficha en `rag.fragmentos`. Las tarjetas del chat filtran con `WHERE activo`. Hoy hay 20 telas y 200 variantes. Las URL de imagen de la base local son rutas relativas (`imagenes/CHN-PRE-RUBI.webp`).

## Goals / Non-Goals

**Goals:** dos lecturas estables para el frontend, visibles en `/docs`.

**Non-Goals:** escribir en el catálogo, paginar o filtrar, caché, que la API sirva archivos de imagen y cambiar las URL guardadas.

## Decisions

**1. Tema `api/products/`** con `router`, `schemas`, `service`, `repository`, `factory` y `errors`, según `PATRON.md`.

**2. Un solo criterio de venta:** `assistant/products` expone la condición SQL y la usan sus consultas y las nuevas. *Descartado:* repetir `WHERE activo` en dos sitios.

**3. La lista es una consulta** sobre la vista, agrupada por tela en el servicio. Telas por nombre; colores por precio y SKU. Sin variantes a la venta, la tela no tiene filas y no aparece.

**4. El detalle usa una conexión:** las variantes a la venta de la tela del SKU (de ahí salen la variante y los otros colores), sus créditos y las secciones de la ficha en el orden `descripcion`, `usos`, `especificaciones`, `cuidado`.

**5. El catálogo depende solo de `DATABASE_URL_APP`,** también con `FAKE_LLM`: no usa modelos y el frontend puede desarrollarse sin OpenAI. Sin URL o con la base caída, 503. *Difiere del historial,* que sin base responde vacío: aquí una lista vacía diría que no hay telas.

**6. Las imágenes salen como están en la base,** igual que en las tarjetas del chat. En local las entrega un Nginx de `infra/local` (servicio `imagenes`, `:8080`), en el papel de CloudFront.

**7. Nulos:** `tono`, `fibras`, `martindale_ciclos`, `solidez_luz` y `lavado` pueden ir como `null`; una tela sin usos lleva `[]`.

## Risks / Trade-offs

- [Sin paginación, la respuesta crece con el catálogo] → con 200 variantes es aceptable y lo pide el frontend.
- [Rutas de imagen relativas en local] → el frontend necesita una base para ellas; se documenta en el README.
