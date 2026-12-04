-- usuario: carga
-- Los nombres de los roles vienen de las variables de psql :"app_user" y :"sql_lector_user" (ver infra/local/.env).

GRANT SELECT ON ALL TABLES IN SCHEMA negocio, rag, diccionario_datos TO :"app_user";
GRANT SELECT ON ALL TABLES IN SCHEMA negocio TO :"sql_lector_user";

GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA chat TO :"app_user";
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA chat TO :"app_user";

ALTER DEFAULT PRIVILEGES IN SCHEMA chat GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO :"app_user";
ALTER DEFAULT PRIVILEGES IN SCHEMA chat GRANT USAGE, SELECT ON SEQUENCES TO :"app_user";
