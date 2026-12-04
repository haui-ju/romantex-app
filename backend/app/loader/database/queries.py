from collections.abc import Sequence
from typing import Any, LiteralString, cast

import psycopg
from psycopg import sql


def dynamic_sql(text: str) -> sql.SQL:
    """Marca como SQL un texto armado con nombres de tablas y columnas que salen de constantes del código.

    psycopg exige literales para evitar inyección; aquí los nombres nunca vienen de una entrada del usuario
    (los valores siempre van como parámetros).
    """
    return sql.SQL(cast(LiteralString, text))


def scalar(conn: psycopg.Connection, query: sql.SQL | sql.Composed, params: Sequence[Any] | None = None) -> Any:
    """Devuelve la primera columna de la primera fila; la consulta siempre debe devolver una fila."""
    row = conn.execute(query, params).fetchone()
    if row is None:
        raise RuntimeError("la consulta no devolvió ninguna fila")
    return row[0]
