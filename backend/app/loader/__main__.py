import argparse
import sys

import psycopg

from .errors import IncompleteSettings, InvalidDictionary, InvalidEmbedding, InvalidSource, VerificationFailed
from .settings import LoaderSettings
from .steps import Step, run_step

HELP = {
    Step.CATALOG: "Carga el catálogo (negocio) y los documentos de las fichas (rag) desde los CSV",
    Step.EMBEDDINGS: "Calcula los embeddings de los fragmentos de las fichas",
    Step.DICTIONARY: "Carga el diccionario de datos, sus ejemplos y los comentarios de la base",
    Step.CHECKPOINTER: "Crea las tablas del checkpointer de LangGraph en el esquema chat",
    Step.VERIFY: "Comprueba conteos, embeddings, permisos, comentarios y ejemplos del diccionario",
    Step.ALL: "Ejecuta todos los pasos en orden",
}
EXPECTED_ERRORS = (IncompleteSettings, InvalidSource, InvalidDictionary, InvalidEmbedding)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m app.loader", description="Carga inicial de la base de datos")
    subparsers = parser.add_subparsers(dest="step", metavar="paso", required=True)
    for step, text in HELP.items():
        subparsers.add_parser(step.value, help=text, description=text)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        run_step(Step(args.step), LoaderSettings.from_env())
    except VerificationFailed as error:
        print("error: la verificación encontró problemas", file=sys.stderr)
        for problem in error.problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    except EXPECTED_ERRORS as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except psycopg.OperationalError as error:
        print(f"error: no se pudo conectar a la base: {str(error).splitlines()[0]}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
