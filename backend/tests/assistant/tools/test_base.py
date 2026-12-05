import logging

import pytest

from app.assistant.progress import Progress
from app.assistant.tools.base import announce, guarded

pytestmark = pytest.mark.anyio

logger = logging.getLogger("app.tools")


class ServiceDown(Exception):
    pass


async def test_a_listed_error_is_logged_and_replaced_by_the_fallback(caplog):
    @guarded(ServiceDown, "no disponible", logger, "servicio")
    async def run(value: int) -> str:
        raise ServiceDown("sin base")

    with caplog.at_level(logging.WARNING, logger="app"):
        assert await run(1) == "no disponible"
    assert "servicio no disponible: sin base" in caplog.text


async def test_the_fallback_may_be_a_text_and_an_artifact():
    @guarded(ServiceDown, ("no disponible", []), logger, "servicio")
    async def run() -> tuple[str, list[int]]:
        raise ServiceDown

    assert await run() == ("no disponible", [])


async def test_another_error_is_not_swallowed():
    @guarded(ServiceDown, "x", logger, "servicio")
    async def run() -> str:
        raise ValueError("un bug")

    with pytest.raises(ValueError, match="un bug"):
        await run()


async def test_a_good_result_and_the_signature_pass_through():
    @guarded(ServiceDown, "x", logger, "servicio")
    async def run(value: int, *, scale: int = 1) -> int:
        """Doc."""
        return value * scale

    assert await run(2, scale=3) == 6
    assert run.__name__ == "run" and run.__doc__ == "Doc."


def test_announce_writes_the_progress_to_the_stream(monkeypatch):
    sent: list[object] = []
    monkeypatch.setattr("app.assistant.tools.base.get_stream_writer", lambda: sent.append)
    announce("Buscando…")
    assert sent == [Progress(label="Buscando…")]
