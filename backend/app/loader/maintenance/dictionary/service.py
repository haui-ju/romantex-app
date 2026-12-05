"""Lo que `reembed` deja al día en el diccionario después de editarlo en la base."""

import psycopg

from . import comments, repository, view_inspector


def refresh_from_data(conn: psycopg.Connection) -> None:
    """Actualiza el tipo de cada columna y, donde se pida, sus valores de ejemplo según los datos actuales."""
    for table in repository.tables(conn):
        if not view_inspector.table_exists(conn, table.qualified_name):
            continue  # `verificar` lo informa
        types = dict(view_inspector.table_columns(conn, table.qualified_name))
        for column in table.columns:
            if column.name not in types:
                continue
            values = column.example_values
            if column.values_mode:
                values = view_inspector.distinct_values(
                    conn, table.schema_name, table.name, column.name, column.values_mode
                )
            repository.update_derived(conn, column.id, types[column.name], values)


def write_comments(conn: psycopg.Connection) -> None:
    """Copia las descripciones del diccionario a los comentarios de la base."""
    for table in repository.tables(conn):
        if not view_inspector.table_exists(conn, table.qualified_name):
            continue
        real = {name for name, _ in view_inspector.table_columns(conn, table.qualified_name)}
        comments.apply_comments(conn, table, [column for column in table.columns if column.name in real])
