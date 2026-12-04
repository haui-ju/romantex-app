# Proposal

## Why

El backend hoy solo tiene la carga de la base; no hay nada que el frontend o el ALB puedan llamar. Antes de meter el agente (B8 en adelante) conviene que exista el servidor vacío con su configuración, CORS, logs, documentación y los endpoints del producto como esqueletos, para aprender y probar una pieza a la vez y para que cada change siguiente solo reemplace lo que le toca.

## What Changes

- **Servidor FastAPI** nuevo (`app/main.py`) que se corre con `uv run fastapi dev` y arranca sin base de datos ni OpenAI.
- **Configuración** con `pydantic-settings` desde `.env`: `CORS_ORIGIN` y `LOG_LEVEL` (mismas claves en `.env.example`).
- **CORS** que solo acepta el origen de `CORS_ORIGIN`.
- **Logs básicos** en la terminal (nivel configurable) y un log por petición con método, ruta, estado y duración.
- **Endpoints:**
  - `GET /health`: `{"estado": "ok"}`, para el ALB y para comprobar que vive.
  - `POST /chat`: valida `{"mensaje": "..."}`, escribe un log y devuelve una **respuesta fija** en JSON (esqueleto; B8 lo convierte en SSE).
  - `GET /conversations/1/messages`: devuelve una lista fija (vacía) con el formato del historial (esqueleto; B24 lo hace real).
- **Documentación con Scalar** en `/docs`; sin Swagger ni ReDoc. `/openapi.json` sigue disponible porque Scalar lo lee.
- **README:** el apartado «Servidor» con el comando y qué probar.
- **Fuera de alcance:** agente y LangGraph (B8), comportamiento (B9), contrato formal del stream y de las partes (B10), historial real (B24), logs JSON y `chat.ejecuciones` (B25), Dockerfile (B27), conexión a la base desde el servidor y autenticación.

## Capabilities

### New Capabilities
- `servidor-api`: servidor HTTP del backend con configuración por entorno, CORS restringido, logs, endpoints esqueleto del producto, `GET /health` y documentación interactiva con Scalar.

### Modified Capabilities
<!-- Ninguna: `calidad-codigo` ya exige estructura, tipos y Pydantic; el servidor nuevo las cumple. -->

## Impact

- **Código nuevo** en `backend/app/` (paquetes `api/` y `core/`, más `main.py`) y sus pruebas en `backend/tests/api/`.
- **Dependencias nuevas** en `pyproject.toml` y `uv.lock`: `fastapi[standard]` (trae el comando `fastapi dev` y `httpx` para las pruebas) y `scalar-fastapi`. El CI las instala sin cambios con `uv sync --frozen`.
- **Configuración:** `backend/.env.example` suma `CORS_ORIGIN` y `LOG_LEVEL`; `infra/local/docker-compose.yml` ya pasa `CORS_ORIGIN`.
- **Contrato:** las rutas y los nombres de los campos de `POST /chat` y del historial son provisionales; B10 los fija como contrato formal.
- **Pruebas:** nada llama a OpenAI ni necesita la base, así que el CI existente las ejecuta sin cambios.
