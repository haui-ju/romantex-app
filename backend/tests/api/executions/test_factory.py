from app.api.executions import build_executions
from app.common.settings import ServerSettings


def settings(**values) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


def test_without_a_database_nothing_is_saved():
    assert build_executions(settings()) is None


def test_with_fake_llm_nothing_is_saved_even_with_a_database():
    assert build_executions(settings(DATABASE_URL_APP="postgresql://app:x@h/b", FAKE_LLM=True)) is None


def test_with_a_database_there_is_a_saver():
    assert build_executions(settings(DATABASE_URL_APP="postgresql://app:x@h/b")) is not None
