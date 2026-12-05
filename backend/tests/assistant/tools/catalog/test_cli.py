import pytest

from app.assistant.sql.errors import SqlExecutionError
from app.assistant.tools.catalog import __main__ as cli
from app.common.settings import ServerSettings

from .fakes import ROWS, service


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch):
    monkeypatch.setattr(cli, "load_settings", lambda: ServerSettings(_env_file=None))  # type: ignore[call-arg]


def test_shows_every_attempt_and_the_rows(monkeypatch, capsys):
    catalog = service(outcomes=[SqlExecutionError("falta x"), ROWS])[0]
    monkeypatch.setattr(cli, "build_catalog", lambda settings, behavior: catalog)
    assert cli.main(["¿Telas?"]) == 0
    out = capsys.readouterr().out
    assert "Intento 1:" in out and "error: falta x" in out and "Intento 2:" in out and "(2 filas)" in out


def test_without_configuration_it_explains_and_fails(capsys):
    assert cli.main(["x"]) == 2
    assert "SQL_MODEL" in capsys.readouterr().err
