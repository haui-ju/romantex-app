import psycopg

from ..catalog import source
from ..database.queries import dynamic_sql, scalar
from ..settings import LoaderSettings


def verify_counts(conn: psycopg.Connection, settings: LoaderSettings) -> list[str]:
    problems = []
    for table in source.TABLES:
        expected = len(source.read_rows(settings.catalog_dir, table))
        qualified = f"{source.SCHEMA_OF[table]}.{table}"
        actual = scalar(conn, dynamic_sql(f"SELECT count(*) FROM {qualified}"))
        if actual != expected:
            problems.append(f"{qualified}: tiene {actual} filas y el CSV tiene {expected}")
    return problems
