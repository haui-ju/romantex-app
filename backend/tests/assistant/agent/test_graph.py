import asyncio

import pytest
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig, RunnableLambda

from app.assistant.agent.graph import CLASSIFY_NODE, REPLY_NODES, build_graph
from app.assistant.agent.progress import Progress
from app.assistant.classifier.models import Intent

from ...support.behavior import messages

pytestmark = pytest.mark.anyio


class Scripted:
    """Clasificador sin modelo: devuelve siempre `answer`, o lo lanza si es una excepción."""

    def __init__(self, answer: Intent | Exception) -> None:
        self.answer = answer
        self.seen: list[str] = []

    async def classify(self, message: str) -> Intent:
        self.seen.append(message)
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer


def run(graph, text: str = "hola", mode: str = "updates"):
    return graph.astream({"messages": [HumanMessage(text)]}, stream_mode=mode)


@pytest.mark.parametrize("intent", list(Intent))
async def test_each_intent_takes_only_its_own_path(intent):
    updates = [update async for update in run(build_graph(Scripted(intent), messages()))]
    assert [next(iter(update)) for update in updates] == [CLASSIFY_NODE, REPLY_NODES[intent]]
    assert updates[-1][REPLY_NODES[intent]]["messages"][0].content == f"Respuesta de {intent.value}"


async def test_the_progress_arrives_while_the_model_is_still_classifying():
    received = asyncio.Event()

    class Waiting(Scripted):
        async def classify(self, message: str) -> Intent:
            # Solo termina si el aviso ya llegó a quien lee el flujo; si no, vence el plazo.
            await asyncio.wait_for(received.wait(), timeout=1)
            return await super().classify(message)

    payloads = []
    async for payload in run(build_graph(Waiting(Intent.CONTACT), messages()), mode="custom"):
        payloads.append(payload)
        received.set()
    assert payloads == [Progress(label="Pensando…")]


async def test_a_failed_classification_runs_no_path():
    seen: list[str] = []
    graph = build_graph(Scripted(ValueError("salida inválida")), messages())
    with pytest.raises(ValueError, match="salida inválida"):
        async for update in run(graph):
            seen.extend(update)
    assert seen == []


async def test_each_run_starts_empty():
    classifier = Scripted(Intent.DATA_QUERY)
    graph = build_graph(classifier, messages())
    await graph.ainvoke({"messages": [HumanMessage("primero")]})
    result = await graph.ainvoke({"messages": [HumanMessage("segundo")]})
    assert classifier.seen == ["primero", "segundo"]
    assert "primero" not in [message.content for message in result["messages"]]


async def test_the_profile_version_reaches_the_calls_inside_the_graph():
    seen: list[dict] = []

    class Spy(Scripted):
        async def classify(self, message: str) -> Intent:
            def record(_: str, config: RunnableConfig) -> Intent:
                seen.append(config.get("metadata", {}))
                return Intent.CONTACT

            return await RunnableLambda(record).ainvoke(message)

    await build_graph(Spy(Intent.CONTACT), messages(), profile_version=7).ainvoke({"messages": [HumanMessage("hola")]})
    assert seen[0]["profile_version"] == 7
