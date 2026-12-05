import logging

from langchain_core.tools import BaseTool, StructuredTool
from pydantic import BaseModel, Field

from ..catalog import CatalogService, CatalogUnavailable
from .base import announce, guarded

logger = logging.getLogger("app.tools")

QUERY_CATALOG = "query_catalog"
MAX_ROWS_FOR_MODEL = 30
# Textos para el modelo, no para el cliente: él los explica con sus palabras.
NO_ROWS = "La consulta no devolvió ninguna fila: no hay telas que cumplan eso."
GAVE_UP = "No se pudo consultar el catálogo con esa pregunta. No inventes datos."
UNAVAILABLE = "El catálogo no está disponible en este momento. No inventes datos."


class QueryCatalogInput(BaseModel):
    question: str = Field(
        min_length=1, max_length=500, description="La pregunta completa sobre el catálogo, en lenguaje natural"
    )


def tool_query_catalog(service: CatalogService, status_label: str) -> BaseTool:
    """La tool de texto a SQL: el modelo que redacta pregunta; el SQL lo escribe otro modelo."""

    @guarded(CatalogUnavailable, UNAVAILABLE, logger, "catálogo")
    async def query_catalog(question: str) -> str:
        announce(status_label)
        answer = await service.ask(question)
        if answer.result is None:
            return GAVE_UP
        return answer.result.to_text(MAX_ROWS_FOR_MODEL) if answer.result.rows else NO_ROWS

    return StructuredTool.from_function(
        coroutine=query_catalog,
        name=QUERY_CATALOG,
        description=(
            "Consulta el catálogo real de telas: qué telas y colores hay, precios, existencias, composición, "
            "usos y características. Úsala siempre antes de afirmar un dato del catálogo."
        ),
        args_schema=QueryCatalogInput,
    )
