import logging

import pytest

from app.assistant.search import FabricMatch, SearchFilters, SearchService, SearchUnavailable, Section, build_search
from app.assistant.search import __main__ as cli
from app.common.settings import ServerSettings

MATCH = FabricMatch(
    fabric_id=1, name="Lino", score=0.0328, meaning_rank=1, word_rank=None,
    sections=[Section(name="usos", content="Para cortinas.")],
)  # fmt: skip
CONFIGURED = {"OPENAI_API_KEY": "sk-prueba", "EMBEDDING_MODEL": "modelo-e", "DATABASE_URL_APP": "postgresql://a:b@h/d"}


def settings(**values: object) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


def service(outcome: list[FabricMatch] | Exception, calls: list | None = None) -> SearchService:
    async def embed(text: str) -> list[float]:
        return [0.0]

    async def find(embedding, query, filters, limit):
        if calls is not None:
            calls.append((query, filters, limit))
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    return SearchService(embed, find)


def test_builds_with_every_variable():
    assert build_search(settings(**CONFIGURED)) is not None


@pytest.mark.parametrize("missing", list(CONFIGURED))
def test_a_missing_variable_is_named_without_values(caplog, missing):
    values = {name: value for name, value in CONFIGURED.items() if name != missing}
    with caplog.at_level(logging.WARNING, logger="app"):
        assert build_search(settings(**values)) is None
    assert missing in caplog.text and "sk-prueba" not in caplog.text and "a:b" not in caplog.text


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch):
    monkeypatch.setattr(cli, "load_settings", lambda: settings())


def use(monkeypatch, search: SearchService) -> None:
    monkeypatch.setattr(cli, "build_search", lambda _: search)


def test_the_command_passes_the_filters_and_numbers_the_results(monkeypatch, capsys):
    calls: list = []
    use(monkeypatch, service([MATCH], calls))
    assert cli.main(["sofá", "--mascotas", "--precio-max", "60", "--uso", "tapicería", "--limite", "2"]) == 0
    assert calls == [("sofá", SearchFilters(pet_friendly=True, max_price=60, use="tapicería"), 2)]
    out = capsys.readouterr().out.splitlines()
    assert out == ["1. Lino · puntaje 0.0328 · significado #1 · sin palabras en común", "   usos: Para cortinas.…"]


def test_no_results_is_not_an_error(monkeypatch, capsys):
    use(monkeypatch, service([]))
    assert cli.main(["x"]) == 0
    assert "Ninguna tela cumple." in capsys.readouterr().out


def test_a_database_failure_exits_1(monkeypatch, capsys):
    use(monkeypatch, service(SearchUnavailable("No se pudo buscar en las fichas.")))
    assert cli.main(["x"]) == 1


def test_without_configuration_it_explains_and_exits_2(capsys):
    assert cli.main(["x"]) == 2
    assert "EMBEDDING_MODEL" in capsys.readouterr().err


@pytest.mark.parametrize("options", [["--precio-max", "0"], ["--limite", "0"]])
def test_invalid_options_are_rejected(options):
    with pytest.raises(SystemExit):
        cli.main(["x", *options])
