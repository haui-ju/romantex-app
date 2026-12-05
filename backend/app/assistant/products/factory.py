import logging
from functools import partial

from ...common.settings import ServerSettings
from .repository import find_fabric_variants, find_variants
from .service import ProductService

logger = logging.getLogger("app.products")


def build_products(settings: ServerSettings) -> ProductService | None:
    """Las variantes por sku, o None si falta la base: el agente funciona igual, sin tarjetas ni tabla."""
    if settings.fake_llm:
        return None
    database_url = settings.app_database_url.get_secret_value()
    if not database_url:
        logger.warning("Sin tarjetas ni tabla: falta DATABASE_URL_APP")
        return None
    return ProductService(partial(find_variants, database_url), partial(find_fabric_variants, database_url))
