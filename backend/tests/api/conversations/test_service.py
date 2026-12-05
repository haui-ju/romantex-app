import pytest

from app.api.conversations.service import ConversationService

pytestmark = pytest.mark.anyio

TEXT = [{"type": "text", "text": "Hola"}]


class Rows:
    """Repositorio en memoria: guarda lo que le piden y lo devuelve con ids crecientes."""

    def __init__(self) -> None:
        self.rows: list[tuple[int, str, list]] = []

    async def insert(self, conversation_id: int, role: str, parts: list) -> int:
        self.rows.append((len(self.rows) + 1, role, parts))
        return len(self.rows)

    async def latest(self, conversation_id: int) -> list:
        return self.rows


def service(rows: Rows) -> ConversationService:
    return ConversationService(1, rows.insert, rows.latest)


async def test_roles_are_translated_between_the_sdk_and_the_database():
    rows = Rows()
    conversation = service(rows)
    await conversation.save("user", TEXT)
    await conversation.save("assistant", TEXT)
    assert [role for _, role, _ in rows.rows] == ["usuario", "asistente"]
    messages = (await conversation.messages()).model_dump()["mensajes"]
    assert [(m["id"], m["role"]) for m in messages] == [("1", "user"), ("2", "assistant")]


async def test_saving_returns_the_id_of_the_new_message():
    conversation = service(Rows())
    assert [await conversation.save("user", TEXT), await conversation.save("assistant", TEXT)] == [1, 2]


async def test_the_parts_come_back_validated_against_the_contract():
    rows = Rows()
    rows.rows.append((7, "asistente", [{"type": "text", "text": "Mira"}, {"type": "data-nope", "data": {}}]))
    with pytest.raises(ValueError):
        await service(rows).messages()
