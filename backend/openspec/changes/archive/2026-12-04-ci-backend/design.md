## Context

- `romantex-app` (carpeta `project/app/`, ramas `dev` y `main`) no tiene `.github/`, ni `pre-commit`, ni Dependabot. `solucion.md` fija el flujo del backend: ruff, pyright, pytest con PostgreSQL y pgvector como servicio sin OpenAI, y gitleaks; Trivy llega con la imagen (B27, `imagen-docker`).
- Las pruebas de integración (`tests/support/database_env.py`) leen las claves de `infra/local/.env` y solo `DB_ADMIN_PASSWORD` del entorno; el servidor se asume en `127.0.0.1` y el puerto sale de `DB_PORT`. En un runner de GitHub no existe ese archivo, así que hoy las pruebas de integración se omitirían en silencio y el flujo saldría en verde sin probar nada.
- La semilla SQL del catálogo (`data/salida/sql/`, junto con `imagenes` y `manifiesto.json` en `data/salida`) está versionada, así que la suite completa puede correr en CI sin generar nada.
- `infra/local/init/00-init.sh` crea los roles `carga`, `app` y `sql_lector`, las extensiones y los esquemas con `psql -U admin`; `tests/support/database_env.py` solo recrea la base `romantex_test` y los esquemas, y necesita que esos roles ya existan.
- El backend usa Python 3.12 (`.python-version`) y `uv` con `uv.lock`.

## Goals / Non-Goals

**Goals:**
- Que ninguna prueba de integración se omita en CI sin que se note.
- El mismo PostgreSQL, roles y permisos en CI que en local, sin duplicar el SQL de inicialización.
- Controles locales (`pre-commit`) con las mismas versiones que el flujo.
- Cero secretos de GitHub y cero llamadas a OpenAI.

**Non-Goals:** Trivy, imagen, despliegue, OIDC, flujos de frontend e infra, y configurar la protección de ramas (se deja documentado).

## Decisions

**1. Archivos en la raíz de `project/app/`.** GitHub solo lee `.github/` de la raíz del repositorio, y `pre-commit` también necesita estar ahí para cubrir todas las partes más adelante. El change se registra en `backend/openspec/` por la regla de una sesión por change.

**2. Un flujo, tres trabajos en paralelo.** `quality`, `tests` y `secrets` en `backend.yml`. Separarlos da un resultado por comprobación (se ve cuál falló) y el tiempo total es el del más lento (las pruebas, unos 40 s más el arranque). Disparadores: `pull_request` y `push` a `dev` y `main`, con `paths` en `backend/**`, `data/salida/**`, `.pre-commit-config.yaml` y el propio flujo; `concurrency` por rama con `cancel-in-progress`; `permissions: contents: read`; `timeout-minutes` en cada trabajo. Alternativa descartada: un solo trabajo secuencial, porque oculta fallos independientes.

**3. Base de pruebas: servicio + el mismo script de inicialización.** El trabajo `tests` levanta `pgvector/pgvector:pg17` (la imagen de `docker-compose.yml`) como servicio con `POSTGRES_USER=admin`, espera su healthcheck y ejecuta `infra/local/init/00-init.sh` desde el runner con `PGHOST=127.0.0.1` y `PGPASSWORD`, ya que el script llama a `psql -U admin` sin host. Así los roles, las extensiones y los permisos son idénticos a los locales sin copiar SQL. Alternativa descartada: crear los roles con SQL embebido en el flujo, porque se desincronizaría de `00-init.sh`.

**4. Claves de la base de pruebas.** Los servicios de GitHub arrancan antes que los pasos, así que la clave del administrador no se puede generar antes: es un valor fijo y no secreto escrito en el flujo (la base solo existe dentro del runner durante la ejecución y no publica puertos fuera de él). Las claves de `carga`, `app` y `sql_lector` sí se generan en el primer paso con `openssl rand -hex 16`, se enmascaran (`::add-mask::`) y se exportan a `GITHUB_ENV`; `00-init.sh` se las asigna a los roles.

**5. Variables de entorno en `database_env.detect_server()`.** Orden de prioridad: variable de entorno, luego `infra/local/.env`. Ya lee también `DB_HOST`, `DB_PORT` y `DB_<ROL>_USER` (por defecto `127.0.0.1`, `5432` y el nombre de `db.md`); el flujo define los cuatro usuarios y `DB_NAME`. Si falta alguna clave, devuelve `None` y las pruebas se omiten con el motivo ya existente. Para que CI no pase en verde con pruebas omitidas, el flujo define `REQUIRE_DATABASE=1` y, con esa variable, `conftest.py` falla la sesión en lugar de omitir si no hay servidor. Prueba unitaria de `detect_server` con `monkeypatch` para ambos órdenes.

**6. Versiones y fijado.** Las acciones (`actions/checkout`, `astral-sh/setup-uv`) se fijan por SHA completo obtenido con `gh api repos/<dueño>/<repo>/git/ref/tags/<versión>` en el apply, con la versión en un comentario. `uv` se fija por versión en `setup-uv`; Python sale de `.python-version`. `uv sync --frozen` evita que el CI cambie el `uv.lock`. Dependabot (`dependabot.yml`) tiene dos entradas: ecosistema `uv` en `/backend` y `github-actions` en `/`, semanal, con `target-branch: dev` y grupos para minor y patch.

**7. gitleaks: binario en el flujo, hook en local.** El hook de `pre-commit` de gitleaks solo mira los cambios en preparación (`--staged`), así que no sirve para el historial. En el flujo, el trabajo `secrets` hace `checkout` con `fetch-depth: 0` y ejecuta la imagen oficial `ghcr.io/gitleaks/gitleaks` con la versión fija (`gitleaks git`, que recorre todos los commits). En local, el hook `gitleaks/gitleaks` de `pre-commit` revisa cada commit. Ambas versiones se escriben en un solo comentario para mantenerlas iguales. Alternativa descartada: `gitleaks/gitleaks-action`, porque exige licencia en cuentas de organización y añade una acción más que fijar.

**8. `pre-commit` local.** Hooks: `astral-sh/ruff-pre-commit` (`ruff-check` y `ruff-format`, con `files: ^backend/`, versión igual a la del `uv.lock`), `gitleaks/gitleaks` y un hook `local` de `pyright` (`uv run --project backend pyright`) en la etapa `pre-push`, porque tarda más. Instalación documentada: `uv tool install pre-commit && pre-commit install --install-hooks && pre-commit install --hook-type pre-push`.

**9. Qué no se puede probar en local.** El flujo completo solo corre en GitHub. Se valida con `actionlint` (imagen `rhysd/actionlint` por Docker), `pre-commit run --all-files`, las mismas órdenes del flujo con las variables de entorno apuntando a la base de `infra/local` y, tras el primer push, comprobando que los tres trabajos salen en verde.

## Risks / Trade-offs

- **Pruebas omitidas en silencio** → `REQUIRE_DATABASE=1` convierte la omisión en fallo en CI.
- **Pasos ejecutados con `psql` del runner** → `ubuntu-latest` trae `psql`; si no, el flujo instala `postgresql-client` y falla con un mensaje claro.
- **SHA de acciones mal copiados** → se obtienen con `gh api` y `actionlint` los valida; Dependabot los actualiza.
- **Tiempo por cada push** → los `paths` evitan ejecuciones inútiles y `concurrency` cancela las anteriores.
- **gitleaks con falsos positivos** (por ejemplo `.env.example` con `<clave>`) → se resuelven con una excepción puntual y comentada en `.gitleaks.toml`, no desactivando la regla.

## Migration Plan

1. Variables de entorno en las pruebas y `REQUIRE_DATABASE`.
2. `.pre-commit-config.yaml` y comprobarlo en local.
3. `backend.yml` y `dependabot.yml`; validar con `actionlint`.
4. README, comprobaciones locales y registro en `pasos-app.md`.
5. Después del apply (lo haces tú): push a `dev`, comprobar los tres trabajos en verde, y activar la protección de ramas pidiendo `quality`, `tests` y `secrets`.

Reversión: borrar `.github/` y `.pre-commit-config.yaml`; las pruebas siguen funcionando igual en local.

## Open Questions

Ninguna. Supuestos registrados: la protección de ramas la activa el usuario; gitleaks corre vía `pre-commit` en lugar de su acción oficial.
