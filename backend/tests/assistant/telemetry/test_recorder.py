import pytest
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from app.assistant.telemetry import RunRecorder, UsageCallback

pytestmark = pytest.mark.anyio


def reply(text: str, model: str, input_tokens: int, output_tokens: int) -> AIMessage:
    return AIMessage(
        content=text,
        response_metadata={"model_name": model},
        usage_metadata={
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
        },
    )


async def ask(recorder: RunRecorder, *replies: AIMessage, node: str = "consulta") -> None:
    model = GenericFakeChatModel(messages=iter(replies))
    config = {"callbacks": [UsageCallback(recorder)], "metadata": {"langgraph_node": node}}
    for _ in replies:
        await model.ainvoke("hola", config)  # type: ignore[arg-type]


async def test_the_tokens_of_every_call_are_added_per_model():
    recorder = RunRecorder()
    await ask(recorder, reply("a", "luna", 100, 10), reply("b", "luna", 50, 5), reply("c", "otro", 7, 3))
    assert (recorder.usage["luna"].input, recorder.usage["luna"].output) == (150, 15)
    assert (recorder.usage["otro"].input, recorder.usage["otro"].output) == (7, 3)


async def test_it_remembers_which_model_spoke_in_each_node():
    recorder = RunRecorder()
    await ask(recorder, reply("a", "luna", 1, 1), node="consulta")
    await ask(recorder, reply("b", "sol", 1, 1), node="recomendacion")
    assert recorder.model_by_node == {"consulta": "luna", "recomendacion": "sol"}


async def test_a_call_without_usage_adds_nothing():
    recorder = RunRecorder()
    await ask(recorder, AIMessage(content="sin tokens", response_metadata={"model_name": "luna"}))
    assert recorder.usage == {}


def test_the_last_query_is_the_one_that_explains_the_answer():
    recorder = RunRecorder()
    assert recorder.last_query is None
    recorder.add_query("SELECT 1", ok=False, retries=2)
    recorder.add_query("SELECT 2", ok=True, retries=0)
    assert recorder.last_query is not None and recorder.last_query.sql == "SELECT 2"
