import logging
from functools import partial

from ...common.settings import ServerSettings
from .repository import fabric_of, variants_on_sale
from .service import CatalogReader

logger = logging.getLogger("app.products")


def build_catalog_reader(settings: ServerSettings) -> CatalogReader | None:
    """La lectura del catálogo, o None si falta la base. No usa modelos: funciona también con FAKE_LLM."""
    database_url = settings.app_database_url.get_secret_value()
    if not database_url:
        logger.warning("Sin catálogo: falta DATABASE_URL_APP")
        return None
    return CatalogReader(partial(variants_on_sale, database_url), partial(fabric_of, database_url))
