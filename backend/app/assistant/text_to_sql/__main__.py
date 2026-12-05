"""Prueba a mano del texto a SQL: `uv run python -m app.assistant.text_to_sql "¿Qué telas rojas tienen?"`."""

import argparse
import asyncio
import sys

from ...common.errors import InvalidSettings
from ...common.settings import load_settings
from ...common.tracing import configure_tracing
from ..behavior.errors import InvalidBehavior
from ..behavior.reader import load_behavior
from .errors import CatalogUnavailable
from .factory import NOT_CONFIGURED, build_catalog


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.assistant.text_to_sql", description=__doc__)
    parser.add_argument("pregunta", help="Pregunta de un cliente sobre el catálogo")
    args = parser.parse_args(argv)

    try:
        settings = load_settings()
        behavior = load_behavior()
    except (InvalidSettings, InvalidBehavior) as error:
        print(error, file=sys.stderr)
        return 2
    catalog = build_catalog(settings, behavior)
    if catalog is None:
        print(NOT_CONFIGURED, file=sys.stderr)
        return 2
    configure_tracing(settings)
    try:
        answer = asyncio.run(catalog.ask(args.pregunta))
    except CatalogUnavailable as error:
        print(error, file=sys.stderr)
        return 1
    for number, attempt in enumerate(answer.attempts, start=1):
        print(f"Intento {number}: {attempt.sql}")
        if attempt.error:
            print(f"  error: {attempt.error}")
    if answer.result is None:
        print("No se pudo consultar el catálogo.", file=sys.stderr)
        return 1
    print(answer.result.to_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
