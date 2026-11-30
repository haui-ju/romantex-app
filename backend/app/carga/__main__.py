import argparse
import sys

import psycopg

from . import pasos
from .config import Config, ConfiguracionIncompleta
from .diccionario import DiccionarioInvalido
from .origen import OrigenInvalido
from .vectores import EmbeddingInvalido
from .verificacion import VerificacionFallida

AYUDA = {
    "catalogo": "Carga el catálogo (negocio) y los documentos de las fichas (rag) desde los CSV",
    "embeddings": "Calcula los embeddings de los fragmentos de las fichas",
    "diccionario": "Carga el diccionario de datos de la vista del catálogo y sus ejemplos",
    "checkpointer": "Crea las tablas del checkpointer de LangGraph en el esquema chat",
    "verificar": "Comprueba conteos, embeddings, permisos y ejemplos del diccionario",
    "todo": "Ejecuta todos los pasos en orden",
}
ERRORES_ESPERADOS = (ConfiguracionIncompleta, OrigenInvalido, DiccionarioInvalido, EmbeddingInvalido)


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m app.carga", description="Carga inicial de la base de datos")
    subparsers = parser.add_subparsers(dest="paso", metavar="paso", required=True)
    for nombre, ayuda in AYUDA.items():
        subparsers.add_parser(nombre, help=ayuda, description=ayuda)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argv)
    try:
        pasos.ejecutar(args.paso, Config.desde_entorno())
    except VerificacionFallida as error:
        print("error: la verificación encontró problemas", file=sys.stderr)
        for problema in error.problemas:
            print(f"  - {problema}", file=sys.stderr)
        return 1
    except ERRORES_ESPERADOS as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except psycopg.OperationalError as error:
        print(f"error: no se pudo conectar a la base: {str(error).splitlines()[0]}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
