import os

import pytest

from app.common.settings import ServerSettings
from app.common.tracing import configure_tracing

NAMES = ("LANGSMITH_TRACING", "LANGSMITH_API_KEY", "LANGSMITH_PROJECT")


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    for name in NAMES:
        monkeypatch.delenv(name, raising=False)


def settings(**values: object) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


@pytest.mark.parametrize("values", [{}, {"LANGSMITH_TRACING": True}, {"LANGSMITH_API_KEY": "ls-clave"}])
def test_off_or_incomplete_does_not_touch_the_environment(values):
    assert configure_tracing(settings(**values)) is False
    assert not any(name in os.environ for name in NAMES)


def test_on_with_a_key_exports_the_three_variables(monkeypatch):
    # monkeypatch restaura el entorno al terminar aunque configure_tracing lo modifique.
    for name in NAMES:
        monkeypatch.setenv(name, "")
        monkeypatch.delenv(name)
    assert (
        configure_tracing(settings(LANGSMITH_TRACING=True, LANGSMITH_API_KEY="ls-clave", LANGSMITH_PROJECT="p")) is True
    )
    assert (os.environ["LANGSMITH_TRACING"], os.environ["LANGSMITH_API_KEY"], os.environ["LANGSMITH_PROJECT"]) == (
        "true",
        "ls-clave",
        "p",
    )
