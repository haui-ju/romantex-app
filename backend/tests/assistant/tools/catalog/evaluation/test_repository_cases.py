"""El archivo real de preguntas: la medición tiene que seguir siendo honesta y ejecutable."""

import pytest

from app.assistant.sql.executor import execute
from app.assistant.sql.validator import validate
from app.assistant.tools.catalog.evaluation.reader import load_cases
from app.loader.seed.files import read_dictionary_seed

from .....support import database_env


def test_there_are_at_least_twenty_cases_and_their_sql_is_valid():
    cases = load_cases().cases
    assert len(cases) >= 20
    for case in cases:
        validate(case.sql)


def test_no_question_is_copied_from_the_dictionary_examples():
    seed = read_dictionary_seed().casefold()
    assert [case.question for case in load_cases().cases if f"'{case.question.casefold()}'" in seed] == []


@pytest.mark.integration
@pytest.mark.anyio
async def test_every_reference_query_runs_against_the_real_schema(server):
    database_env.reset_schemas(server)
    database_env.run_backend_sql(server)
    url = server.url("sql_lector", database_env.TEST_DATABASE)
    for case in load_cases().cases:
        await execute(validate(case.sql), url)
