"""Prueba a mano del clasificador: `uv run python -m app.assistant.classifier "frase" "otra frase"`."""

import argparse
import asyncio
import sys

from ...common.errors import InvalidSettings
from ...common.settings import load_settings
from ...common.tracing import configure_tracing
from ..behavior.errors import InvalidBehavior
from ..behavior.reader import load_behavior
from .service import Classifier, build_classifier


async def classify_all(classifier: Classifier, phrases: list[str]) -> list[str]:
    """Una línea «frase → intención» por frase, en el mismo orden."""
    return [f"{phrase} → {(await classifier.classify(phrase)).value}" for phrase in phrases]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.assistant.classifier", description=__doc__)
    parser.add_argument("frases", nargs="+", help="Mensajes de cliente a clasificar")
    args = parser.parse_args(argv)

    try:
        settings = load_settings()
        behavior = load_behavior()
    except (InvalidSettings, InvalidBehavior) as error:
        print(error, file=sys.stderr)
        return 2
    classifier = build_classifier(settings, behavior)
    if classifier is None:
        print(
            "El clasificador no está configurado: define OPENAI_API_KEY y ROUTER_MODEL en backend/.env "
            "(con FAKE_LLM=true no hay clasificador).",
            file=sys.stderr,
        )
        return 2
    # Con LANGSMITH_TRACING=true en el .env, cada frase queda como una traza.
    configure_tracing(settings)
    print("\n".join(asyncio.run(classify_all(classifier, args.frases))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
