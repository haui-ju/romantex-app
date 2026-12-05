# Tasks

## 1. Lectura

- [x] 1.1 Exponer el criterio de venta en `assistant/products` y crear `api/products/` (`repository`, `service`, `errors`, `factory`). Verificación: pruebas de integración con la base: lista, detalle, variante inactiva, tela sin variantes y nulos.

## 2. HTTP

- [x] 2.1 `schemas` y `router`, registrados en `main.py`. Verificación: pruebas de lista, detalle, 404, base caída y sin URL; ambos endpoints en `/openapi.json`.

- [x] 2.2 Servicio `imagenes` en `infra/local` (compose, `dev.sh`, `.env.example`, README). Verificación: una foto responde 200 en `:8080`.

## 3. Cierre

- [x] 3.1 `PATRON.md`, `README.md` (endpoints e imágenes en local) y fila B29 en `pasos-app.md`; `pytest`, `ruff` y `pyright`.
- [x] 3.2 Probar contra la imagen y la base local.
