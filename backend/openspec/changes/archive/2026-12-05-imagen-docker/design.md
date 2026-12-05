# Design

## Context

- `infra/local/docker-compose.yml` ya declara `api` (perfil `api`, `build.context: ../../backend`, puerto 8000, `depends_on: db: service_healthy`) y `dev.sh up` construye con `dc up -d --build` si existe `backend/Dockerfile`; hoy solo faltan el Dockerfile y algunas variables.
- El servidor lee su configuración solo de variables de entorno (`ServerSettings`, el `.env` es opcional: `extra="ignore"`, y el entorno manda). Lee `behavior-agent/` en el arranque (`DEFAULT_BEHAVIOR_DIR`, relativo a la carpeta del backend). No usa `tests/`, `evals/`, `db/` ni `openspec/` en ejecución.
- El servidor no necesita compilar nada: todas las dependencias tienen ruedas (`psycopg[binary]`) para x86_64 y aarch64. `pyproject.toml` declara `package = false` y `uv.lock` fija las versiones.
- La máquina de desarrollo es Linux x86_64 con Docker 29 y Trivy instalado; Locust no. Fargate usa ARM64 (solucion.md §4), por lo que la imagen debe poder construirse para `linux/arm64`.
- Con `FAKE_LLM=true` el servidor no necesita base ni OpenAI (sin memoria, historial, catálogo ni búsqueda): sirve para el ensayo de carga.

## Goals / Non-Goals

**Goals:**
- Una imagen pequeña, reproducible, sin secretos y sin privilegios, que arranque con `docker compose` y también sola.
- Revisarla con Trivy y poder construirla para ARM64 desde esta máquina.
- Un ensayo local de Locust repetible, sin costo.

**Non-Goals:**
- Subir la imagen a ECR, GitHub Actions y el escaneo en CI (pasos de entrega continua posteriores).
- La prueba de carga contra el ALB y el auto scaling (capítulo 5 del informe, ya desplegado).
- Imagen para el frontend o para la carga de datos (`loader`): solo el servidor.
- Optimizar el tamaño más allá de la etapa de construcción separada.

## Decisions

**1. Dos etapas con `uv`.** Etapa `build`: parte de `python:3.12-slim`, copia el binario de `uv` desde `ghcr.io/astral-sh/uv` (versión fija) y hace `uv sync --frozen --no-dev --no-install-project` con solo `pyproject.toml` y `uv.lock` copiados (así la capa de dependencias se reutiliza mientras no cambie el lock). Etapa final: `python:3.12-slim`, copia `/app/.venv` y luego `app/` y `behavior-agent/`. *Descartado:* `pip install` con un `requirements.txt` exportado (otro archivo que mantener) y una sola etapa (llevaría `uv` y la caché de construcción a producción).

**2. Base `python:3.12-slim`, no Alpine.** Debian slim usa las ruedas manylinux de `psycopg[binary]` y de las dependencias de LangChain; Alpine (musl) obligaría a compilar o a buscar ruedas musllinux. Trivy puede marcar paquetes del sistema: el filtro es `--ignore-unfixed` (solo lo que tiene arreglo disponible) y la política de actualizar la base cuando aparezca un arreglo. *Descartado:* imágenes `distroless` (sin shell, más difícil de depurar para un proyecto de aprendizaje) y Alpine por lo dicho.

**3. Usuario sin privilegios fijo.** `useradd` con uid 10001, `USER app`, carpeta de la aplicación de solo lectura para ese usuario. Sin `--user` en el compose: queda asegurado en la imagen, que es lo que Fargate ejecuta. *Descartado:* confiar en `docker run --user`.

**4. `HEALTHCHECK` con Python estándar.** `python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"`: `slim` no trae `curl` y no vale instalar un paquete solo para eso. Intervalo 15 s, `start-period` de 20 s (el arranque carga y valida `behavior-agent/`), 3 reintentos. En ECS el que manda es el health check del ALB, pero el de la imagen permite que `docker compose` espere a la API sana.

**5. Arranque: `uvicorn app.main:app --host 0.0.0.0 --port 8000`, sin `--reload` ni modo `dev`.** Una tarea con un solo proceso (la API pasa la mayor parte del tiempo esperando; escalar es agregar tareas). `LOG_FORMAT=json` por defecto en la imagen para CloudWatch (`ENV`; el compose no lo sobreescribe). `PYTHONUNBUFFERED=1` para que los logs salgan de inmediato y `PYTHONDONTWRITEBYTECODE=1`.

**6. `.dockerignore` por lista de permitidos.** Empieza con `*` y vuelve a permitir solo `pyproject.toml`, `uv.lock`, `app/` y `behavior-agent/`, más exclusiones de `__pycache__` y `*.pyc`. Una lista de permitidos evita que un archivo nuevo (un `.env.local`, una captura) entre sin que alguien lo decida. *Descartado:* lista de excluidos (hay que acordarse de agregar cada archivo sensible).

**7. Compose: la API recibe lo que lee, con valores por defecto.** Variables nuevas con `${NOMBRE:-valor}`: `FAKE_LLM` (false), `WHATSAPP_NUMBER` (vacío), `MODERATION_MODEL` (`omni-moderation-latest`), `OPENAI_MAX_RETRIES` (2), `OPENAI_TIMEOUT_SECONDS` (30), `LOG_LEVEL` (INFO). Se documentan en `infra/local/.env.example`. El `healthcheck` del servicio reutiliza el de la imagen (no se repite). El nombre del host de la base dentro de la red de Compose es `db` (ya está en el compose). *Descartado:* `env_file: .env` del backend (arrastraría `DATABASE_URL_*` apuntando a `127.0.0.1` y claves que el contenedor no debe usar).

**8. Trivy en `dev.sh scan`.** Dos revisiones: `trivy image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 romantex-api:local` y `trivy config --severity HIGH,CRITICAL --exit-code 1 backend/Dockerfile`. Si `trivy` no está instalado, el comando falla con un mensaje que dice cómo instalarlo. La base de vulnerabilidades se baja la primera vez (necesita red) y queda en caché. Si hallaran algo corregible, se actualiza la base o la dependencia con `uv lock --upgrade-package`, no se silencia con un archivo de ignorados sin justificar.

**9. ARM64 con `buildx` y aviso de emulación.** `./dev.sh build-arm64` ejecuta `docker buildx build --platform linux/arm64 --load -t romantex-api:arm64 backend`. Antes comprueba si hay emulación (`docker run --rm --platform linux/arm64 alpine uname -m` o la lista de plataformas del builder); si falta, imprime el comando de solucion.md (`docker run --privileged --rm tonistiigi/binfmt --install arm64`) y sale con error: es un comando privilegiado sobre la máquina y no lo ejecuta el script sin que la persona lo decida. *Descartado:* instalar la emulación dentro del script.

**10. Locust fuera de las dependencias del backend.** `infra/loadtest/locustfile.py` y un README; se ejecuta con `uv run --with locust locust …` (instalación temporal y aislada). Dos usuarios simulados: uno que envía mensajes variados a `POST /chat` (lee el flujo SSE completo y valida `finish` de razón `stop` y `[DONE]`) y otro que consulta `GET /health`, con `wait_time` de 1 a 3 s. Se ensaya contra el contenedor con `FAKE_LLM=true` (sin base ni OpenAI). *Descartado:* agregar `locust` a `dependency-groups.dev` (instala `gevent` y decenas de paquetes en todas las instalaciones de desarrollo y en CI solo para un ensayo ocasional).

**11. Una prueba estática protege lo importante.** `tests/test_container_files.py` lee el `Dockerfile` y el `.dockerignore` y comprueba: hay `USER` distinto de root, hay `HEALTHCHECK`, no se copia `.env`, el `.dockerignore` empieza por `*` y no permite `.env`, `tests` ni `evals`. No construye nada (rápida y sin Docker).

## Risks / Trade-offs

- [La construcción ARM64 emulada es lenta (minutos)] → solo se usa para verificar; el despliegue real la hará CI/una máquina ARM. solucion.md prevé cambiar a x86_64 con un parámetro si fuera inviable.
- [Trivy marca vulnerabilidades del sistema base que no controlamos] → `--ignore-unfixed` y actualizar la etiqueta de la base; si aun así hubiese un falso positivo se documenta con el motivo antes de ignorarlo.
- [El healthcheck falla durante el arranque lento y Compose reinicia] → `start-period` de 20 s y 3 reintentos; el servidor arranca en pocos segundos.
- [`docker compose up` usa claves reales de OpenAI si `FAKE_LLM` no se enciende] → por defecto `false` (uso normal) y el README del ensayo repite que para Locust va `FAKE_LLM=true`.
- [Locust genera carga contra tu máquina] → solo apunta a `http://127.0.0.1:8000` por defecto y usa pocos usuarios (20) en los comandos documentados.

## Migration Plan

Sin migración. Despliegue: nada que desplegar todavía; es el paso previo a subir la imagen a ECR. Retroceso: borrar `backend/Dockerfile` devuelve `dev.sh up` a levantar solo la base (ya lo contempla).

## Open Questions

- Si la imagen ARM64 emulada tarda demasiado en esta máquina, se decidirá en el apply si basta con verificar la arquitectura de la imagen sin ejecutarla.
