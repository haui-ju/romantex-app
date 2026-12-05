"""Mide el texto a SQL con modelos reales: `uv run python -m app.assistant.text_to_sql.evaluation`."""

import argparse
import asyncio
import sys
from functools import partial

from ....common.errors import InvalidSettings
from ....common.settings import load_settings
from ....common.tracing import configure_tracing
from ...behavior.errors import InvalidBehavior
from ...behavior.reader import load_behavior
from ...sql.executor import execute
from ..factory import NOT_CONFIGURED, build_catalog
from .errors import InvalidSqlCases
from .reader import load_cases
from .report import format_report
from .service import evaluate


def main(argv: list[str] | None = None) -> int:
    argparse.ArgumentParser(prog="python -m app.assistant.text_to_sql.evaluation", description=__doc__).parse_args(argv)

    try:
        settings = load_settings()
        behavior = load_behavior()
        cases = load_cases().cases
    except (InvalidSettings, InvalidBehavior, InvalidSqlCases) as error:
        print(error, file=sys.stderr)
        return 2
    catalog = build_catalog(settings, behavior)
    if catalog is None:
        print(NOT_CONFIGURED, file=sys.stderr)
        return 2
    configure_tracing(settings)
    run_reference = partial(execute, database_url=settings.sql_reader_database_url.get_secret_value())
    results = asyncio.run(evaluate(catalog, run_reference, cases))
    print(format_report(results, settings.sql_model, behavior.policy.version))
    return 1 if any(result.failure for result in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
