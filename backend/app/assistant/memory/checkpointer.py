import logging
from typing import Any, NamedTuple

from langchain_core.embeddings import Embeddings
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.store.postgres.aio import AsyncPostgresStore
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from ...common.database import EMBEDDING_DIMENSIONS, MEMORY_SCHEMAS, url_with_schema
from ...common.settings import ServerSettings
from ..intent import Intent
from ..llm import build_embeddings
from .store import TEXT_FIELD, PreferenceStore

logger = logging.getLogger("app.memory")

POOL_SIZE = 3
OPEN_TIMEOUT_SECONDS = 5


class OpenedMemory(NamedTuple):
    checkpointer: AsyncPostgresSaver
    # None sin modelo de embeddings: las preferencias quedan solo en la conversación.
    preferences: PreferenceStore | None


class Memory:
    """Las dos memorias de LangGraph sobre un pool que se abre y se cierra con el servidor."""

    def __init__(self, url: str, embeddings: Embeddings | None = None) -> None:
        self._url = url_with_schema(url, MEMORY_SCHEMAS)
        self._embeddings = embeddings
        self._pool: AsyncConnectionPool[Any] | None = None

    async def open(self) -> OpenedMemory:
        """Abre el pool (necesita el lazo de eventos, por eso no se crea al construir) y arma las memorias."""
        pool = AsyncConnectionPool(
            self._url,
            min_size=1,
            max_size=POOL_SIZE,
            kwargs={"autocommit": True, "prepare_threshold": 0, "row_factory": dict_row},
            open=False,
        )
        await pool.open(wait=True, timeout=OPEN_TIMEOUT_SECONDS)
        self._pool = pool
        # Los tipos propios que viajan en el estado se declaran: LangGraph dejará de leer los que no lo estén.
        serde = JsonPlusSerializer(allowed_msgpack_modules=[(Intent.__module__, Intent.__name__)])
        saver = AsyncPostgresSaver(pool, serde=serde)  # type: ignore[arg-type]
        return OpenedMemory(saver, self._preferences(pool))

    def _preferences(self, pool: AsyncConnectionPool[Any]) -> PreferenceStore | None:
        if self._embeddings is None:
            return None
        index: Any = {"dims": EMBEDDING_DIMENSIONS, "embed": self._embeddings, "fields": [TEXT_FIELD]}
        return PreferenceStore(AsyncPostgresStore(pool, index=index))  # type: ignore[arg-type]

    async def close(self) -> None:
        if self._pool is not None:
            await self._pool.close()


def build_memory(settings: ServerSettings) -> Memory | None:
    """La memoria del agente, o None si falta la base o FAKE_LLM está encendido: no recuerda."""
    if settings.fake_llm:
        return None
    url = settings.app_database_url.get_secret_value()
    if not url:
        logger.warning("Sin memoria de la conversación: falta DATABASE_URL_APP")
        return None
    if not (settings.embedding_model and settings.openai_api_key.get_secret_value()):
        logger.warning("Sin memoria de largo plazo: faltan EMBEDDING_MODEL u OPENAI_API_KEY")
        return Memory(url)
    return Memory(url, build_embeddings(settings))
