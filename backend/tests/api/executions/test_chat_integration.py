import pytest

from app.api.chat.service import ChatService
from app.api.conversations.factory import build_conversations
from app.api.executions import build_executions
from app.assistant.agent.graph import build_graph
from app.assistant.behavior import ModelPrice
from app.assistant.classifier.service import Classifier
from app.common.settings import ServerSettings

from ...assistant.classifier.fakes import StructuredFakeModel
from ...support import database_env
from ...support.behavior import behavior, messages
from ...support.helpers import connect
from ...support.tool_model import model
from ..chat.test_executions import metered

pytestmark = [pytest.mark.integration, pytest.mark.anyio]


async def test_one_answer_leaves_its_message_and_its_execution_row(database_with_schema):
    url = database_with_schema.url("app", database_env.TEST_DATABASE)
    settings = ServerSettings(_env_file=None, DATABASE_URL_APP=url)  # type: ignore[call-arg]
    classifier = Classifier(StructuredFakeModel(reply={"intent": "consulta"}), "prompt")
    graph = build_graph(classifier, model(metered("Hola")), behavior())
    pricing = {"luna": ModelPrice(input_per_million=2, output_per_million=8)}
    chat = ChatService(
        graph, messages().model_error, build_conversations(settings), build_executions(settings), pricing
    )
    _ = [event async for event in chat.stream_events("hola")]
    with connect(database_with_schema) as conn:
        rows = conn.execute(
            "SELECT m.rol, e.intencion, e.tokens_entrada, e.costo_usd FROM chat.ejecuciones e "
            "JOIN chat.mensajes m ON m.id = e.mensaje_id"
        ).fetchall()
    assert [(rol, intencion, tokens, str(costo)) for rol, intencion, tokens, costo in rows] == [
        ("asistente", "consulta", 1000, "0.006000")
    ]
