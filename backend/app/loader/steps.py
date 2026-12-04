from enum import StrEnum

from .maintenance.checkpointer.setup import create_tables
from .maintenance.dictionary.service import load_dictionary
from .maintenance.embeddings.client import Embedder
from .maintenance.embeddings.service import reembed
from .maintenance.verification.service import verify
from .seed.service import seed
from .settings import LoaderSettings


class Step(StrEnum):
    """Pasos del comando; sus nombres son texto de interfaz y se conservan en español."""

    SEED = "semilla"
    REEMBED = "reembed"
    DICTIONARY = "diccionario"
    CHECKPOINTER = "checkpointer"
    VERIFY = "verificar"
    ALL = "todo"


ORDER = (Step.SEED, Step.REEMBED, Step.DICTIONARY, Step.CHECKPOINTER, Step.VERIFY)


def run_step(step: Step, settings: LoaderSettings, embed: Embedder | None = None, force: bool = False) -> None:
    match step:
        case Step.ALL:
            for next_step in ORDER:
                run_step(next_step, settings, embed)
        case Step.SEED:
            if seed(settings):
                print("semilla: cargada")
            else:
                print("semilla: la base ya tiene datos, no se ejecutó")
        case Step.REEMBED:
            print(f"reembed: {reembed(settings, embed, force)} fragmentos calculados")
        case Step.DICTIONARY:
            load_dictionary(settings, embed)
            print("diccionario: cargado")
        case Step.CHECKPOINTER:
            create_tables(settings)
            print("checkpointer: tablas listas")
        case Step.VERIFY:
            verify(settings)
            print("verificar: todo correcto")
