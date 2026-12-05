from langchain_core.tools import BaseTool

from .units import meters_to_yards

# Lo único que el modelo puede ver y ejecutar. Una tool nueva se suma aquí.
TOOLS: list[BaseTool] = [meters_to_yards]
