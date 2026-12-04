## 1. Dependencias y arranque

- [x] 1.1 Añadir `fastapi[standard]` y `scalar-fastapi` con `uv add`, y `[tool.fastapi] entrypoint = "app.main:app"` en `pyproject.toml`; confirmar que `uv sync --frozen` sigue limpio
- [x] 1.2 Crear `app/core/settings.py` con `ServerSettings` (`CORS_ORIGIN`, `LOG_LEVEL` validado) y su prueba (valores por defecto, entorno sobre `.env`, nivel inválido con mensaje en español)
- [x] 1.3 Crear `app/core/logging.py` (configuración por `LOG_LEVEL` y middleware de petición con método, ruta, estado y duración) y su prueba con `caplog`

## 2. Aplicación y endpoints

- [x] 2.1 Crear `app/main.py` con `create_app(settings)`, CORS restringido y la variable `app`; `app/api/routes/health.py` con `GET /health`
- [x] 2.2 Crear `app/api/schemas/chat.py` y `app/api/routes/chat.py`: `POST /chat` valida `mensaje`, escribe el log (sin el texto) y devuelve la respuesta fija
- [x] 2.3 Crear `app/api/schemas/conversations.py` y `app/api/routes/conversations.py`: `GET /conversations/1/messages` devuelve `{"mensajes": []}` y 404 para otro id
- [x] 2.4 Crear `app/api/docs.py` con Scalar en `/docs`, sin Swagger ni ReDoc, y conservar `/openapi.json`

## 3. Pruebas y configuración

- [x] 3.1 Escribir `tests/api/` con `TestClient`: salud, chat válido e inválido, historial y 404, CORS con origen permitido y ajeno, `/docs` y `/redoc` (404), sin base ni OpenAI
- [x] 3.2 Añadir `CORS_ORIGIN` y `LOG_LEVEL` a `backend/.env.example` (mismos nombres que en `infra/local/.env.example`)

## 4. Verificación y documentación

- [x] 4.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` y confirmar con el resumen real que todo pasa y que nada se omite
- [x] 4.2 Probar a mano: `uv run fastapi dev`, abrir `/docs`, mandar un `POST /chat` con `curl` y ver el log en la terminal
- [x] 4.3 Rellenar el apartado «Servidor» de `backend/README.md` (comando, `/docs`, ejemplo con `curl`, variables) y actualizar la fila B7 de `pasos-app.md`
