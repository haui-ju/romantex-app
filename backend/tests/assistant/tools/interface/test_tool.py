import pytest
from langchain_core.messages import HumanMessage, ToolMessage

from app.assistant.agent.graph import build_graph
from app.assistant.intent import Intent
from app.assistant.products import Comparison, ProductsUnavailable
from app.assistant.tools.interface.tool import UNAVAILABLE

from ....support.behavior import behavior
from ....support.tool_model import asks, model, says
from ...products.test_service_and_repository import service, variant

pytestmark = pytest.mark.anyio


class Always:
    def __init__(self, intent: Intent) -> None:
        self.intent = intent

    async def classify(self, message: str) -> Intent:
        return self.intent


async def run(answer_model, products, intent: Intent = Intent.DATA_QUERY) -> ToolMessage:
    graph = build_graph(Always(intent), answer_model, behavior(), products=products)
    result = await graph.ainvoke({"messages": [HumanMessage("muéstrame")]})
    (message,) = [m for m in result["messages"] if isinstance(m, ToolMessage)]
    return message


PRODUCTS = service(variant("A", "Lino", "Rojo"), variant("B", "Drill", "Azul"))


async def test_cards_come_from_the_database_and_the_model_learns_what_was_discarded():
    message = await run(model(asks("show_product_cards", skus=["A", "FALSO"]), says("Listo")), PRODUCTS)
    assert [card.sku for card in message.artifact] == ["A"]
    assert message.content == "Tarjetas mostradas: A. Descartados por no existir o no estar a la venta: FALSO."


async def test_nothing_valid_shows_no_card():
    message = await run(model(asks("show_product_cards", skus=["FALSO"]), says("No hay.")), PRODUCTS)
    assert message.artifact == [] and message.content.startswith("Tarjetas mostradas: ninguna.")


@pytest.mark.parametrize("skus", [[], ["A"] * 7])
async def test_the_number_of_cards_is_limited_to_1_to_6(skus):
    message = await run(model(asks("show_product_cards", skus=skus), says("Perdón.")), PRODUCTS)
    assert message.status == "error"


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


async def test_a_database_failure_tells_the_model_to_answer_with_text():
    async def broken(skus):
        raise ProductsUnavailable("sin base")

    async def broken_fabrics(ids):
        raise ProductsUnavailable("sin base")

    from app.assistant.products import ProductService

    message = await run(
        model(asks("show_product_cards", skus=["A"]), says("Sin tarjetas.")), ProductService(broken, broken_fabrics)
    )
    assert message.content == UNAVAILABLE and message.artifact == []


@pytest.mark.parametrize("intent", [Intent.DATA_QUERY, Intent.RECOMMENDATION])
async def test_both_paths_with_a_model_are_offered_the_interface_tools(intent):
    answer_model = model(says("Hola"))
    graph = build_graph(Always(intent), answer_model, behavior(), products=PRODUCTS)
    await graph.ainvoke({"messages": [HumanMessage("hola")]})
    for offered in answer_model.offered:
        assert {"show_product_cards", "show_comparison_table"} <= set(offered)


async def test_without_the_service_the_interface_tools_are_not_offered():
    answer_model = model(says("Hola"))
    await build_graph(Always(Intent.DATA_QUERY), answer_model, behavior()).ainvoke({"messages": [HumanMessage("hola")]})
    assert all("show_product_cards" not in offered for offered in answer_model.offered)
