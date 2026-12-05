import logging
from typing import Any

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from ...common.database import url_with_schema
from ...common.settings import ServerSettings

logger = logging.getLogger("app.memory")

SCHEMA = "chat"
POOL_SIZE = 3
OPEN_TIMEOUT_SECONDS = 5


class Memory:
    """La memoria de corto plazo: el checkpointer de LangGraph sobre un pool que se abre y se cierra con el servidor."""

    def __init__(self, url: str) -> None:
        self._url = url_with_schema(url, SCHEMA)
        self._pool: AsyncConnectionPool[Any] | None = None

    async def open(self) -> AsyncPostgresSaver:
        """Abre el pool (necesita el lazo de eventos, por eso no se crea al construir) y devuelve el checkpointer."""
        pool = AsyncConnectionPool(
            self._url,
            min_size=1,
            max_size=POOL_SIZE,
            kwargs={"autocommit": True, "prepare_threshold": 0, "row_factory": dict_row},
            open=False,
        )
        await pool.open(wait=True, timeout=OPEN_TIMEOUT_SECONDS)
        self._pool = pool
        return AsyncPostgresSaver(pool)  # type: ignore[arg-type]

    async def close(self) -> None:
        if self._pool is not None:
            await self._pool.close()


def build_memory(settings: ServerSettings) -> Memory | None:
    """La memoria de la conversación, o None si falta la base o FAKE_LLM está encendido: el agente no recuerda."""
    if settings.fake_llm:
        return None
    url = settings.app_database_url.get_secret_value()
    if not url:
        logger.warning("Sin memoria de la conversación: falta DATABASE_URL_APP")
        return None
    return Memory(url)
