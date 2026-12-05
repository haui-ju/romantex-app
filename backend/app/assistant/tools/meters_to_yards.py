from langchain_core.tools import BaseTool, StructuredTool
from pydantic import BaseModel, Field

METERS_PER_YARD = 0.9144


class MetersInput(BaseModel):
    """Argumentos que el modelo debe dar; se validan antes de ejecutar la tool."""

    meters: float = Field(gt=0, le=100_000, description="Cantidad de metros de tela")


def _meters_to_yards(meters: float) -> float:
    return round(meters / METERS_PER_YARD, 2)


def tool_meters_to_yards() -> BaseTool:
    """La tool de conversión: el modelo la pide en lugar de calcular de memoria."""
    return StructuredTool.from_function(
        _meters_to_yards,
        name="meters_to_yards",
        description="Convierte metros de tela a yardas. Úsala siempre que el cliente pida pasar metros a yardas.",
        args_schema=MetersInput,
    )
