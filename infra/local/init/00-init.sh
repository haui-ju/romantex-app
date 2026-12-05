#!/usr/bin/env bash
# Corre como administrador: en el contenedor db (local) o en la tarea de inicialización (AWS). Es repetible.
# Nombre de la base, usuarios y claves vienen del entorno; nada está escrito a mano.
set -euo pipefail

export PGOPTIONS="-c client_min_messages=warning"

: "${DB_NAME:?falta DB_NAME}"
: "${DB_ADMIN_USER:?falta DB_ADMIN_USER}"
: "${DB_CARGA_USER:?falta DB_CARGA_USER}" "${DB_CARGA_PASSWORD:?falta DB_CARGA_PASSWORD}"
: "${DB_APP_USER:?falta DB_APP_USER}" "${DB_APP_PASSWORD:?falta DB_APP_PASSWORD}"
: "${DB_SQL_LECTOR_USER:?falta DB_SQL_LECTOR_USER}" "${DB_SQL_LECTOR_PASSWORD:?falta DB_SQL_LECTOR_PASSWORD}"

# Variables de psql con los nombres: se usan como :"carga_user", :"app_user"...
VARS=(
  -v admin_user="$DB_ADMIN_USER" -v carga_user="$DB_CARGA_USER"
  -v app_user="$DB_APP_USER" -v sql_lector_user="$DB_SQL_LECTOR_USER"
)

psql_admin() { psql -q -v ON_ERROR_STOP=1 -U "$DB_ADMIN_USER" "${VARS[@]}" "$@"; }

psql_admin -d postgres -v dbname="$DB_NAME" <<'SQL'
SELECT format('CREATE DATABASE %I OWNER %I', :'dbname', :'admin_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'dbname') \gexec
SQL

declare -A claves=(
  ["$DB_CARGA_USER"]="$DB_CARGA_PASSWORD"
  ["$DB_APP_USER"]="$DB_APP_PASSWORD"
  ["$DB_SQL_LECTOR_USER"]="$DB_SQL_LECTOR_PASSWORD"
)
for rol in "${!claves[@]}"; do
  psql_admin -d postgres -v rol="$rol" -v clave="${claves[$rol]}" <<'SQL'
SELECT format('CREATE ROLE %I LOGIN', :'rol')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'rol') \gexec
SELECT format('ALTER ROLE %I PASSWORD %L', :'rol', :'clave') \gexec
SQL
done

psql_admin -d "$DB_NAME" <<'SQL'
CREATE EXTENSION IF NOT EXISTS vector;

-- En RDS el administrador no es superusuario: para crear esquemas de `carga` y restaurar necesita ser su miembro.
GRANT :"carga_user" TO CURRENT_USER;

SELECT format('CREATE SCHEMA IF NOT EXISTS %I AUTHORIZATION %I', esquema, :'carga_user')
FROM unnest(ARRAY['negocio', 'rag', 'diccionario_datos', 'chat']) AS esquema \gexec
SELECT format('ALTER SCHEMA %I OWNER TO %I', esquema, :'carga_user')
FROM unnest(ARRAY['negocio', 'rag', 'diccionario_datos', 'chat']) AS esquema \gexec

REVOKE CREATE ON SCHEMA public FROM PUBLIC;

GRANT USAGE ON SCHEMA negocio, rag, diccionario_datos, chat TO :"app_user";
GRANT USAGE ON SCHEMA negocio TO :"sql_lector_user";

ALTER ROLE :"sql_lector_user" SET default_transaction_read_only = on;
ALTER ROLE :"sql_lector_user" SET statement_timeout = '3s';
SQL
