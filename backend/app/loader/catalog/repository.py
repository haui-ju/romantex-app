import psycopg

from ..database import introspection
from ..database.queries import dynamic_sql
from ..settings import LoaderSettings
from . import images, source

# Si el texto de un fragmento cambia, el trigger de la tabla deja su vector vacío y `reembed` lo recalcula.
UPSERT_FRAGMENT = (
    "INSERT INTO rag.fragmentos (tela_id, seccion, contenido) VALUES (%s, %s, %s) "
    "ON CONFLICT (tela_id, seccion) DO UPDATE SET contenido = EXCLUDED.contenido "
    "WHERE rag.fragmentos.contenido IS DISTINCT FROM EXCLUDED.contenido"
)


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
    updatable = [c for c in columns if c not in key]
    action = "DO UPDATE SET " + ", ".join(f"{c} = EXCLUDED.{c}" for c in updatable) if updatable else "DO NOTHING"
    conn.execute(
        dynamic_sql(
            f"INSERT INTO {target} ({column_list}) SELECT {column_list} FROM {staging} "
            f"ON CONFLICT ({', '.join(key)}) {action}"
        )
    )


def load_fragments(conn: psycopg.Connection, settings: LoaderSettings) -> None:
    """Carga el texto de las fichas, sin vector: el cálculo es del paso `reembed`."""
    rows = source.read_rows(settings.catalog_dir, "fragmentos")
    conn.cursor().executemany(UPSERT_FRAGMENT, [(row["tela_id"], row["seccion"], row["contenido"]) for row in rows])
