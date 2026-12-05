"""Lo que deja la conversación usable pase lo que pase, y la consulta apoyada en datos."""

import asyncio

import pytest
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.api.chat.service import ChatService
from app.assistant.agent.graph import build_graph
from app.assistant.agent.nodes.history import well_formed
from app.assistant.intent import Intent

from ...assistant.catalog.fakes import service as catalog_service
from ...support.behavior import behavior, messages
from ...support.tool_model import model, says

pytestmark = pytest.mark.anyio


class DataQuery:
    async def classify(self, message: str, history=()) -> Intent:
        return Intent.DATA_QUERY


def asked(*ids: str) -> AIMessage:
    return AIMessage("", tool_calls=[{"name": "meters_to_yards", "args": {"meters": 1}, "id": i} for i in ids])


def result(call: str) -> ToolMessage:
    return ToolMessage("1.09", tool_call_id=call)


def test_requests_without_all_their_results_and_loose_results_are_dropped():
    complete = [HumanMessage("a"), asked("1"), result("1"), AIMessage("ok")]
    assert well_formed(complete) == complete
    cut = [HumanMessage("b"), asked("2", "3"), result("2"), HumanMessage("c"), result("3"), asked("4")]
    assert [m.type for m in well_formed(cut)] == ["human", "human"]


async def test_a_conversation_left_halfway_still_answers():
    answer_model = model(says("Sigo"))
    graph = build_graph(DataQuery(), answer_model, behavior())
    state = await graph.ainvoke({"messages": [HumanMessage("antes"), asked("1"), HumanMessage("¿y ahora?")]})
    assert state["messages"][-1].content == "Sigo"
    assert not [m for m in answer_model.seen[0] if getattr(m, "tool_calls", None)]


async def test_the_first_call_of_a_query_must_look_something_up():
    answer_model = model(says("x"))
    graph = build_graph(DataQuery(), answer_model, behavior(), catalog_service()[0])
    await graph.ainvoke({"messages": [HumanMessage("¿qué telas hay?")]})
    forced = answer_model.choices.index("required")
    assert answer_model.offered[forced] == ["meters_to_yards", "query_catalog"]


async def test_two_messages_at_once_are_answered_one_after_the_other():
    running, overlaps = [], []

    class Slow(DataQuery):
        async def classify(self, message: str, history=()) -> Intent:
            overlaps.append(bool(running))
            running.append(message)
            await asyncio.sleep(0.05)
            running.remove(message)
            return Intent.DATA_QUERY

    turn = asyncio.Lock()
    graph = build_graph(Slow(), model(says("Hola")), behavior())

    async def send(text: str) -> list[str]:
        chat = ChatService(graph, messages().model_error, turn=turn)
        return [event async for event in chat.stream_events(text)]

    await asyncio.gather(send("uno"), send("dos"))
    assert overlaps == [False, False]
