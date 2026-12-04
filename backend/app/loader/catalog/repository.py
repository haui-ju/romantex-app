import psycopg

from ..database import introspection
from ..database.queries import dynamic_sql
from ..settings import LoaderSettings
from . import images, source

# Columnas que se escriben al insertar pero nunca se pisan al actualizar: las calcula otro paso.
NOT_UPDATED = {"documentos": {"hash"}}


def load_table(conn: psycopg.Connection, table: str, settings: LoaderSettings) -> None:
    schema = source.SCHEMA_OF[table]
    target = f"{schema}.{table}"
    columns = introspection.loadable_columns(conn, schema, table)
    key = introspection.primary_key(conn, schema, table)
    column_list = ", ".join(columns)
    staging = f"carga_{table}"
    # Se copia a una tabla temporal y luego se hace upsert: COPY es rápido pero no admite ON CONFLICT.
    conn.execute(
        dynamic_sql(f"CREATE TEMP TABLE {staging} ON COMMIT DROP AS SELECT {column_list} FROM {target} WITH NO DATA")
    )
    with conn.cursor().copy(dynamic_sql(f"COPY {staging} ({column_list}) FROM STDIN")) as copy:
        for row in source.read_rows(settings.catalog_dir, table):
            row = images.prepare_row(table, row, settings.cdn_base_url)
            copy.write_row([row[column] for column in columns])
    updatable = [c for c in columns if c not in key and c not in NOT_UPDATED.get(table, ())]
    action = "DO UPDATE SET " + ", ".join(f"{c} = EXCLUDED.{c}" for c in updatable) if updatable else "DO NOTHING"
    conn.execute(
        dynamic_sql(
            f"INSERT INTO {target} ({column_list}) SELECT {column_list} FROM {staging} "
            f"ON CONFLICT ({', '.join(key)}) {action}"
        )
    )
