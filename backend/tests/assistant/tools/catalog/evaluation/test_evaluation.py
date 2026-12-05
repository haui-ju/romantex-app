import pytest

from app.assistant.sql.errors import SqlExecutionError
from app.assistant.sql.models import QueryResult
from app.assistant.tools.catalog.evaluation import __main__ as cli
from app.assistant.tools.catalog.evaluation.errors import InvalidSqlCases
from app.assistant.tools.catalog.evaluation.models import SqlCase, SqlCases
from app.assistant.tools.catalog.evaluation.service import evaluate, matches
from app.common.settings import ServerSettings

from ..fakes import ROWS, service


def result(columns: list[str], *rows: list) -> QueryResult:
    return QueryResult(columns=columns, rows=list(rows))


REFERENCE = result(["tela"], ["Lino"], ["Drill"])
CASE = SqlCase(question="¿Telas?", sql="SELECT tela FROM negocio.v_catalogo")


@pytest.mark.parametrize(
    ("generated", "expected"),
    [
        (result(["precio", "nombre"], [10, "Drill"], [12, "Lino"], [13, "Lino"]), True),
        (result(["tela"], ["Lino"]), False),
        (result(["tela"], ["Lino"], ["Drill"], ["Yute"]), False),
        (result(["tela"]), False),
    ],
)
def test_a_hit_needs_one_column_with_exactly_the_expected_values(generated, expected):
    assert matches(REFERENCE, generated) is expected


async def reference(query):
    return ROWS


@pytest.mark.anyio
async def test_exhausted_attempts_are_a_miss_and_errors_are_unmeasured():
    (miss,) = await evaluate(service(outcomes=[SqlExecutionError("mal")])[0], reference, [CASE])
    assert not miss.hit and miss.failure is None and miss.sql
    (broken,) = await evaluate(service(load_error=TimeoutError("sk-secreta"))[0], reference, [CASE])
    assert broken.failure == "TimeoutError"


@pytest.fixture()
def isolated(monkeypatch):
    monkeypatch.setattr(cli, "load_settings", lambda: ServerSettings(_env_file=None))  # type: ignore[call-arg]
    monkeypatch.setattr(cli, "load_cases", lambda: SqlCases(cases=[CASE]))
    monkeypatch.setattr(cli, "execute", lambda query, database_url: reference(query))
    return monkeypatch


@pytest.mark.parametrize(
    ("catalog", "code", "text"),
    [
        (service()[0], 0, "Acierto: 1/1 (100.0 %)"),
        (service(outcomes=[SqlExecutionError("mal")])[0], 0, "Fallos:"),
        (service(load_error=TimeoutError("x"))[0], 1, "Sin medir (1)"),
    ],
)
def test_report_and_exit_codes(isolated, capsys, catalog, code, text):
    isolated.setattr(cli, "build_catalog", lambda settings, behavior: catalog)
    assert cli.main([]) == code
    assert text in capsys.readouterr().out


def test_without_configuration_or_with_a_broken_file_it_exits_2(isolated, capsys):
    assert cli.main([]) == 2

    def broken():
        raise InvalidSqlCases("sql-cases.yaml es inválido: x.")

    isolated.setattr(cli, "load_cases", broken)
    assert cli.main([]) == 2
    assert "sql-cases.yaml" in capsys.readouterr().err
