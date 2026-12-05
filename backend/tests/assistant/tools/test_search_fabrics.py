from collections.abc import Sequence

import pytest
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from app.assistant.agent.graph import build_graph
from app.assistant.intent import Intent
from app.assistant.progress import Progress
from app.assistant.search import FabricMatch, SearchFilters, SearchService, SearchUnavailable, Section
from app.assistant.tools.search_fabrics import MAX_FABRICS, NO_FABRICS, UNAVAILABLE

from ...support.behavior import behavior
from ...support.tool_model import asks, model, says

pytestmark = pytest.mark.anyio


def match(name: str, sections: int = 3) -> FabricMatch:
    return FabricMatch(
        fabric_id=1, name=name, score=0.03, meaning_rank=1, word_rank=None,
        sections=[Section(name=f"sección{n}", content=f"Texto {n} de {name}.") for n in range(sections)],
    )  # fmt: skip


def search_service(outcome: list[FabricMatch] | Exception, calls: list | None = None) -> SearchService:
    async def embed(text: str) -> list[float]:
        return [0.0]

    async def find(embedding, query, filters, limit):
        if calls is not None:
            calls.append((query, filters, limit))
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    return SearchService(embed, find)


class AlwaysRecommend:
    async def classify(self, message: str, history: Sequence[str] = ()) -> Intent:
        return Intent.RECOMMENDATION


async def recommend(service: SearchService | None, answer_model, text: str = "tela para sofá"):
    """Corre el camino de recomendación; devuelve los mensajes finales y los avisos de avance."""
    graph = build_graph(AlwaysRecommend(), answer_model, behavior(), search=service)
    notices: list = []
    values: dict = {}
    async for mode, payload in graph.astream({"messages": [HumanMessage(text)]}, stream_mode=["custom", "values"]):
        if mode == "custom":
            notices.append(payload)
        else:
            values = payload  # type: ignore[assignment]
    return values["messages"], notices


def tool_result(messages: list) -> ToolMessage:
    (result,) = [message for message in messages if isinstance(message, ToolMessage)]
    return result


async def test_the_fabrics_reach_the_model_with_their_first_sections_and_the_search_is_announced():
    calls: list = []
    answer_model = model(asks("search_fabrics", need="tela para sofá"), says("Te sugiero Lino."))
    messages, notices = await recommend(search_service([match("Lino"), match("Drill")], calls), answer_model)
    content = str(tool_result(messages).content)
    assert content.startswith("1. Lino\n  sección0: Texto 0 de Lino.\n  sección1: Texto 1 de Lino.\n2. Drill")
    assert "sección2" not in content
    assert calls == [("tela para sofá", SearchFilters(), MAX_FABRICS)]
    assert notices == [Progress(label="Pensando…"), Progress(label="Buscando…")]
    assert messages[-1].content == "Te sugiero Lino."


async def test_the_filters_asked_by_the_model_reach_the_search():
    calls: list = []
    answer_model = model(asks("search_fabrics", need="sofá", pet_friendly=True, max_price=30), says("Listo"))
    await recommend(search_service([match("Lino")], calls), answer_model)
    assert calls[0][1] == SearchFilters(pet_friendly=True, max_price=30)


@pytest.mark.parametrize(("outcome", "expected"), [([], NO_FABRICS), (SearchUnavailable("sin base"), UNAVAILABLE)])
async def test_an_empty_or_failed_search_tells_the_model_not_to_invent(outcome, expected):
    answer_model = model(asks("search_fabrics", need="sofá"), says("No hay."))
    messages, _ = await recommend(search_service(outcome), answer_model)
    assert tool_result(messages).content == expected
    assert messages[-1].content == "No hay."


async def test_an_invalid_price_is_an_error_for_the_model_not_a_search():
    calls: list = []
    answer_model = model(asks("search_fabrics", need="sofá", max_price=-1), says("Perdón."))
    messages, _ = await recommend(search_service([match("Lino")], calls), answer_model)
    assert tool_result(messages).status == "error" and calls == []


async def test_recommendation_has_its_own_prompt_and_tools_apart_from_the_query_path():
    answer_model = model(says("Hola"))
    await recommend(search_service([]), answer_model)
    system = answer_model.seen[0][0]
    assert isinstance(system, SystemMessage) and system.content == "Recomiendas telas."
    assert answer_model.offered[-1] == ["show_actions", "search_fabrics"]


async def test_without_a_search_the_model_is_not_offered_it():
    answer_model = model(says("Ahora no puedo."))
    await recommend(None, answer_model)
    assert answer_model.offered[-1] == ["show_actions"]


async def test_the_skus_of_each_fabric_are_listed_for_the_model_when_variants_are_available():
    from ...support.products import service as products_service
    from ...support.products import variant

    products = products_service(variant("LIN-ROJO", color="Rojo", price=12.5), variant("LIN-AZUL", color="Azul"))
    graph = build_graph(
        AlwaysRecommend(), model(asks("search_fabrics", need="x"), says("Listo")), behavior(),
        search=search_service([match("Lino")]), products=products,
    )  # fmt: skip
    result = await graph.ainvoke({"messages": [HumanMessage("x")]})
    (message,) = [m for m in result["messages"] if isinstance(m, ToolMessage)]
    assert "variantes: LIN-ROJO (Rojo, S/ 12.50); LIN-AZUL (Azul, S/ 10.00)" in str(message.content)
