# Entorno local

Parte `local/` de [`infra/`](../README.md): lo que corre en tu computadora. Lo de AWS irá en otra carpeta de `infra/`.


Base de datos y API del asistente en tu máquina, con la misma versión de PostgreSQL, los mismos usuarios y las mismas claves de configuración que en AWS, sin gastar créditos.

Requisitos: Docker con Compose v2.

## Qué hay en esta carpeta

| Archivo | Qué es |
|---|---|
| `docker-compose.yml` | Define los contenedores: `db` (PostgreSQL con pgvector) y `api` (apagado hasta que exista `backend/Dockerfile`). No hay un `Dockerfile` aquí porque la base usa una imagen ya hecha; el de la API será `backend/Dockerfile`. |
| `dev.sh` | Script que envuelve los comandos de Docker (`up`, `init`, `reset`…). |
| `init/00-init.sh` | Crea la base `romantex`, los usuarios, la extensión `vector` y los esquemas. |
| `.env` y `.env.example` | Claves y dónde se publican la base y la API. El `.env` real no se sube a git. |

Los datos viven en el volumen de Docker `romantex-pg`: sobreviven a `./dev.sh down` y se borran con `./dev.sh reset`.

## Primeros pasos

```bash
cp .env.example .env     # completa los valores
./dev.sh up              # levanta la base (y la API si existe backend/Dockerfile)
./dev.sh init            # base, esquemas y usuarios, y luego el SQL del backend
```

## Variables de `.env`

| Variable | Parámetro de SSM en AWS |
|---|---|
| `DB_ADMIN_PASSWORD` | `/romantex/db/admin` |
| `DB_CARGA_PASSWORD` | `/romantex/db/carga` |
| `DB_APP_PASSWORD` | `/romantex/db/app` |
| `DB_SQL_LECTOR_PASSWORD` | `/romantex/db/sql_lector` |
| `OPENAI_API_KEY` | `OPENAI_API_KEY` |
| `ROUTER_MODEL`, `SQL_MODEL`, `ANSWER_MODEL` | los mismos nombres |
| `CORS_ORIGIN` | dominio de CloudFront |
| `DB_HOST`, `DB_PORT` | solo local: dónde se publica la base en tu máquina (por defecto `127.0.0.1` y 5432) |
| `API_HOST`, `API_PORT` | solo local: dónde se publica la API (por defecto `127.0.0.1` y 8000) |

Las contraseñas van en las URL de conexión de la API: usa letras, números y guiones.

## Comandos

| Comando | Qué hace |
|---|---|
| `./dev.sh up` | Levanta la base y, si existe `backend/Dockerfile`, también la API |
| `./dev.sh init` | Crea la base `romantex`, la extensión `vector`, los esquemas y los usuarios; después ejecuta `backend/db/NN-*.sql` |
| `./dev.sh reset` | Pide escribir «borrar», elimina el volumen y vuelve a hacer `up` e `init` |
| `./dev.sh psql [usuario]` | Consola SQL en `romantex` (por defecto `admin`) |
| `./dev.sh logs [servicio]` | Registros en vivo |
| `./dev.sh estado` | Contenedores, salud y puertos |
| `./dev.sh down` | Detiene todo y conserva los datos |

## Conectarte con DBeaver (u otro cliente)

Con la base levantada (`./dev.sh up`), crea una conexión PostgreSQL con estos datos:

| Campo | Valor |
|---|---|
| Host | `DB_HOST` (por defecto `127.0.0.1`) |
| Puerto | `DB_PORT` (por defecto `5432`) |
| Base de datos | `romantex` |
| Usuario | `admin` para ver todo, o `carga`, `app` o `sql_lector` para ver lo que ve cada uno |
| Contraseña | la de ese usuario en este `.env` (`DB_ADMIN_PASSWORD`, `DB_CARGA_PASSWORD`…) |

El host y el puerto salen del `.env`: están en la línea `ports` de `docker-compose.yml` como `${DB_HOST}:${DB_PORT}`. Si cambias `DB_PORT`, cambia también el puerto de tu conexión y el de las URL de `../backend/.env`.

## Carga de datos

`./dev.sh init` deja la estructura. Los datos los carga el backend con `DATABASE_URL_CARGA` (conexión como `carga` a `${DB_HOST}:${DB_PORT}`); los pasos están en `../backend/README.md`.

## Contrato con el backend

- `backend/Dockerfile`: imagen de la API. El contexto de construcción es `backend/`, y la API escucha en el puerto 8000.
- `backend/db/NN-*.sql`: tablas, vistas, índices, permisos y datos. Se ejecutan en orden numérico. La línea `-- usuario: <nombre>` indica con qué usuario corre cada archivo; sin ella, corre como `carga`.

## Solución de problemas

- **Puerto ocupado:** cambia `DB_PORT` o `API_PORT` en `.env`.
- **Las claves del `.env` no funcionan (`password authentication failed`):** la clave del administrador se fija solo al crear el volumen. Si cambiaste las claves después, ejecuta `./dev.sh reset` (borra los datos locales).
- **Empezar de cero:** `./dev.sh reset`.
- **Un SQL falla:** `init` se detiene y nombra el archivo; corrígelo y vuelve a ejecutar `./dev.sh init`.

## Comprobado

- PostgreSQL 17.12 con la extensión `vector` disponible.
- Los datos persisten tras `./dev.sh down` y `./dev.sh up`.
- Con `DB_HOST=127.0.0.1` el puerto solo escucha en esa dirección (`127.0.0.1:5432`).
- `./dev.sh init` se ejecuta dos veces seguidas sin errores; deja los esquemas `negocio`, `rag`, `diccionario_datos` y `chat` con dueño `carga`, y `PUBLIC` sin permiso de crear en `public`.
- `sql_lector` tiene `default_transaction_read_only = on` y `statement_timeout = 3s`: `CREATE TABLE` falla con «cannot execute CREATE TABLE in a read-only transaction».
- `app` tiene acceso a los cuatro esquemas y `sql_lector` solo a `negocio`; ninguno puede crear objetos. Con una tabla de prueba y su `GRANT SELECT`, ambos la leen; `app` no puede crear tablas en `negocio` («permission denied for schema negocio») y `sql_lector` no puede leer `rag` («permission denied for schema rag»).
- Con archivos SQL de prueba en `backend/db/`: se ejecutan en orden, con el usuario de su línea `-- usuario:`, y un error detiene el proceso nombrando el archivo.
- Sin `.env`, `up` explica cómo crearlo; sin `backend/Dockerfile`, levanta solo la base; con un puerto ocupado, indica qué variable cambiar; un `reset` cancelado no borra nada.
