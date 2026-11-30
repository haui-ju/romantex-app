#!/usr/bin/env bash
# Corre dentro del contenedor db como admin. Es repetible.
set -euo pipefail

export PGOPTIONS="-c client_min_messages=warning"

psql_admin() { psql -q -v ON_ERROR_STOP=1 -U admin "$@"; }

psql_admin -d postgres <<'SQL'
SELECT 'CREATE DATABASE romantex OWNER admin'
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = 'romantex') \gexec
SQL

declare -A contrasenas=(
  [carga]="$DB_CARGA_PASSWORD"
  [app]="$DB_APP_PASSWORD"
  [sql_lector]="$DB_SQL_LECTOR_PASSWORD"
)
for rol in "${!contrasenas[@]}"; do
  psql_admin -d postgres -v rol="$rol" -v clave="${contrasenas[$rol]}" <<'SQL'
SELECT format('CREATE ROLE %I LOGIN', :'rol')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'rol') \gexec
SELECT format('ALTER ROLE %I PASSWORD %L', :'rol', :'clave') \gexec
SQL
done

psql_admin -d romantex <<'SQL'
CREATE EXTENSION IF NOT EXISTS vector;

SELECT format('CREATE SCHEMA IF NOT EXISTS %I AUTHORIZATION carga', esquema)
FROM unnest(ARRAY['negocio', 'rag', 'diccionario_datos', 'chat']) AS esquema \gexec
SELECT format('ALTER SCHEMA %I OWNER TO carga', esquema)
FROM unnest(ARRAY['negocio', 'rag', 'diccionario_datos', 'chat']) AS esquema \gexec

REVOKE CREATE ON SCHEMA public FROM PUBLIC;

GRANT USAGE ON SCHEMA negocio, rag, diccionario_datos, chat TO app;
GRANT USAGE ON SCHEMA negocio TO sql_lector;

ALTER ROLE sql_lector SET default_transaction_read_only = on;
ALTER ROLE sql_lector SET statement_timeout = '3s';
SQL
