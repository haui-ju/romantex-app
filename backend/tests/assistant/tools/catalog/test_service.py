import logging

import pytest

from app.assistant.sql.errors import DatabaseUnavailable, SqlExecutionError
from app.assistant.tools.catalog.errors import CatalogUnavailable
from app.assistant.tools.catalog.service import MAX_ATTEMPTS

from .fakes import GOOD_SQL, ROWS, service

pytestmark = pytest.mark.anyio


async def test_a_good_first_query_returns_rows():
    catalog, _, ran = service()
    answer = await catalog.ask("¿Qué telas hay?")
    assert answer.result == ROWS and len(answer.attempts) == 1
    assert ran == [f"{GOOD_SQL} LIMIT 200"]


async def test_a_database_error_is_shown_to_the_model_and_corrected():
    catalog, model, _ = service("SELECT x FROM negocio.telas", GOOD_SQL, outcomes=[SqlExecutionError("falta x"), ROWS])
    answer = await catalog.ask("¿Qué telas hay?")
    assert answer.result == ROWS and [attempt.error for attempt in answer.attempts] == ["falta x", None]
    assert "Error: falta x" in model.seen[1][1].content


async def test_a_write_is_never_run_and_counts_as_an_attempt(caplog):
    catalog, _, ran = service("DELETE FROM negocio.telas", GOOD_SQL)
    with caplog.at_level(logging.INFO, logger="app"):
        answer = await catalog.ask("pregunta-privada")
    assert answer.result == ROWS and len(ran) == 1
    assert "RejectedSql" in caplog.text
    assert "pregunta-privada" not in caplog.text and "DELETE" not in caplog.text


async def test_after_two_retries_it_gives_up_without_rows():
    catalog, model, _ = service(outcomes=[SqlExecutionError("mal")])
    answer = await catalog.ask("x")
    assert answer.result is None and len(answer.attempts) == len(model.seen) == MAX_ATTEMPTS == 3


async def test_an_unreachable_database_is_not_retried():
    catalog, model, _ = service(outcomes=[DatabaseUnavailable("No se pudo conectar a la base de datos.")])
    with pytest.raises(CatalogUnavailable):
        await catalog.ask("x")
    assert len(model.seen) == 1
