from decimal import Decimal

import pytest

from app.api.conversations.repository import insert_message
from app.api.executions import Execution, ExecutionUnavailable
from app.api.executions.repository import insert_execution
from app.assistant.intent import Intent

from ...support import database_env
from ...support.helpers import connect

pytestmark = pytest.mark.anyio

URL_ERROR = "postgresql://app:clave-secreta@127.0.0.1:1/base"


@pytest.fixture()
def url(database_with_schema):
    return database_with_schema.url("app", database_env.TEST_DATABASE)


@pytest.mark.integration
async def test_an_execution_is_saved_linked_to_its_message_and_read_back_equal(url, database_with_schema):
    message_id = await insert_message(url, 1, "asistente", [{"type": "text", "text": "Hola"}])
    row = Execution(
        intencion=Intent.DATA_QUERY,
        sql_generado="SELECT 1",
        sql_ok=True,
        reintentos=1,
        telas_mostradas=[3, 5],
        derivo_whatsapp=True,
        ms_primer_evento=120,
        ms_total=900,
        modelo_respuesta="luna",
        tokens_entrada=1000,
        tokens_salida=500,
        costo_usd=Decimal("0.006000"),
    )
    await insert_execution(url, message_id, row)
    with connect(database_with_schema) as conn:
        saved = conn.execute(
            "SELECT intencion, sql_generado, sql_ok, reintentos, telas_mostradas, derivo_whatsapp, desde_cache, "
            "ms_primer_evento, ms_total, modelo_respuesta, tokens_entrada, tokens_salida, costo_usd, error "
            "FROM chat.ejecuciones WHERE mensaje_id = %s",
            (message_id,),
        ).fetchone()
    assert saved == (
        "consulta", "SELECT 1", True, 1, [3, 5], True, False, 120, 900, "luna", 1000, 500, Decimal("0.006000"), None,
    )  # fmt: skip


@pytest.mark.integration
async def test_the_optional_columns_accept_null(url, database_with_schema):
    message_id = await insert_message(url, 1, "asistente", [{"type": "text", "text": "Hola"}])
    await insert_execution(url, message_id, Execution(intencion=Intent.OFF_TOPIC, ms_total=10))
    with connect(database_with_schema) as conn:
        saved = conn.execute(
            "SELECT sql_generado, tokens_entrada, costo_usd, telas_mostradas FROM chat.ejecuciones"
        ).fetchone()
    assert saved == (None, None, None, [])


@pytest.mark.integration
async def test_a_message_that_does_not_exist_is_rejected_without_leaking_the_connection(url):
    with pytest.raises(ExecutionUnavailable) as caught:
        await insert_execution(url, 99999, Execution(intencion=Intent.OFF_TOPIC, ms_total=1))
    assert "clave-secreta" not in str(caught.value) and url not in str(caught.value)


async def test_an_unreachable_database_never_shows_the_password():
    with pytest.raises(ExecutionUnavailable) as caught:
        await insert_execution(URL_ERROR, 1, Execution(intencion=Intent.OFF_TOPIC, ms_total=1))
    assert "clave-secreta" not in str(caught.value) and caught.value.__cause__ is not None
