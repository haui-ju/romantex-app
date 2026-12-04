import json
import logging

import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from app.agent.graph import build_graph
from app.agent.model import FAKE_REPLY
from app.chat.service import ChatService
from app.chat.sse import DONE

pytestmark = pytest.mark.anyio


class BrokenModel(FakeListChatModel):
    """Emite un trozo y luego falla, como un corte de OpenAI a mitad de respuesta."""

    async def _astream(self, *args, **kwargs):
        async for chunk in super()._astream(*args, **kwargs):
            yield chunk
            raise RuntimeError("detalle-interno-del-proveedor")


async def _collect(service: ChatService) -> list[str]:
    return [event async for event in service.stream_events("hola")]


async def test_streams_text_events_then_done():
    events = await _collect(ChatService(build_graph(FakeListChatModel(responses=[FAKE_REPLY]))))
    assert events[-1] == DONE
    assert "".join(json.loads(e.removeprefix("data: "))["texto"] for e in events[:-1]) == FAKE_REPLY


async def test_model_failure_gives_error_event_and_done_without_provider_detail(caplog):
    with caplog.at_level(logging.ERROR, logger="app"):
        events = await _collect(ChatService(build_graph(BrokenModel(responses=[FAKE_REPLY]))))
    assert events[-1] == DONE
    assert any('"error"' in event for event in events)
    assert all("detalle-interno" not in event for event in events)
    assert "detalle-interno" in caplog.text  # el detalle sí queda en el log
