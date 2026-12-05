import logging
from functools import partial

from langchain_openai import ChatOpenAI

from ...common.settings import ServerSettings
from ..behavior import Behavior
from ..cache import TtlCache
from ..llm import build_embeddings, openai_options
from ..sql import execute
from .dictionary import fetch_context
from .generator import SqlGenerator
from .models import CatalogAnswer
from .service import CatalogService

logger = logging.getLogger("app.catalog")

# Lo que imprimen los comandos cuando build_catalog devuelve None.
NOT_CONFIGURED = (
    "La consulta del catálogo no está configurada: define OPENAI_API_KEY, SQL_MODEL, EMBEDDING_MODEL, "
    "DATABASE_URL_APP y DATABASE_URL_SQL_LECTOR en backend/.env (con FAKE_LLM=true no hay consulta)."
)


def build_catalog(settings: ServerSettings, behavior: Behavior) -> CatalogService | None:
    """La consulta del catálogo, o None si falta configuración: el agente funciona igual, sin consultar."""
    if settings.fake_llm:
        # Necesita embeddings y un modelo reales.
        return None
    required = {
        "OPENAI_API_KEY": settings.openai_api_key.get_secret_value(),
        "SQL_MODEL": settings.sql_model,
        "EMBEDDING_MODEL": settings.embedding_model,
        "DATABASE_URL_APP": settings.app_database_url.get_secret_value(),
        "DATABASE_URL_SQL_LECTOR": settings.sql_reader_database_url.get_secret_value(),
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        logger.warning("Sin consulta del catálogo: falta %s", ", ".join(missing))
        return None
    embeddings = build_embeddings(settings)
    model = ChatOpenAI(model=settings.sql_model, **openai_options(settings))
    return CatalogService(
        embed=embeddings.aembed_query,
        load_context=partial(fetch_context, required["DATABASE_URL_APP"]),
        generator=SqlGenerator(model, behavior.sql_prompt),
        run=partial(execute, database_url=required["DATABASE_URL_SQL_LECTOR"]),
        cache=TtlCache[CatalogAnswer](behavior.policy.cache.ttl_seconds, behavior.policy.cache.max_entries),
    )
