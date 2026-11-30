# Design

## Context

- Ver `proposal.md` (Why). El repositorio `project/app` tiene una carpeta por parte, cada una con su `openspec/`: este change vive en `infra/` y toca solo `infra/local/`.
- El backend todavía no tiene código. El `Dockerfile` y el SQL de la base (`backend/db/`) llegan con los changes `base-de-datos` y `api-agente` del backend.
- `db.md` define la base `romantex`, los esquemas `negocio`, `rag`, `diccionario_datos` y `chat`, y los usuarios `admin` (maestro de RDS), `carga`, `app` y `sql_lector`, con sus permisos.
- En AWS las credenciales y los nombres de modelos viven en SSM Parameter Store (`/romantex/db/*`, API key y modelos). La API los recibe como variables de entorno.

## Goals / Non-Goals

**Goals:**
- Un solo comando para tener base y API corriendo en local, con la misma forma de configuración que en AWS.
- Que el SQL de esquemas, tablas y permisos tenga un único dueño (el backend) y se ejecute igual en local y en AWS.

**Non-Goals:**
- Servir el frontend en el compose. Next.js corre con su propio `npm run dev`; si hace falta, se agrega después como perfil.
- Simular servicios de AWS (SSM, S3, CloudWatch) con LocalStack u otros emuladores.
- Cargar el catálogo de demostración: lo hace el backend con los datos de `data/`.

## Decisions

1. **Compose en `infra/local/compose.yaml`, con el contexto de construcción `../../backend`.** Infra orquesta; el backend es dueño de su imagen. *Alternativa descartada:* un `compose.yaml` en la raíz de `project/app`, porque mezcla las partes y rompe la regla de un `openspec/` por carpeta.

2. **Imagen `pgvector/pgvector:pg17`.** Trae PostgreSQL 17, la misma versión mayor que se fijará en la plantilla de RDS, con pgvector ya compilado. *Alternativa descartada:* la imagen oficial `postgres:17` más compilar pgvector, porque es más lenta y no aporta nada.

3. **El superusuario local se llama `admin`.** `POSTGRES_USER=admin` imita al usuario maestro de RDS. Así, los scripts de inicialización usan los mismos nombres de usuario en los dos entornos.

4. **La inicialización se hace en dos capas.**
   - **Capa de infra (`init/00-init.sh`, con `admin`):** crea la base `romantex`, la extensión `vector`, los cuatro esquemas, los usuarios `carga`, `app` y `sql_lector` con sus contraseñas del `.env`, y los ajustes de sesión de `sql_lector` (`default_transaction_read_only = on`, `statement_timeout = 3s`). Da `USAGE` sobre los esquemas a `app` (los cuatro) y a `sql_lector` (solo `negocio`), quita los permisos de `public` y deja a `carga` como dueño de los esquemas. Todo es idempotente: usa `IF NOT EXISTS` y `DO` con comprobación previa.
   - **Capa del backend (`backend/db/NN-*.sql`):** tablas, vista, índices, permisos por tabla y datos. Cada archivo declara en su primera línea el usuario con que se ejecuta (`-- usuario: carga`, por ejemplo). Si no lo declara, se usa `carga`.

   *Por qué:* lo que hace la tarea de init en AWS (base, esquemas, usuarios) es infraestructura. Lo que depende del modelo de datos cambia con el backend, y debe tener un solo dueño. *Alternativa descartada:* poner todo el SQL en infra, porque el backend tendría que pedir cambios a infra por cada columna nueva.

5. **La inicialización no corre desde `docker-entrypoint-initdb.d`.** Ese mecanismo solo actúa con el volumen vacío y no permite reintentos. `dev.sh init` ejecuta los scripts dentro del contenedor `db` con `psql`, cada vez que se pida, y se puede repetir.

6. **`dev.sh` en bash con subcomandos:** `up`, `down`, `init`, `reset`, `psql [usuario]`, `logs [servicio]` y `estado`.
   - `up` comprueba el `.env` y la existencia de `backend/Dockerfile`. Si falta el `Dockerfile`, levanta solo `db` con un aviso.
   - `reset` pide confirmación antes de hacer `down -v` y luego `up` más `init`.

   *Alternativa descartada:* un `Makefile`, porque `make` no siempre está instalado y los subcomandos con argumentos son más claros en bash.

7. **El `.env` usa nombres equivalentes a SSM:** `DB_ADMIN_PASSWORD`, `DB_CARGA_PASSWORD`, `DB_APP_PASSWORD`, `DB_SQL_LECTOR_PASSWORD`, `OPENAI_API_KEY`, `ROUTER_MODEL`, `SQL_MODEL`, `ANSWER_MODEL` y `CORS_ORIGIN`.
   - El compose arma para la API las URL de conexión `DATABASE_URL_APP` y `DATABASE_URL_SQL_LECTOR`. En AWS las arma la plantilla a partir de SSM.
   - El README tiene una tabla que relaciona cada variable con su parámetro de SSM.

8. **Puertos:** `127.0.0.1:5432` para la base y `127.0.0.1:8000` para la API, configurables en `.env` (`DB_PORT`, `API_PORT`) por si ya están ocupados.

## Risks / Trade-offs

- [El `Dockerfile` o `backend/db/` del backend no siguen el contrato (contexto de construcción, numeración, usuario declarado)] → El contrato queda escrito en `infra/local/README.md` y en los specs. `dev.sh` avisa con el nombre exacto de lo que espera.
- [Puerto 5432 ocupado por un PostgreSQL instalado en la máquina] → `DB_PORT` configurable; `dev.sh up` detecta el conflicto y sugiere cambiarlo.
- [El volumen local queda con un esquema viejo cuando el backend cambia el SQL] → `dev.sh reset` reconstruye desde cero. Los archivos del backend usan `IF NOT EXISTS` donde se puede.
- [Diferencias entre PostgreSQL de RDS y la imagen local (parámetros, extensiones)] → Misma versión mayor y misma extensión. Las diferencias de configuración del servidor quedan fuera de alcance para un prototipo.
- [La arquitectura de la máquina (x86_64) difiere de Fargate (ARM64)] → En local da igual. La construcción multiplataforma para AWS es del change `despliegue-aws`.

## Migration Plan

1. Copiar `.env.example` a `.env` y completar las contraseñas y la API key.
2. `./dev.sh up`, luego `./dev.sh init`.
3. Para volver atrás: `./dev.sh down` (conserva los datos) o `./dev.sh reset` (los borra con confirmación). No afecta nada de AWS.

## Open Questions

- Si el equipo quiere servir el frontend desde el compose, se agrega un perfil `front` en un change posterior. No cambia nada de lo definido aquí.
