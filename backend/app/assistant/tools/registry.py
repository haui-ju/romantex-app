from langchain_core.tools import BaseTool

from ..behavior import Behavior
from ..products import ProductService
from ..search import SearchService
from .actions import build_show_actions
from .catalog import CatalogService, build_query_catalog
from .fabrics import build_search_fabrics
from .interface import build_show_comparison_table, build_show_product_cards
from .units import meters_to_yards


def _interface_tools(products: ProductService | None) -> list[BaseTool]:
    # Sin base no se le ofrece al modelo lo que no puede mostrar.
    if products is None:
        return []
    return [build_show_product_cards(products), build_show_comparison_table(products)]


def build_query_tools(
    behavior: Behavior, catalog: CatalogService | None = None, products: ProductService | None = None
) -> list[BaseTool]:
    """Lo único que el modelo de consulta puede ver y ejecutar. Una tool nueva se suma aquí."""
    tools = [meters_to_yards, build_show_actions(behavior.actions), *_interface_tools(products)]
    # Sin configuración de la base no se le ofrece al modelo algo que no puede funcionar.
    if catalog is not None:
        tools.append(build_query_catalog(catalog, behavior.policy.messages.querying_status))
    return tools


def build_recommendation_tools(
    behavior: Behavior, search: SearchService | None = None, products: ProductService | None = None
) -> list[BaseTool]:
    """Lo que el modelo de recomendación puede pedir: botones, tarjetas, tabla y, si hay búsqueda, las fichas."""
    tools = [build_show_actions(behavior.actions), *_interface_tools(products)]
    if search is not None:
        tools.append(build_search_fabrics(search, behavior.policy.messages.searching_status, products))
    return tools
