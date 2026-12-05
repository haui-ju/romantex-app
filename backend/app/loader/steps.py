from enum import StrEnum

from .maintenance.checkpointer.setup import create_tables
from .maintenance.embeddings.client import Embedder
from .maintenance.embeddings.service import reembed
from .maintenance.verification.service import verify
from .seed.service import seed, seed_dictionary
from .settings import LoaderSettings


class Step(StrEnum):
    """Pasos del comando; sus nombres son texto de interfaz y se conservan en español."""

    SEED = "semilla"
    REEMBED = "reembed"
    CHECKPOINTER = "checkpointer"
    VERIFY = "verificar"
    ALL = "todo"


ORDER = (Step.SEED, Step.REEMBED, Step.CHECKPOINTER, Step.VERIFY)


def run_step(step: Step, settings: LoaderSettings, embed: Embedder | None = None, force: bool = False) -> None:
    match step:
        case Step.ALL:
            for next_step in ORDER:
                run_step(next_step, settings, embed)
        case Step.SEED:
            seeded = [
                name for name, ran in (("catálogo", seed(settings)), ("diccionario", seed_dictionary(settings))) if ran
            ]
            if seeded:
                print(f"semilla: cargado {' y '.join(seeded)}")
            else:
                print("semilla: la base ya tiene datos, no se ejecutó")
        case Step.REEMBED:
            print(f"reembed: {reembed(settings, embed, force)} embeddings calculados")
        case Step.CHECKPOINTER:
            create_tables(settings)
            print("checkpointer: tablas listas")
        case Step.VERIFY:
            verify(settings)
            print("verificar: todo correcto")
