# Tasks

> Rutas relativas a `project/app/infra/`. Requisito: Docker con Compose v2. Este change no crea nada del backend: solo lo referencia.

## 1. Configuración

- [x] 1.1 Crear `local/.env.example` con `DB_ADMIN_PASSWORD`, `DB_CARGA_PASSWORD`, `DB_APP_PASSWORD`, `DB_SQL_LECTOR_PASSWORD`, `OPENAI_API_KEY`, `ROUTER_MODEL`, `SQL_MODEL`, `ANSWER_MODEL`, `CORS_ORIGIN`, `DB_PORT` y `API_PORT`, con marcadores (`cambiar-...`) y un comentario por línea que diga a qué parámetro de SSM equivale. Verificar con `grep -E "sk-|[A-Za-z0-9]{32,}" local/.env.example`, que no debe devolver ningún secreto con forma real.
- [x] 1.2 Comprobar que `.env` y `local/.env` quedan ignorados por el `.gitignore` de `project/app`, y agregar la regla si falta (solo el archivo, sin operaciones de git). Verificar con `git check-ignore -v local/.env` desde `project/app`, que muestra la regla.

## 2. Compose

- [x] 2.1 Crear `local/compose.yaml` con el servicio `db`:
  - Imagen `pgvector/pgvector:pg17`, `POSTGRES_USER=admin` y `POSTGRES_PASSWORD=${DB_ADMIN_PASSWORD}`.
  - Volumen con nombre `romantex-pg` y puerto `127.0.0.1:${DB_PORT:-5432}:5432`.
  - Healthcheck con `pg_isready`.

  Verificar con `docker compose -f local/compose.yaml config` (válido) y, al levantar, `docker compose ps`, que muestra `db` como `healthy`.
- [x] 2.2 Agregar el servicio `api`:
  - `build.context: ../../backend` y `depends_on` de `db` con `condition: service_healthy`.
  - Variables `DATABASE_URL_APP` y `DATABASE_URL_SQL_LECTOR` armadas con las contraseñas del `.env`, más la API key, los modelos y `CORS_ORIGIN`.
  - Puerto `127.0.0.1:${API_PORT:-8000}:8000`.
  - Perfil `api`, para poder levantar solo la base.

  Verificar con `docker compose --profile api config`, que muestra el servicio con todas las variables.
- [x] 2.3 Comprobar paridad y persistencia. Con `db` arriba:
  - `SELECT version()` muestra 17.x.
  - `SELECT * FROM pg_available_extensions WHERE name='vector'` devuelve una fila.
  - Tras `down` y `up`, una tabla de prueba creada antes sigue existiendo, y se borra al final.
  - Desde otra interfaz que no sea `127.0.0.1`, el puerto no responde (`ss -ltn` muestra `127.0.0.1:5432`).

  Anotar los resultados en `local/README.md`.

## 3. Inicialización

- [x] 3.1 Crear `local/init/00-init.sh`, que corre dentro del contenedor `db` con `admin`. Hace lo siguiente:
  - Crea la base `romantex` si no existe y, dentro de ella, la extensión `vector`.
  - Crea los esquemas `negocio`, `rag`, `diccionario_datos` y `chat`, con `carga` como dueño.
  - Crea los usuarios `carga`, `app` y `sql_lector` con sus contraseñas, o les actualiza la contraseña si ya existen.
  - A `sql_lector` le fija `default_transaction_read_only = on` y `statement_timeout = '3s'`.
  - Ejecuta `REVOKE CREATE ON SCHEMA public FROM PUBLIC`.

  Verificar con:
  - Dos ejecuciones seguidas que terminan con código 0.
  - `\dn` muestra los cuatro esquemas con dueño `carga`.
  - `\du` muestra los tres usuarios.
  - Como `sql_lector`, `SHOW default_transaction_read_only` devuelve `on`.
- [x] 3.2 Agregar a la inicialización el paso del backend. Si existe `../../backend/db/`:
  - Ejecuta sus `NN-*.sql` en orden numérico, cada uno con el usuario de su línea `-- usuario: <nombre>` (`carga` por defecto).
  - Se detiene en el primer error y muestra el archivo.

  Si la carpeta no existe o está vacía, avisa y termina con código 0. Verificar con una carpeta temporal que tenga dos SQL de prueba (uno con `-- usuario: app`): se ejecutan en orden y con su usuario, y un tercer archivo con error detiene el proceso y nombra el archivo. Borrar los archivos de prueba al terminar.

## 4. Comandos

- [x] 4.1 Crear `local/dev.sh` (ejecutable) con `up`, `down`, `init`, `reset`, `psql [usuario]`, `logs [servicio]` y `estado`:
  - `up` exige `.env` (si falta, explica cómo copiar `.env.example`) y levanta `api` solo si existe `../../backend/Dockerfile`; si no, avisa.
  - `up` también detecta un puerto ocupado y sugiere `DB_PORT` o `API_PORT`.
  - `reset` pide confirmación escrita antes de `down -v`, y después hace `up` e `init`.
  - `psql` usa `romantex` y el usuario indicado (`admin` por defecto).
  - `estado` muestra los contenedores, la salud y los puertos.

  Verificar cada subcomando a mano:
  - Sin `.env`, el mensaje es claro.
  - Sin `Dockerfile`, solo sube `db`.
  - `reset` cancelado no borra nada.
  - `psql sql_lector` conecta como ese usuario.
- [x] 4.2 Escribir `local/README.md` con:
  - Requisitos y primeros pasos (copiar `.env`, `up`, `init`).
  - Tabla de variables del `.env` y el parámetro de SSM que les corresponde.
  - Contrato con el backend (`backend/Dockerfile`, contexto de construcción, `backend/db/NN-*.sql` con `-- usuario:`).
  - Tabla de comandos y solución de problemas (puerto ocupado, reiniciar desde cero).

  Verificar siguiendo el README desde cero en una carpeta limpia hasta tener `db` sana e inicializada.

## 5. Integración

- [x] 5.1 Recorrido completo:
  - `./dev.sh reset` → `./dev.sh init` deja la base inicializada.
  - `./dev.sh estado` muestra `db` sana.
  - `./dev.sh psql app` puede leer el esquema `negocio`, pero no crear tablas en él.
  - `./dev.sh psql sql_lector` rechaza un `CREATE TABLE`, porque la transacción es de solo lectura.
  - `./dev.sh down` lo detiene.

  Verificar anotando la salida de cada paso en `local/README.md` (sección «Comprobado»).

## Workflow follow-up

- Archivar con `/opsx:archive entorno-local` desde `project/app/infra`.
- Cuando el backend entregue su `Dockerfile` y `backend/db/`, repetir 5.1 con el perfil `api` (lo verifica el change `base-de-datos` del backend).
