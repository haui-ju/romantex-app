import logging

from app.api.conversations.factory import build_conversations
from app.common.settings import ServerSettings


def settings(**values: object) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


def test_with_the_database_there_is_a_history():
    assert build_conversations(settings(DATABASE_URL_APP="postgresql://app:x@h/b")) is not None


def test_without_the_database_or_with_the_fake_model_nothing_is_saved(caplog):
    with caplog.at_level(logging.WARNING, logger="app"):
        assert build_conversations(settings()) is None
    assert "DATABASE_URL_APP" in caplog.text
    assert build_conversations(settings(DATABASE_URL_APP="postgresql://app:x@h/b", FAKE_LLM=True)) is None
