from langchain_core.tools import BaseTool

from ..behavior.models import Behavior
from ..text_to_sql.service import CatalogService
from .actions import build_show_actions
from .catalog import build_query_catalog
from .units import meters_to_yards


def build_tools(behavior: Behavior, catalog: CatalogService | None = None) -> list[BaseTool]:
    """Lo único que el modelo puede ver y ejecutar. Una tool nueva se suma aquí."""
    tools = [meters_to_yards, build_show_actions(behavior.actions)]
    # Sin configuración de la base no se le ofrece al modelo algo que no puede funcionar.
    if catalog is not None:
        tools.append(build_query_catalog(catalog, behavior.policy.messages.querying_status))
    return tools
