import logging
from collections.abc import Sequence
from typing import cast

import pytest
from langchain_core.messages import HumanMessage, ToolMessage

from app.assistant.agent.graph import build_graph
from app.assistant.intent import Intent
from app.assistant.progress import Progress
from app.assistant.sql.errors import DatabaseUnavailable, SqlExecutionError
from app.assistant.sql.models import QueryResult
from app.assistant.telemetry import RunRecorder, current_recorder
from app.assistant.tools.query_catalog import GAVE_UP, MAX_ROWS_FOR_MODEL, NO_ROWS, UNAVAILABLE
from app.assistant.tools.registry import build_query_tools

from ...support.behavior import behavior
from ...support.tool_model import asks, model, says
from ..catalog.fakes import GOOD_SQL, service

pytestmark = pytest.mark.anyio


class AlwaysQuery:
    async def classify(self, message: str, history: Sequence[str] = ()) -> Intent:
        return Intent.DATA_QUERY


async def use_tool(catalog) -> tuple[str, list]:
    """Ejecuta el grafo con un modelo que pide la consulta; devuelve lo que recibe el modelo y los avisos."""
    answer_model = model(asks("query_catalog", question="¿Qué telas hay?"), says("Listo"))
    graph = build_graph(AlwaysQuery(), answer_model, behavior(), catalog)
    avisos: list = []
    result: dict = {}
    async for mode, payload in graph.astream({"messages": [HumanMessage("x")]}, stream_mode=["custom", "values"]):
        if mode == "custom":
            avisos.append(payload)
        else:
            result = cast(dict, payload)
    (tool_message,) = [message for message in result["messages"] if isinstance(message, ToolMessage)]
    return str(tool_message.content), avisos


async def test_returns_the_rows_and_announces_the_query():
    content, avisos = await use_tool(service()[0])
    assert content == "tela\nLino\nDrill\n(2 filas)"
    assert avisos == [Progress(label="Pensando…"), Progress(label="Consultando…")]


async def test_only_the_first_rows_reach_the_model():
    many = QueryResult(columns=["tela"], rows=[[str(n)] for n in range(80)])
    content, _ = await use_tool(service(outcomes=[many])[0])
    assert content.endswith(f"({MAX_ROWS_FOR_MODEL} de 80 filas)") and len(content.splitlines()) == 32


@pytest.mark.parametrize(
    ("catalog", "expected"),
    [
        (service(outcomes=[QueryResult(columns=["tela"], rows=[])])[0], NO_ROWS),
        (service(outcomes=[SqlExecutionError("mal")])[0], GAVE_UP),
    ],
)
async def test_expected_failures_are_told_to_the_model(catalog, expected):
    assert (await use_tool(catalog))[0] == expected


async def test_an_unavailable_database_is_told_and_logged(caplog):
    catalog = service(outcomes=[DatabaseUnavailable("No se pudo conectar a la base de datos.")])[0]
    with caplog.at_level(logging.WARNING, logger="app"):
        assert (await use_tool(catalog))[0] == UNAVAILABLE
    assert "No se pudo conectar" in caplog.text


def test_the_tool_is_offered_only_when_the_catalog_is_configured():
    assert "query_catalog" not in [tool.name for tool in build_query_tools(behavior())]
    assert "query_catalog" in [tool.name for tool in build_query_tools(behavior(), service()[0])]


async def record(catalog) -> RunRecorder:
    recorder = RunRecorder()
    token = current_recorder.set(recorder)
    try:
        await use_tool(catalog)
    finally:
        current_recorder.reset(token)
    return recorder


async def test_the_recorder_gets_the_sql_that_worked():
    query = (await record(service()[0])).last_query
    assert query is not None and (query.sql, query.ok, query.retries) == (GOOD_SQL, True, 0)


async def test_the_recorder_gets_the_retry_that_fixed_the_sql():
    catalog = service(
        GOOD_SQL, GOOD_SQL, outcomes=[SqlExecutionError("mal"), QueryResult(columns=["tela"], rows=[["x"]])]
    )[0]
    query = (await record(catalog)).last_query
    assert query is not None and (query.ok, query.retries) == (True, 1)


async def test_the_recorder_gets_the_last_sql_when_every_attempt_fails():
    catalog = service(GOOD_SQL, GOOD_SQL, GOOD_SQL, outcomes=[SqlExecutionError("mal")])[0]
    query = (await record(catalog)).last_query
    assert query is not None and (query.ok, query.retries) == (False, 2)


async def test_without_a_recorder_the_tool_works_the_same():
    assert (await use_tool(service()[0]))[0] == "tela\nLino\nDrill\n(2 filas)"
