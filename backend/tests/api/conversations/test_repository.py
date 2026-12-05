import pytest

from app.api.conversations.errors import HistoryUnavailable
from app.api.conversations.repository import MAX_MESSAGES, insert_message, latest_messages

from ...support import database_env
from ...support.helpers import connect

pytestmark = pytest.mark.anyio

PARTS = [{"type": "text", "text": "Hola ñandú"}, {"type": "data-actions", "data": {"botones": []}}]


@pytest.fixture()
def url(database_with_schema):
    return database_with_schema.url("app", database_env.TEST_DATABASE)


@pytest.mark.integration
async def test_a_message_is_saved_and_read_back_with_its_parts_in_order(url):
    first = await insert_message(url, 1, "usuario", [{"type": "text", "text": "Pregunta"}])
    second = await insert_message(url, 1, "asistente", PARTS)
    rows = await latest_messages(url, 1)
    assert [row[0] for row in rows] == [first, second]  # el id devuelto es el de la fila guardada
    assert [(role, parts) for _, role, parts in rows] == [
        ("usuario", [{"type": "text", "text": "Pregunta"}]),
        ("asistente", PARTS),
    ]
    assert rows[0][0] < rows[1][0]


@pytest.mark.integration
async def test_only_the_latest_hundred_come_back_oldest_first(url, database_with_schema):
    with connect(database_with_schema) as conn:
        conn.execute(
            "INSERT INTO chat.mensajes (conversacion_id, rol, partes) "
            "SELECT 1, 'usuario', jsonb_build_array(jsonb_build_object('type', 'text', 'text', n::text)) "
            "FROM generate_series(1, 120) n"
        )
    rows = await latest_messages(url, 1)
    texts = [int(parts[0]["text"]) for _, _, parts in rows]
    assert len(rows) == MAX_MESSAGES and texts == list(range(21, 121))


@pytest.mark.integration
async def test_another_conversation_has_no_messages(url):
    await insert_message(url, 1, "usuario", [{"type": "text", "text": "x"}])
    assert await latest_messages(url, 2) == []


async def test_an_unreachable_database_never_shows_the_password():
    unreachable = "postgresql://app:clave-secreta@127.0.0.1:1/romantex"
    with pytest.raises(HistoryUnavailable) as saving:
        await insert_message(unreachable, 1, "usuario", [])
    with pytest.raises(HistoryUnavailable) as reading:
        await latest_messages(unreachable, 1)
    assert "clave-secreta" not in f"{saving.value}{reading.value}"
    assert str(saving.value) == "No se pudo guardar el mensaje."
