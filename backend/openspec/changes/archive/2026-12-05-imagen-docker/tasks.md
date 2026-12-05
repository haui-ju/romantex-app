# Tasks

## 1. Imagen del backend

- [x] 1.1 Crear `backend/.dockerignore` por lista de permitidos y `backend/Dockerfile` en dos etapas (uv, usuario sin privilegios, `HEALTHCHECK`, `uvicorn`, `LOG_FORMAT=json`). Verificación: `docker build` termina; `docker run --rm <imagen> id -u` no devuelve 0; `docker run --rm <imagen> ls /app` muestra solo `app`, `behavior-agent` y `.venv` y no hay `.env`, `tests`, `evals`, `db` ni `openspec`.
- [x] 1.2 Arrancar el contenedor con `FAKE_LLM=true`. Verificación: queda `healthy` en `docker inspect`; `curl /health` da 200; un `curl` a `/chat` termina con `finish` de razón `stop` y trae `x-request-id`; una segunda construcción tras tocar solo `app/` reutiliza la capa de dependencias.
- [x] 1.3 Escribir `tests/test_container_files.py` (sin Docker: sin root, con `HEALTHCHECK`, sin copiar `.env`, `.dockerignore` por lista de permitidos). Verificación: pasa, y falla si se quita el `USER` o se permite `.env` en una copia de prueba del archivo.

## 2. Compose y comandos de `dev.sh`

- [x] 2.1 Completar el servicio `api` del compose (variables nuevas con valores por defecto, `healthcheck` heredado, base sana) y documentarlas en `infra/local/.env.example` (y agregarlas al `.env` local). Verificación: `docker compose config` sin avisos de variables vacías; `./dev.sh up` deja la base y la API en marcha y `./dev.sh estado` muestra `healthy` en ambas.
- [x] 2.2 Agregar `./dev.sh scan` (Trivy sobre la imagen y sobre el Dockerfile) y `./dev.sh build-arm64` (buildx, con aviso del comando de emulación si falta). Verificación: `scan` termina con 0 o lista lo corregible; `build-arm64` deja una imagen con arquitectura `arm64` (o, si falta la emulación, imprime el comando exacto y sale con error).
- [x] 2.3 Si `scan` hallara vulnerabilidades altas o críticas con arreglo, actualizarlas (base o dependencia) y repetir. Verificación: `./dev.sh scan` termina con código 0.

## 3. Ensayo de carga

- [x] 3.1 Crear `infra/loadtest/locustfile.py` y su README (comandos con `uv run --with locust`, cómo leer el informe). Verificación: ensayo sin interfaz de 30 s con 20 usuarios contra el contenedor con `FAKE_LLM=true`: cero fallidas, y se anotan peticiones por segundo y p95; una prueba manual con un servidor que corta el flujo sin `finish` cuenta fallos.

## 4. Cierre

- [x] 4.1 Actualizar `backend/README.md`, `infra/local/README.md`, `PATRON.md`, `solucion.md` y `pasos-app.md`; correr ruff, pyright y la suite completa. Verificación: `uv run pytest -q`, `ruff check` y `pyright app` sin errores nuevos.
- [x] 4.2 Probar a mano: `./dev.sh up` y un chat real a `localhost:8000/chat` con la imagen (no con `uv run`) deja la fila en `chat.ejecuciones` y el historial en `GET /conversations/1/messages`.
