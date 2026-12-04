from enum import StrEnum

from .catalog.service import load_catalog
from .checkpointer.setup import create_tables
from .dictionary.service import load_dictionary
from .embeddings.client import Embedder
from .embeddings.service import compute_fragment_embeddings
from .settings import LoaderSettings
from .verification.service import verify


class Step(StrEnum):
    """Pasos del comando; sus nombres son texto de interfaz y se conservan en español."""

    CATALOG = "catalogo"
    EMBEDDINGS = "embeddings"
    DICTIONARY = "diccionario"
    CHECKPOINTER = "checkpointer"
    VERIFY = "verificar"
    ALL = "todo"


ORDER = (Step.CATALOG, Step.EMBEDDINGS, Step.DICTIONARY, Step.CHECKPOINTER, Step.VERIFY)


def run_step(step: Step, settings: LoaderSettings, embed: Embedder | None = None) -> None:
    match step:
        case Step.ALL:
            for next_step in ORDER:
                run_step(next_step, settings, embed)
        case Step.CATALOG:
            load_catalog(settings)
            print("catalogo: cargado")
        case Step.EMBEDDINGS:
            print(f"embeddings: {compute_fragment_embeddings(settings, embed)} fichas calculadas")
        case Step.DICTIONARY:
            load_dictionary(settings, embed)
            print("diccionario: cargado")
        case Step.CHECKPOINTER:
            create_tables(settings)
            print("checkpointer: tablas listas")
        case Step.VERIFY:
            verify(settings)
            print("verificar: todo correcto")
