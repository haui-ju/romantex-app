from langchain_core.tools import BaseTool

from ..behavior import Behavior
from ..catalog import CatalogService
from ..products import ProductService
from ..search import SearchService
from .meters_to_yards import tool_meters_to_yards
from .query_catalog import tool_query_catalog
from .search_fabrics import tool_search_fabrics
from .show_actions import SHOW_ACTIONS, tool_show_actions
from .show_comparison_table import SHOW_COMPARISON_TABLE, tool_show_comparison_table
from .show_product_cards import SHOW_PRODUCT_CARDS, tool_show_product_cards

# Las que no averiguan nada: solo muestran algo al cliente.
INTERFACE_TOOLS = frozenset({SHOW_ACTIONS, SHOW_PRODUCT_CARDS, SHOW_COMPARISON_TABLE})


def _interface_tools(products: ProductService | None) -> list[BaseTool]:
    # Sin base no se le ofrece al modelo lo que no puede mostrar.
    if products is None:
        return []
    return [tool_show_product_cards(products), tool_show_comparison_table(products)]


def build_query_tools(
    behavior: Behavior, catalog: CatalogService | None = None, products: ProductService | None = None
) -> list[BaseTool]:
    """Lo único que el modelo de consulta puede ver y ejecutar. Una tool nueva se suma aquí."""
    tools = [tool_meters_to_yards(), tool_show_actions(behavior.actions), *_interface_tools(products)]
    # Sin configuración de la base no se le ofrece al modelo algo que no puede funcionar.
    if catalog is not None:
        tools.append(tool_query_catalog(catalog, behavior.policy.messages.querying_status))
    return tools


def build_recommendation_tools(
    behavior: Behavior, search: SearchService | None = None, products: ProductService | None = None
) -> list[BaseTool]:
    """Lo que el modelo de recomendación puede pedir: botones, tarjetas, tabla y, si hay búsqueda, las fichas."""
    tools = [tool_show_actions(behavior.actions), *_interface_tools(products)]
    if search is not None:
        tools.append(tool_search_fabrics(search, behavior.policy.messages.searching_status, products))
    return tools
