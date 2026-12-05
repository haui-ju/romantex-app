from collections.abc import Sequence

import pytest
from langchain_core.embeddings import Embeddings
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig

from app.assistant.agent.graph import build_graph
from app.assistant.intent import Intent
from app.assistant.memory import Memory
from app.loader.maintenance.checkpointer import setup

from ...support import database_env
from ...support.behavior import behavior
from ...support.fakes import fake_vector
from ...support.tool_model import model, says

pytestmark = [pytest.mark.integration, pytest.mark.anyio]

THREAD: RunnableConfig = {"configurable": {"thread_id": "1"}}


class DataQuery:
    async def classify(self, message: str, history: Sequence[str] = ()) -> Intent:
        return Intent.DATA_QUERY


async def test_the_conversation_survives_a_restart_with_the_app_user(loader_settings, server):
    setup.create_tables(loader_settings)
    url = server.url("app", database_env.TEST_DATABASE)

    first = Memory(url)
    graph = build_graph(
        DataQuery(), model(says("Hay dos telas")), behavior(), checkpointer=(await first.open()).checkpointer
    )
    await graph.ainvoke({"messages": [HumanMessage("Telas para sofá")]}, THREAD)
    await first.close()

    # Otro arranque del servidor: el estado viene de la base, no de la memoria del proceso.
    second = Memory(url)
    answer_model = model(says("Comparadas"))
    graph = build_graph(DataQuery(), answer_model, behavior(), checkpointer=(await second.open()).checkpointer)
    await graph.ainvoke({"messages": [HumanMessage("Compáralas")]}, THREAD)
    await second.close()
    seen = [message.content for message in answer_model.seen[0]]
    assert "Telas para sofá" in seen and "Hay dos telas" in seen


class FakeEmbeddings(Embeddings):
    """Vectores sin red, del mismo tamaño que los reales."""

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [fake_vector(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return fake_vector(text)


async def test_the_preferences_survive_a_restart_in_the_real_store_with_the_app_user(loader_settings, server):
    setup.create_tables(loader_settings)
    url = server.url("app", database_env.TEST_DATABASE)

    first = Memory(url, FakeEmbeddings())
    store = (await first.open()).preferences
    assert store is not None
    await store.save(["Tiene gatos", "Prefiere tonos claros"])
    await first.close()

    second = Memory(url, FakeEmbeddings())
    store = (await second.open()).preferences
    assert store is not None
    assert await store.load("sofá") == ["Tiene gatos", "Prefiere tonos claros"]
    await second.close()
