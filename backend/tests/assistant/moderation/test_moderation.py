import logging

import pytest

from app.assistant.moderation import ModerationService, ModerationUnavailable, build_moderation
from app.common.settings import ServerSettings

pytestmark = pytest.mark.anyio


def settings(**values: object) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


@pytest.mark.parametrize("flagged", [True, False])
async def test_the_service_returns_what_the_provider_says(flagged):
    async def check(text: str) -> bool:
        return flagged

    assert await ModerationService(check).is_flagged("hola") is flagged


async def test_a_provider_failure_becomes_a_clean_error():
    async def check(text: str) -> bool:
        raise ConnectionError("sk-secreta y el texto del cliente")

    with pytest.raises(ModerationUnavailable) as raised:
        await ModerationService(check).is_flagged("hola")
    assert str(raised.value) == "No se pudo moderar el mensaje."


def test_the_default_model_is_the_omni_one():
    assert settings().moderation_model == "omni-moderation-latest"


def test_with_a_model_and_key_there_is_a_service():
    assert build_moderation(settings(OPENAI_API_KEY="sk-prueba")) is not None


@pytest.mark.parametrize("values", [{"MODERATION_MODEL": ""}, {"FAKE_LLM": True}])
def test_when_switched_off_there_is_no_service(values):
    assert build_moderation(settings(OPENAI_API_KEY="sk-prueba", **values)) is None


def test_without_a_key_there_is_no_service_and_the_log_names_it(caplog):
    with caplog.at_level(logging.WARNING, logger="app"):
        assert build_moderation(settings()) is None
    assert "OPENAI_API_KEY" in caplog.text


def test_the_moderation_client_never_retries(monkeypatch):
    # Falla abierto: esperar reintentos solo atrasaría al cliente.
    from app.assistant.moderation import factory

    captured: dict = {}

    class Client:
        def __init__(self, **options):
            captured.update(options)

    monkeypatch.setattr(factory, "AsyncOpenAI", Client)
    build_moderation(settings(OPENAI_API_KEY="sk-prueba", OPENAI_TIMEOUT_SECONDS=9))
    assert captured["max_retries"] == 0 and captured["timeout"] == 9
