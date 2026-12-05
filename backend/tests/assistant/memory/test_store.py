"""Memoria de largo plazo: el Store de preferencias y los pasos del grafo que lo leen y escriben."""

import logging

import pytest
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from app.assistant.agent.graph import RECALL_NODE, build_graph
from app.assistant.intent import Intent
from app.assistant.memory import MAX_PREFERENCES, PreferenceStore, merge_preferences

from ...support.behavior import behavior
from ...support.tool_model import asks, model, says

pytestmark = pytest.mark.anyio


class Fixed:
    def __init__(self, intent: Intent) -> None:
        self.intent = intent

    async def classify(self, message: str, history=()) -> Intent:
        return self.intent


class Learning:
    def __init__(self, *found: str) -> None:
        self.found = list(found)

    async def update(self, saved: list[str], message: str) -> list[str]:
        return merge_preferences(saved, self.found)


class Counting(PreferenceStore):
    def __init__(self, fail: str = "") -> None:
        super().__init__(InMemoryStore())
        self.fail, self.queries = fail, []

    async def load(self, query: str) -> list[str]:
        self.queries.append(query)
        if self.fail == "load":
            raise ConnectionError("clave-secreta")
        return await super().load(query)

    async def save(self, preferences: list[str]) -> None:
        if self.fail == "save":
            raise ConnectionError("clave-secreta")
        await super().save(preferences)


def graph(store, answer_model, learner=None, intent=Intent.DATA_QUERY):
    return build_graph(
        Fixed(intent), answer_model, behavior(), preferences=learner, store=store, checkpointer=InMemorySaver()
    )


async def say(compiled, text: str, thread: str = "1") -> dict:
    return await compiled.ainvoke({"messages": [HumanMessage(text)]}, {"configurable": {"thread_id": thread}})


async def test_the_same_phrase_is_saved_once_and_the_oldest_leave_when_full():
    store = PreferenceStore(InMemoryStore())
    await store.save(["Tiene gatos"])
    await store.save(["tiene GATOS"])
    assert await store.load("x") == ["tiene GATOS"]
    newer = [f"gusto {number}" for number in range(MAX_PREFERENCES)]
    await store.save(newer)
    assert await store.load("x") == newer


async def test_a_preference_returns_in_another_conversation_as_data():
    store = PreferenceStore(InMemoryStore())
    answer_model = model(says("Uno"), says("Dos"))
    compiled = graph(store, answer_model, Learning("Tiene gatos"))
    await say(compiled, "tengo gatos", thread="a")
    await say(compiled, "¿qué tela?", thread="b")
    system, data, human = answer_model.seen[-1]
    assert "Tiene gatos" in data.content and "Tiene gatos" not in system.content and human.content == "¿qué tela?"


@pytest.mark.parametrize("intent", [Intent.DATA_QUERY, Intent.RECOMMENDATION])
async def test_the_store_is_read_once_even_with_tool_rounds(intent):
    store = Counting()
    request = asks("show_actions", actions=[{"id": "hello"}])
    await say(graph(store, model(request, says("Listo")), intent=intent), "hola")
    assert store.queries == ["hola"]


@pytest.mark.parametrize("intent", [Intent.CONTACT, Intent.OFF_TOPIC])
async def test_the_other_paths_do_not_read_it(intent):
    store = Counting()
    compiled = graph(store, model(says("x")), intent=intent)
    await say(compiled, "hola")
    assert store.queries == [] and RECALL_NODE in compiled.get_graph().nodes


@pytest.mark.parametrize("fail", ["load", "save"])
async def test_a_failing_store_never_breaks_the_answer_nor_logs_its_detail(fail, caplog):
    compiled = graph(Counting(fail), model(says("Hola")), Learning("Tiene gatos"))
    with caplog.at_level(logging.WARNING, logger="app.agent"):
        result = await say(compiled, "hola")
    assert result["messages"][-1].content == "Hola"
    assert "ConnectionError" in caplog.text and "clave-secreta" not in caplog.text
