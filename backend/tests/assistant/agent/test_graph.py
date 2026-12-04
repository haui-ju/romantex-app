import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessageChunk, BaseMessage, HumanMessage, SystemMessage

from app.assistant.agent.graph import ANSWER_NODE, build_graph
from app.assistant.agent.model import FAKE_REPLY

pytestmark = pytest.mark.anyio

PROMPT = "Prompt de prueba.\n\nReglas:\n- Una regla."


@pytest.fixture()
def graph():
    return build_graph(FakeListChatModel(responses=[FAKE_REPLY]), PROMPT)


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

    graph = build_graph(Spy(responses=["ok"]), PROMPT)
    await graph.ainvoke({"messages": [HumanMessage("primero")]})
    await graph.ainvoke({"messages": [HumanMessage("segundo")]})
    assert "primero" not in " ".join(seen[1])


async def test_the_profile_version_goes_in_the_model_call_metadata():
    seen: list[dict] = []

    class Spy(FakeListChatModel):
        def _generate(self, messages, stop=None, run_manager=None, **kwargs):
            seen.append(dict(run_manager.metadata) if run_manager else {})
            return super()._generate(messages, stop, run_manager, **kwargs)

    await build_graph(Spy(responses=["ok"]), PROMPT, profile_version=7).ainvoke({"messages": [HumanMessage("hola")]})
    assert seen[0]["profile_version"] == 7


async def test_the_model_receives_the_composed_prompt_as_system_message():
    received: list[BaseMessage] = []

    class Spy(FakeListChatModel):
        def _generate(self, messages, *args, **kwargs):
            received.extend(messages)
            return super()._generate(messages, *args, **kwargs)

    await build_graph(Spy(responses=["ok"]), PROMPT).ainvoke({"messages": [HumanMessage("hola")]})
    assert isinstance(received[0], SystemMessage)
    assert received[0].content == PROMPT
