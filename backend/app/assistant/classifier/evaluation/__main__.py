"""Mide el acierto del clasificador con el modelo real: `uv run python -m app.assistant.classifier.evaluation`."""

import argparse
import asyncio
import sys

from ....common.errors import InvalidSettings
from ....common.settings import load_settings
from ....common.tracing import configure_tracing
from ...behavior.errors import InvalidBehavior
from ...behavior.reader import load_behavior
from ..service import NOT_CONFIGURED, build_classifier
from .errors import InvalidEvalSet
from .reader import load_eval_set
from .report import format_report
from .service import evaluate


def main(argv: list[str] | None = None) -> int:
    # Sin opciones, pero con argparse `--help` explica el comando en lugar de lanzar llamadas que cuestan.
    argparse.ArgumentParser(prog="python -m app.assistant.classifier.evaluation", description=__doc__).parse_args(argv)

    try:
        settings = load_settings()
        behavior = load_behavior()
        eval_set = load_eval_set()
    except (InvalidSettings, InvalidBehavior, InvalidEvalSet) as error:
        print(error, file=sys.stderr)
        return 2
    classifier = build_classifier(settings, behavior)
    if classifier is None:
        print(NOT_CONFIGURED, file=sys.stderr)
        return 2
    # Con LANGSMITH_TRACING=true en el .env, cada frase queda como una traza.
    configure_tracing(settings)
    result = asyncio.run(evaluate(classifier, eval_set.cases))
    print(format_report(result, settings.router_model, behavior.policy.version))
    return 1 if result.failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
