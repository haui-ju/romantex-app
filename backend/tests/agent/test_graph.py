import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessageChunk, HumanMessage

from app.agent.graph import ANSWER_NODE, build_graph
from app.agent.model import FAKE_REPLY

pytestmark = pytest.mark.anyio


@pytest.fixture()
def graph():
    return build_graph(FakeListChatModel(responses=[FAKE_REPLY]))


async def test_answers_with_the_model_text(graph):
    result = await graph.ainvoke({"messages": [HumanMessage("hola")]})
    assert result["messages"][-1].content == FAKE_REPLY


async def test_streams_the_answer_in_chunks(graph):
    chunks = [
        chunk.text
        async for chunk, meta in graph.astream({"messages": [HumanMessage("hola")]}, stream_mode="messages")
        if meta["langgraph_node"] == ANSWER_NODE and isinstance(chunk, AIMessageChunk)
    ]
    assert len(chunks) > 1
    assert "".join(chunks) == FAKE_REPLY


async def test_each_run_starts_empty():
    seen: list[list[str]] = []

    class Spy(FakeListChatModel):
        def _generate(self, messages, *args, **kwargs):
            seen.append([str(message.content) for message in messages])
            return super()._generate(messages, *args, **kwargs)

    graph = build_graph(Spy(responses=["ok"]))
    await graph.ainvoke({"messages": [HumanMessage("primero")]})
    await graph.ainvoke({"messages": [HumanMessage("segundo")]})
    assert "primero" not in " ".join(seen[1])
