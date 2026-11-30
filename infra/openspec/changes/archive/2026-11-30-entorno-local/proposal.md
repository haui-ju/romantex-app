# Proposal

## Why

El equipo necesita desarrollar y probar la base de datos y la API sin gastar los créditos de AWS. RDS y ECS solo se encienden para pruebas finales y la presentación (`solucion.md` §10 y §12, paso 0). Hace falta un entorno local que reproduzca lo esencial de AWS: PostgreSQL 17 con pgvector, los cuatro esquemas, los cuatro usuarios de `db.md` y la configuración que en AWS sale de SSM Parameter Store. Es el primer paso de la planificación y del que dependen `base-de-datos` y `api-agente`.

## What Changes

- `docker compose` en `infra/local/` con dos servicios:
  - **`db`**: PostgreSQL 17 con pgvector (`pgvector/pgvector:pg17`), volumen persistente, healthcheck y puerto publicado solo en `127.0.0.1`.
  - **`api`**: se construye desde `../backend` con su `Dockerfile`, que todavía no existe y crea el change `base-de-datos` o `api-agente` del backend. Recibe por entorno las mismas claves que en AWS salen de SSM y espera a que `db` esté sana.
  - Servir el frontend queda fuera de este change; es opcional y se puede sumar después como perfil.
- `.env.example` versionado, sin secretos, con todas las variables que necesitan el compose y la API: contraseñas de `admin`, `carga`, `app` y `sql_lector`, `OPENAI_API_KEY`, `ROUTER_MODEL`, `SQL_MODEL`, `ANSWER_MODEL` y `CORS_ORIGIN`. El `.env` real no se versiona.
- Inicialización local equivalente a la tarea de init de AWS:
  - Crea la base `romantex`, la extensión `vector`, los cuatro esquemas, los usuarios `carga`, `app` y `sql_lector`, y quita los permisos de `public`.
  - **Infra solo orquesta:** ejecuta, en orden, los archivos SQL que entrega el backend en `backend/db/`. Si todavía no existen, avisa y termina sin error.
- Comandos de conveniencia en `infra/local/dev.sh`: `up`, `down`, `reset` (borra el volumen tras confirmar), `init`, `psql [usuario]`, `logs` y `estado`.
- Comprobación de paridad con AWS: la versión mayor de PostgreSQL es la misma que fija la plantilla de RDS (17). En local, la arquitectura (ARM64 o x86_64) es indistinta.

## Capabilities

### New Capabilities

- `entorno-local`: entorno de desarrollo local con base de datos, API, configuración por `.env`, inicialización equivalente a AWS y comandos de operación.

### Modified Capabilities

Ninguna.

## Impact

- **Archivos nuevos:** `infra/local/compose.yaml`, `infra/local/.env.example`, `infra/local/dev.sh`, `infra/local/init/00-init.sh` y `infra/local/README.md`.
- **Dependencias:** Docker con el plugin Compose v2 en la máquina del desarrollador. No se usan servicios de AWS.
- **Contrato con el backend:**
  - Se espera `backend/Dockerfile` y `backend/db/*.sql`, numerados y ejecutados en orden.
  - El SQL de esquemas, tablas, permisos y carga es del backend (`db.md`). Infra no lo duplica.
- **Contrato con despliegue en AWS:** los nombres de las variables coinciden con los parámetros de SSM (`/romantex/db/admin`, `/romantex/db/carga`, `/romantex/db/app`, `/romantex/db/sql_lector`, más los de modelos y la API key). Así, la API lee lo mismo en los dos entornos.
- **Seguridad:** el `.env` está en `.gitignore`. El puerto de la base solo escucha en `127.0.0.1`.
