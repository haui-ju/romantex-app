"""Prueba a mano de la búsqueda: `uv run python -m app.assistant.search "tela para sofá" --mascotas`."""

import argparse
import asyncio
import sys

from pydantic import ValidationError

from ...common.errors import InvalidSettings
from ...common.settings import load_settings
from .errors import SearchUnavailable
from .factory import NOT_CONFIGURED, build_search
from .models import FabricMatch, SearchFilters
from .service import DEFAULT_LIMIT

PREVIEW_CHARS = 110


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m app.assistant.search", description=__doc__)
    parser.add_argument("consulta", help="Lo que busca el cliente, en sus palabras")
    parser.add_argument("--mascotas", dest="pet_friendly", action="store_true", help="Solo aptas para mascotas")
    parser.add_argument("--exterior", dest="outdoor", action="store_true", help="Solo aptas para exterior")
    parser.add_argument("--antimanchas", dest="stain_resistant", action="store_true", help="Solo antimanchas")
    parser.add_argument("--repele-agua", dest="water_repellent", action="store_true", help="Solo repelentes al agua")
    parser.add_argument("--uso", dest="use", help="Por ejemplo tapicería o cortinas")
    parser.add_argument("--familia", dest="color_family", help="Familia de color, por ejemplo rojo")
    parser.add_argument("--precio-max", dest="max_price", type=float, help="Soles por metro")
    parser.add_argument("--limite", dest="limit", type=int, default=DEFAULT_LIMIT, help="Cuántas telas")
    return parser


def _lines(position: int, match: FabricMatch) -> list[str]:
    words = f"palabras #{match.word_rank}" if match.word_rank else "sin palabras en común"
    closest = match.sections[0]
    return [
        f"{position}. {match.name} · puntaje {match.score:.4f} · significado #{match.meaning_rank} · {words}",
        f"   {closest.name}: {closest.content[:PREVIEW_CHARS]}…",
    ]


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    options = vars(parser.parse_args(argv))
    query, limit = options.pop("consulta"), options.pop("limit")
    if limit < 1:
        parser.error("--limite debe ser al menos 1")
    try:
        filters = SearchFilters(**options)
        settings = load_settings()
    except ValidationError:
        parser.error("--precio-max debe ser mayor que 0")
    except InvalidSettings as error:
        print(error, file=sys.stderr)
        return 2
    search = build_search(settings)
    if search is None:
        print(NOT_CONFIGURED, file=sys.stderr)
        return 2
    try:
        matches = asyncio.run(search.search(query, filters, limit))
    except SearchUnavailable as error:
        print(error, file=sys.stderr)
        return 1
    if not matches:
        print("Ninguna tela cumple.")
        return 0
    print("\n".join(line for position, match in enumerate(matches, start=1) for line in _lines(position, match)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
