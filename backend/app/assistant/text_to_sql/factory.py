import logging
from functools import partial

from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from ...common.settings import ServerSettings
from ..behavior.models import Behavior
from ..sql.executor import execute
from .dictionary import fetch_context
from .generator import SqlGenerator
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
    # El mismo modelo de embeddings con el que se cargó el diccionario. Sin check_embedding_ctx_length se evita
    # que la librería descargue un tokenizador para preguntas que son cortas.
    embeddings = OpenAIEmbeddings(
        model=settings.embedding_model, api_key=settings.openai_api_key, check_embedding_ctx_length=False
    )
    model = ChatOpenAI(model=settings.sql_model, api_key=settings.openai_api_key)
    return CatalogService(
        embed=embeddings.aembed_query,
        load_context=partial(fetch_context, required["DATABASE_URL_APP"]),
        generator=SqlGenerator(model, behavior.sql_prompt),
        run=partial(execute, database_url=required["DATABASE_URL_SQL_LECTOR"]),
    )
