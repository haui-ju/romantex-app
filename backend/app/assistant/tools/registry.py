from langchain_core.tools import BaseTool

from ..behavior import Behavior
from ..search import SearchService
from .actions import build_show_actions
from .catalog import CatalogService, build_query_catalog
from .fabrics import build_search_fabrics
from .units import meters_to_yards


def build_query_tools(behavior: Behavior, catalog: CatalogService | None = None) -> list[BaseTool]:
    """Lo único que el modelo de consulta puede ver y ejecutar. Una tool nueva se suma aquí."""
    tools = [meters_to_yards, build_show_actions(behavior.actions)]
    # Sin configuración de la base no se le ofrece al modelo algo que no puede funcionar.
    if catalog is not None:
        tools.append(build_query_catalog(catalog, behavior.policy.messages.querying_status))
    return tools


def build_recommendation_tools(behavior: Behavior, search: SearchService | None = None) -> list[BaseTool]:
    """Lo que el modelo de recomendación puede pedir: botones y, si hay búsqueda, las fichas."""
    tools = [build_show_actions(behavior.actions)]
    if search is not None:
        tools.append(build_search_fabrics(search, behavior.policy.messages.searching_status))
    return tools
