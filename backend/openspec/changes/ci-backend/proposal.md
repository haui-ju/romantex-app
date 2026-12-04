# Proposal

## Why

El backend ya tiene `ruff`, `pyright` y su suite de pruebas, pero solo se ejecutan si alguien se acuerda de correrlos en su máquina. Con la API, el router y los nodos que vienen después, un cambio puede romper la carga, los permisos de la base o un secreto puede terminar en git sin que nadie lo note. Conviene que cada pull request se verifique sola antes de que existan más piezas, y que los hábitos de calidad y de seguridad ya estén puestos cuando nazca B8.

## What Changes

- **Flujo de GitHub Actions del backend** (`.github/workflows/backend.yml` en la raíz de `romantex-app`): se ejecuta en pull requests hacia `dev` o `main` y en pushes a esas ramas, solo cuando cambian `backend/`, `data/salida/` o el propio flujo. Tres trabajos en paralelo:
  - **calidad:** `ruff check`, `ruff format --check` y `pyright`.
  - **pruebas:** `pytest` completo contra un PostgreSQL con pgvector levantado como servicio, con la misma estructura y los mismos roles que `infra/local` y sin llamar nunca a OpenAI.
  - **secretos:** gitleaks sobre todo el historial.
- **Las pruebas de integración leen su conexión también de variables de entorno** (`DB_HOST`, `DB_PORT`, `DB_ADMIN_PASSWORD`, `DB_CARGA_PASSWORD`, `DB_APP_PASSWORD`, `DB_SQL_LECTOR_PASSWORD`), que mandan sobre `infra/local/.env`; en tu máquina no cambia nada.
- **`pre-commit`** (`.pre-commit-config.yaml` en la raíz): `ruff` (lint y formato) y gitleaks en cada commit, y `pyright` antes de cada push, con las mismas versiones que usa el CI.
- **Dependabot** (`.github/dependabot.yml`): actualizaciones semanales de las dependencias de Python del backend y de las acciones de GitHub, agrupando las menores y los parches.
- **Versiones fijas:** las acciones se fijan por commit completo con la versión en un comentario, y las herramientas por versión; Dependabot las mantiene al día.
- **Fuera de alcance:** Trivy y la imagen (B17, `imagen-docker`), el despliegue a ECR/ECS y el rol OIDC (infra), los flujos del frontend (F2) y de infra, y activar la protección de ramas en GitHub (la haces tú; el README lista los nombres de las comprobaciones).

## Capabilities

### New Capabilities
- `integracion-continua`: verificación automática del backend en cada pull request y push a `dev` o `main` (calidad, pruebas con PostgreSQL y pgvector sin OpenAI, escaneo de secretos), con los mismos controles disponibles en local y con las dependencias vigiladas.

### Modified Capabilities
<!-- Ninguna: `calidad-codigo` ya exige ruff y pyright limpios; este change solo los ejecuta de forma automática. -->

## Impact

- **Archivos nuevos en la raíz de `project/app/`** (el repositorio `romantex-app`): `.github/workflows/backend.yml`, `.github/dependabot.yml`, `.pre-commit-config.yaml`. Este change se registra en `backend/openspec/` porque el plan manda una sesión por change dentro de su carpeta, aunque esos archivos viven fuera de `backend/`.
- **Código:** `backend/tests/support/database_env.py` (variables de entorno) y su prueba; `backend/README.md`.
- **Dependencias:** ninguna nueva en el backend. `pre-commit` se instala como herramienta aparte (`uv tool install pre-commit`).
- **GitHub:** el primer flujo corre al hacer push; no se puede ejecutar completo en local, así que la validación local es `actionlint`, `pre-commit` y las mismas órdenes del flujo sobre la base de `infra/local`.
- **Secretos:** el flujo no usa ningún secreto de GitHub; las claves de la base de pruebas se generan en cada ejecución.
