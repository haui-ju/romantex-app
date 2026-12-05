import logging

import pytest

from app.assistant.catalog.errors import CatalogUnavailable
from app.assistant.catalog.service import MAX_ATTEMPTS
from app.assistant.sql.errors import DatabaseUnavailable, SqlExecutionError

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


def cache():
    from app.assistant.cache import TtlCache

    return TtlCache(ttl_seconds=3600, max_entries=10)


async def test_the_same_question_twice_does_not_generate_sql_or_touch_the_database_again():
    catalog, model, ran = service(cache=cache())
    first = await catalog.ask("¿Qué telas rojas tienen?")
    second = await catalog.ask("que telas ROJAS tienen")  # otra forma de escribir la misma pregunta
    assert second == first and len(model.seen) == 1 and len(ran) == 1


async def test_a_different_question_is_answered_from_scratch():
    catalog, model, ran = service(cache=cache())
    await catalog.ask("telas rojas")
    await catalog.ask("telas azules")
    assert len(model.seen) == len(ran) == 2


async def test_a_cache_hit_is_noted_for_the_execution_row():
    from app.assistant.telemetry import RunRecorder, current_recorder

    recorder = RunRecorder()
    token = current_recorder.set(recorder)
    try:
        catalog, _, _ = service(cache=cache())
        await catalog.ask("telas rojas")
        assert recorder.cache_hits == 0  # la primera vez no sale de la caché
        await catalog.ask("telas rojas")
    finally:
        current_recorder.reset(token)
    assert recorder.cache_hits == 1


async def test_a_question_that_ran_out_of_attempts_is_not_saved():
    catalog, model, _ = service(outcomes=[SqlExecutionError("mal")], cache=cache())
    await catalog.ask("x")
    await catalog.ask("x")
    assert len(model.seen) == 2 * MAX_ATTEMPTS  # la segunda vuelta vuelve a intentar todo


async def test_an_unavailable_database_is_not_saved():
    catalog, model, _ = service(
        outcomes=[DatabaseUnavailable("No se pudo conectar a la base de datos.")], cache=cache()
    )
    for _ in range(2):
        with pytest.raises(CatalogUnavailable):
            await catalog.ask("x")
    assert len(model.seen) == 2


async def test_an_answer_without_rows_is_saved_because_having_no_fabrics_is_also_stable():
    from app.assistant.sql.models import QueryResult

    catalog, model, _ = service(outcomes=[QueryResult(columns=["tela"], rows=[])], cache=cache())
    await catalog.ask("telas verdes")
    await catalog.ask("telas verdes")
    assert len(model.seen) == 1


async def test_the_log_says_whether_the_question_came_from_the_cache_without_showing_it(caplog):
    catalog, _, _ = service(cache=cache())
    with caplog.at_level(logging.INFO, logger="app.catalog"):
        await catalog.ask("pregunta-privada")
        await catalog.ask("pregunta-privada")
    assert [r.getMessage() for r in caplog.records] == [
        "consulta del catálogo: no estaba en la caché",
        "consulta del catálogo: salió de la caché",
    ]
