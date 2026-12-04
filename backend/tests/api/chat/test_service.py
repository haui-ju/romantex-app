import json
import logging

import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from app.api.chat.service import ChatService
from app.api.contract.events import DONE
from app.assistant.agent.graph import build_graph
from app.assistant.agent.model import FAKE_REPLY

pytestmark = pytest.mark.anyio

POLICY_ERROR = "Texto-de-error-de-la-politica"
PROMPT = "Eres un asistente."


class BrokenModel(FakeListChatModel):
    """Emite un trozo y luego falla, como un corte de OpenAI a mitad de respuesta."""

    async def _astream(self, *args, **kwargs):
        async for chunk in super()._astream(*args, **kwargs):
            yield chunk
            raise RuntimeError("detalle-interno-del-proveedor")


class FailingModel(FakeListChatModel):
    """Falla antes de emitir el primer trozo."""

    async def _astream(self, *args, **kwargs):
        raise RuntimeError("detalle-interno-del-proveedor")
        yield  # pragma: no cover  (hace de esto un generador asíncrono)


async def _collect(service: ChatService) -> list[str]:
    return [event async for event in service.stream_events("hola")]


def _decode(events: list[str]) -> list[dict]:
    """Los eventos JSON, sin el [DONE] final."""
    assert events[-1] == DONE
    return [json.loads(event.removeprefix("data: ")) for event in events[:-1]]


def _service(model: FakeListChatModel) -> ChatService:
    return ChatService(build_graph(model, PROMPT), POLICY_ERROR)


async def test_streams_the_full_event_sequence_then_done():
    decoded = _decode(await _collect(_service(FakeListChatModel(responses=[FAKE_REPLY]))))
    types = [event["type"] for event in decoded]
    deltas = types.count("text-delta")
    assert types == ["start", "start-step", "text-start", *["text-delta"] * deltas, "text-end", "finish-step", "finish"]
    assert deltas >= 1
    assert "".join(event["delta"] for event in decoded if event["type"] == "text-delta") == FAKE_REPLY
    assert decoded[0]["messageId"].startswith("msg_")
    assert decoded[-1]["finishReason"] == "stop"


async def test_text_events_share_one_id():
    decoded = _decode(await _collect(_service(FakeListChatModel(responses=[FAKE_REPLY]))))
    ids = {event["id"] for event in decoded if event["type"].startswith("text-")}
    assert len(ids) == 1


async def test_model_failure_midway_closes_the_text_and_reports_the_error(caplog):
    with caplog.at_level(logging.ERROR, logger="app"):
        events = await _collect(_service(BrokenModel(responses=[FAKE_REPLY])))
    decoded = _decode(events)
    types = [event["type"] for event in decoded]
    assert types[-4:] == ["text-end", "error", "finish-step", "finish"]
    error = next(event for event in decoded if event["type"] == "error")
    assert error == {"type": "error", "errorText": POLICY_ERROR}  # el texto viene de la política, no del código
    assert decoded[-1]["finishReason"] == "error"
    assert all("detalle-interno" not in event for event in events)
    assert "detalle-interno" in caplog.text  # el detalle sí queda en el log


async def test_model_failure_before_any_text_never_opens_a_text_part():
    types = [event["type"] for event in _decode(await _collect(_service(FailingModel(responses=["x"]))))]
    assert types == ["start", "start-step", "error", "finish-step", "finish"]
