import psycopg
from psycopg import sql

from ...database.queries import dynamic_sql, scalar
from .models import ColumnEntry, TableEntry

RELKIND_TO_OBJECT = {"v": "VIEW", "m": "MATERIALIZED VIEW"}


def apply_comments(conn: psycopg.Connection, table: TableEntry, columns: list[ColumnEntry]) -> None:
    """Escribe con COMMENT ON la descripción de la tabla y de cada columna, para que la base se explique sola."""
    qualified = f"{table.schema_name}.{table.name}"
    relkind = scalar(conn, sql.SQL("SELECT relkind FROM pg_class WHERE oid = %s::regclass"), [qualified])
    object_type = RELKIND_TO_OBJECT.get(relkind, "TABLE")
    # COMMENT ON no admite parámetros: el texto y los nombres se componen con psycopg.sql para escaparlos.
    conn.execute(
        sql.SQL("COMMENT ON {kind} {name} IS {text}").format(
            kind=dynamic_sql(object_type),
            name=sql.Identifier(table.schema_name, table.name),
            text=sql.Literal(table.description),
        )
    )
    for column in columns:
        conn.execute(
            sql.SQL("COMMENT ON COLUMN {name} IS {text}").format(
                name=sql.Identifier(table.schema_name, table.name, column.name),
                text=sql.Literal(column.description),
            )
        )
