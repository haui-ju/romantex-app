from typing import Any

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.store.postgres import PostgresStore

from ....common.database import EMBEDDING_DIMENSIONS, MEMORY_SCHEMAS, url_with_schema
from ...settings import LoaderSettings


def _no_embedding(texts: list[str]) -> list[list[float]]:
    raise RuntimeError("crear las tablas no calcula vectores")


def create_tables(settings: LoaderSettings) -> None:
    """Las tablas de las dos memorias: el checkpointer (por conversación) y el Store (entre conversaciones)."""
    settings.require("loader_database_url")
    url = url_with_schema(settings.loader_database_url, MEMORY_SCHEMAS)
    with PostgresSaver.from_conn_string(url) as saver:
        saver.setup()
    # Para crear `store_vectors` solo importan las dimensiones: no se llama a OpenAI.
    index: Any = {"dims": EMBEDDING_DIMENSIONS, "embed": _no_embedding}
    with PostgresStore.from_conn_string(url, index=index) as store:
        store.setup()
