## Context

- `backend/app/` solo tiene `loader/`. No existe servidor, ni FastAPI en las dependencias (`pyproject.toml`: `psycopg`, `pydantic`, `pydantic-settings`, `langgraph-checkpoint-postgres`, `openai`, `pgvector`, `pyyaml`).
- `LoaderSettings` (`app/loader/settings.py`) ya usa `pydantic-settings` con `.env` en `backend/` y `frozen=True`; el servidor sigue el mismo patrón en su propia clase.
- `infra/local/.env.example` ya define `CORS_ORIGIN=http://localhost:3000`, `API_HOST` y `API_PORT` para el compose; `backend/.env.example` no los tiene.
- `solucion.md` §6 y §7 fijan los endpoints, SSE y CORS solo para CloudFront. B8 pasa `POST /chat` a SSE y B10 fija el contrato; aquí solo hay esqueletos.
- Las pruebas de integración usan la base; las del servidor no la necesitan, así que el CI de B6 las ejecuta tal cual.

## Goals / Non-Goals

**Goals:**
- Servidor mínimo, arrancable con un comando, con la forma definitiva de carpetas (para que B8 a B26 solo añadan archivos).
- Probable con `curl`, con Scalar y con pruebas automáticas sin base ni OpenAI.

**Non-Goals:** agente, SSE, contrato de partes, historial real, base de datos en el servidor, autenticación, Dockerfile, logs JSON.

## Decisions

**1. Estructura por responsabilidad.**
```
app/main.py              # create_app() y la instancia `app`
app/core/settings.py     # ServerSettings (pydantic-settings)
app/core/logging.py      # configuración de logs y middleware de petición
app/api/routes/health.py
app/api/routes/chat.py
app/api/routes/conversations.py
app/api/schemas/chat.py          # ChatRequest, ChatResponse
app/api/schemas/conversations.py # MessagesResponse
app/api/docs.py          # ruta de Scalar
```
Un archivo por responsabilidad; `main.py` solo ensambla. Alternativa descartada: un `main.py` con todo, que B8 a B25 tendrían que partir.

**2. `fastapi dev` con entrypoint en `pyproject.toml`.** `[tool.fastapi] entrypoint = "app.main:app"` hace que `uv run fastapi dev` funcione sin pasar la ruta. Se añade `fastapi[standard]` (trae `fastapi-cli`, `uvicorn` y `httpx` para `TestClient`). `app` se expone como variable de módulo además de `create_app()` para poder crear apps de prueba con otra configuración.

**3. Configuración.** `ServerSettings` con `cors_origin` (alias `CORS_ORIGIN`, por defecto `http://localhost:3000`) y `log_level` (alias `LOG_LEVEL`, `Literal["DEBUG","INFO","WARNING","ERROR"]`, por defecto `INFO`), `.env` en `backend/`, `frozen=True` y `extra="ignore"` (el `.env` compartido trae las claves del loader). Un nivel inválido hace que `pydantic` falle al arrancar; el mensaje en español se arma capturando `ValidationError` en `create_app()` y nombrando la variable. `API_HOST` y `API_PORT` no se leen en el código: son del compose; en local se pasan a `fastapi dev --host/--port`.

**4. CORS.** `CORSMiddleware` con `allow_origins=[settings.cors_origin]`, métodos `GET`, `POST`, `OPTIONS` y cabeceras `Content-Type` y `Accept`; sin credenciales. Alternativa descartada: `*`, porque `solucion.md` exige solo CloudFront. Nota: B10 deberá añadir las cabeceras que necesite el AI SDK al fijar el contrato.

**5. Logs.** `logging` estándar configurado en `core/logging.py` (formato con hora, nivel y mensaje) a `LOG_LEVEL`. Un middleware mide la duración y escribe `método ruta estado duración_ms`. No se registra el texto del mensaje (privacidad, y B25 hará el log JSON con id por petición). El endpoint `POST /chat` escribe `mensaje recibido (N caracteres)`. Alternativa descartada: `structlog` o JSON ahora, porque es el trabajo de B25.

**6. Esqueletos con modelos Pydantic.** `ChatRequest(mensaje: str, min_length=1)` con espacios recortados; `ChatResponse(respuesta: str)` con un texto fijo en español; `MessagesResponse(mensajes: list[Message])` (lista vacía; `Message` queda mínimo: `id`, `rol`, `contenido`) para que el esquema de OpenAPI ya muestre la forma. El identificador de conversación es un `int` de ruta y solo el `1` existe (`solucion.md` §7); otro devuelve 404. Los nombres de campo van en español porque son claves del contrato (como `data-*` en `solucion.md`) y B10 los puede ajustar.

**7. Scalar.** `FastAPI(docs_url=None, redoc_url=None)` y una ruta `/docs` con `scalar_fastapi.get_scalar_api_reference(openapi_url=app.openapi_url, title=...)`, oculta del esquema (`include_in_schema=False`). Alternativa descartada: dejar Swagger al lado, por decisión del plan.

**8. Pruebas.** `tests/api/` con `TestClient`: salud, chat válido e inválido (y que el log no contiene el texto del usuario, con `caplog`), historial, 404, CORS con origen permitido y ajeno, `/docs` y `/redoc`, y `LOG_LEVEL` inválido. Cada prueba crea la app con `create_app(ServerSettings(...))`, sin leer el `.env`.

## Risks / Trade-offs

- **Contrato provisional** → se declara en el proposal y en el README; B10 lo reemplaza.
- **Scalar carga su JS desde un CDN** → `/docs` necesita internet; es solo para desarrollo y la API no depende de ello. Si molestara, se puede servir el recurso local más adelante.
- **`fastapi[standard]` trae paquetes de desarrollo** → el contenedor de B27 podrá instalar solo `fastapi` y `uvicorn`; se decide allí.
- **Versión de `fastapi-cli` y `[tool.fastapi]`** → se comprueba al aplicar con `uv run fastapi dev`; si no lo reconociera, el README usa `fastapi dev app/main.py`.

## Migration Plan

1. Dependencias y `[tool.fastapi]`.
2. Configuración, logs y `create_app()` con `/health`.
3. Endpoints esqueleto y Scalar.
4. Pruebas, README y `.env.example`.
5. Probar a mano: `uv run fastapi dev`, `/docs`, un `POST /chat` y el log.

Reversión: borrar `app/main.py`, `app/api/`, `app/core/`, `tests/api/` y las dos dependencias; el loader no cambia.

## Open Questions

Ninguna. Supuestos registrados: nombres de campo en español provisionales; solo se acepta la conversación `1`; `/docs` necesita conexión para cargar Scalar.
