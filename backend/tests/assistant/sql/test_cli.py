import pytest

from app.assistant.sql import __main__ as cli
from app.assistant.sql.errors import SqlExecutionError
from app.assistant.sql.models import QueryResult, ValidatedSql
from app.common.settings import ServerSettings


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch):
    monkeypatch.setattr(cli, "load_settings", lambda: ServerSettings(_env_file=None))  # type: ignore[call-arg]


def use(monkeypatch, outcome: QueryResult | Exception) -> list[str]:
    ran: list[str] = []

    async def fake(query: ValidatedSql, database_url: str) -> QueryResult:
        ran.append(query.text)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setattr(cli, "execute", fake)
    return ran


def test_shows_the_sql_that_runs_and_the_rows(monkeypatch, capsys):
    use(monkeypatch, QueryResult(columns=["nombre", "ancho_cm"], rows=[["Lino", 150]]))
    assert cli.main(["SELECT nombre, ancho_cm FROM negocio.telas"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "SQL: SELECT nombre, ancho_cm FROM negocio.telas LIMIT 200",
        "nombre | ancho_cm",
        "Lino | 150",
        "(1 filas)",
    ]


def test_a_rejected_query_never_runs(monkeypatch, capsys):
    ran = use(monkeypatch, QueryResult(columns=[], rows=[]))
    assert cli.main(["DROP TABLE negocio.telas"]) == 1
    assert "Rechazada: Solo se admiten consultas SELECT." in capsys.readouterr().err
    assert ran == []


def test_an_execution_error_is_explained(monkeypatch, capsys):
    use(monkeypatch, SqlExecutionError("La consulta tardó demasiado y se canceló."))
    assert cli.main(["SELECT 1"]) == 1
    assert "tardó demasiado" in capsys.readouterr().err
