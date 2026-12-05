from langchain_core.tools import BaseTool

from ..behavior.models import Behavior
from .actions import build_show_actions
from .units import meters_to_yards


def build_tools(behavior: Behavior) -> list[BaseTool]:
    """Lo único que el modelo puede ver y ejecutar. Una tool nueva se suma aquí."""
    return [meters_to_yards, build_show_actions(behavior.actions)]
