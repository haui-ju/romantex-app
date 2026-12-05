from langchain_core.tools import tool
from pydantic import BaseModel, Field

METERS_PER_YARD = 0.9144


class MetersInput(BaseModel):
    """Argumentos que el modelo debe dar; se validan antes de ejecutar la tool."""

    meters: float = Field(gt=0, le=100_000, description="Cantidad de metros de tela")


# La descripción (el docstring) es lo que el modelo lee para decidir cuándo usarla.
@tool(args_schema=MetersInput)
def meters_to_yards(meters: float) -> float:
    """Convierte metros de tela a yardas. Úsala siempre que el cliente pida pasar metros a yardas."""
    return round(meters / METERS_PER_YARD, 2)
