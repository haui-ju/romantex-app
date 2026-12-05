# Proposal

## Why

El backend solo corre en la máquina del desarrollador con `uv run`. Para desplegarlo en AWS (tarea Fargate ARM64, solucion.md §4) hace falta una imagen Docker que se construya sola, arranque sin secretos adentro, no corra como administrador y se pueda revisar antes de subirla. `infra/local/docker-compose.yml` ya declara el servicio `api` y `dev.sh up` ya lo construye si existe `backend/Dockerfile`, pero ese archivo no existe. Además solucion.md promete una prueba de carga con Locust contra la API con `FAKE_LLM` para ver cómo se comporta sin gastar saldo de OpenAI.

## What Changes

- `backend/Dockerfile` en dos etapas (instala dependencias con `uv` desde `uv.lock`, copia solo `app/` y `behavior-agent/`), usuario sin privilegios, `HEALTHCHECK` sobre `GET /health`, logs JSON por defecto. Construible para ARM64 y para la arquitectura de la máquina.
- `backend/.dockerignore`: el `.env`, `tests/`, `evals/`, `db/`, `openspec/` y el entorno virtual nunca entran a la imagen.
- `docker-compose.yml`: el servicio `api` recibe todas las variables que el servidor lee (WhatsApp, moderación, reintentos, `FAKE_LLM`, nivel de log), espera a la base sana y declara su propio `healthcheck`. `.env.example` de `infra/local` documenta las variables nuevas.
- `dev.sh`: dos comandos nuevos: `scan` (construye la imagen y la revisa con Trivy: falla con vulnerabilidades altas o críticas que ya tengan arreglo, y revisa el Dockerfile) y `build-arm64` (construye la imagen para ARM64 con `buildx`).
- `infra/loadtest/`: un `locustfile.py` y su README para el ensayo local con `FAKE_LLM`: sube usuarios contra `POST /chat` y `GET /health`, sin llamar a OpenAI.
- Una prueba automática que revisa el Dockerfile y el `.dockerignore` (sin usuario root, sin `.env`, con `HEALTHCHECK`) para que nadie lo rompa sin darse cuenta.

## Capabilities

### New Capabilities
- `imagen-contenedor`: cómo se construye, qué contiene y cómo arranca la imagen del backend, y su revisión con Trivy.
- `prueba-de-carga`: el ensayo local de carga con Locust contra la API con `FAKE_LLM`.

### Modified Capabilities

## Impact

- Archivos nuevos: `backend/Dockerfile`, `backend/.dockerignore`, `backend/tests/test_container_files.py`, `infra/loadtest/{locustfile.py,README.md}`.
- Archivos que cambian: `infra/local/docker-compose.yml`, `infra/local/dev.sh`, `infra/local/.env.example` (y su `.env` local), `infra/local/README.md`, `backend/README.md`, `PATRON.md`, `solucion.md`, `pasos-app.md`.
- Sin cambios en el código de `app/`. Sin dependencias nuevas en `pyproject.toml` (Locust se ejecuta con `uv run --with locust`, fuera de las dependencias del backend).
- Requiere Docker; `build-arm64` en una máquina Intel necesita la emulación de ARM64 (se activa una vez con un comando con privilegios que el apply no ejecuta sin tu permiso).
