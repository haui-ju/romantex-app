"""Prueba a mano del SQL seguro: `uv run python -m app.assistant.sql "SELECT … FROM negocio.…"`."""

import argparse
import asyncio
import sys

from ...common.errors import InvalidSettings
from ...common.settings import load_settings
from .errors import RejectedSql, SqlExecutionError
from .executor import execute
from .validator import validate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.assistant.sql", description=__doc__)
    parser.add_argument("consulta", help="SQL de lectura sobre el esquema negocio")
    args = parser.parse_args(argv)

    try:
        settings = load_settings()
    except InvalidSettings as error:
        print(error, file=sys.stderr)
        return 2
    try:
        query = validate(args.consulta)
        print(f"SQL: {query.text}")
        result = asyncio.run(execute(query, settings.sql_reader_database_url.get_secret_value()))
    except RejectedSql as error:
        print(f"Rechazada: {error}", file=sys.stderr)
        return 1
    except SqlExecutionError as error:
        print(error, file=sys.stderr)
        return 1
    print(" | ".join(result.columns))
    for row in result.rows:
        print(" | ".join(str(value) for value in row))
    print(f"({len(result.rows)} filas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
