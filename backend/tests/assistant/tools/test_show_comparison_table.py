from collections.abc import Sequence

import pytest
from langchain_core.messages import HumanMessage, ToolMessage

from app.assistant.agent.graph import build_graph
from app.assistant.intent import Intent
from app.assistant.products import Comparison

from ...support.behavior import behavior
from ...support.products import service, variant
from ...support.tool_model import asks, model, says

pytestmark = pytest.mark.anyio


class Always:
    def __init__(self, intent: Intent) -> None:
        self.intent = intent

    async def classify(self, message: str, history: Sequence[str] = ()) -> Intent:
        return self.intent


async def run(answer_model, products, intent: Intent = Intent.DATA_QUERY) -> ToolMessage:
    graph = build_graph(Always(intent), answer_model, behavior(), products=products)
    result = await graph.ainvoke({"messages": [HumanMessage("muéstrame")]})
    (message,) = [m for m in result["messages"] if isinstance(m, ToolMessage)]
    return message


PRODUCTS = service(variant("A", "Lino", "Rojo"), variant("B", "Drill", "Azul"))


async def test_the_table_has_one_column_per_variant():
    message = await run(model(asks("show_comparison_table", skus=["A", "B"]), says("Listo")), PRODUCTS)
    assert isinstance(message.artifact, Comparison) and len(message.artifact.columns) == 2


async def test_without_two_valid_variants_there_is_no_table():
    message = await run(model(asks("show_comparison_table", skus=["A", "FALSO"]), says("No pude.")), PRODUCTS)
    assert message.artifact is None and "hacen falta al menos 2" in message.content


@pytest.mark.parametrize("skus", [["A"], ["A", "B", "A", "B", "A"]])
async def test_the_number_compared_is_limited_to_2_to_4(skus):
    message = await run(model(asks("show_comparison_table", skus=skus), says("Perdón.")), PRODUCTS)
    assert message.status == "error"
