import logging
from functools import partial

from ...common.settings import ServerSettings
from ..cache import TtlCache
from ..llm import build_embeddings
from .models import FabricMatch
from .repository import find_fabrics
from .service import SearchService

logger = logging.getLogger("app.search")

# Lo que imprime el comando cuando build_search devuelve None.
NOT_CONFIGURED = (
    "La búsqueda no está configurada: define OPENAI_API_KEY, EMBEDDING_MODEL y DATABASE_URL_APP en backend/.env "
    "(con FAKE_LLM=true no hay búsqueda)."
)


def build_search(settings: ServerSettings, cache: TtlCache[list[FabricMatch]] | None = None) -> SearchService | None:
    """La búsqueda híbrida, o None si falta configuración. Con `cache` guarda los resultados."""
    if settings.fake_llm:
        return None
    database_url = settings.app_database_url.get_secret_value()
    required = {
        "OPENAI_API_KEY": settings.openai_api_key.get_secret_value(),
        "EMBEDDING_MODEL": settings.embedding_model,
        "DATABASE_URL_APP": database_url,
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        logger.warning("Sin búsqueda en las fichas: falta %s", ", ".join(missing))
        return None
    return SearchService(build_embeddings(settings).aembed_query, partial(find_fabrics, database_url), cache)
