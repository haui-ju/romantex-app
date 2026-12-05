import pytest

from app.api.chat.service import ChatService
from app.api.conversations.factory import build_conversations
from app.assistant.agent.graph import build_graph
from app.assistant.classifier.service import Classifier
from app.common.settings import ServerSettings

from ...assistant.classifier.fakes import StructuredFakeModel
from ...support import database_env
from ...support.behavior import behavior
from ...support.tool_model import model, says

pytestmark = [pytest.mark.integration, pytest.mark.anyio]


async def test_talk_reload_and_the_history_comes_back_in_order(database_with_schema):
    url = database_with_schema.url("app", database_env.TEST_DATABASE)
    settings = ServerSettings(_env_file=None, DATABASE_URL_APP=url)  # type: ignore[call-arg]
    conversations = build_conversations(settings)
    assert conversations is not None
    classifier = Classifier(StructuredFakeModel(reply={"intent": "consulta"}), "prompt")
    graph = build_graph(classifier, model(says("Primera"), says("Segunda")), behavior())
    chat = ChatService(graph, "error", conversations)
    for question in ("uno", "dos"):
        _ = [event async for event in chat.stream_events(question)]

    # «Recargar»: un servicio nuevo, sin nada en memoria, lee lo guardado.
    reloaded = build_conversations(settings)
    assert reloaded is not None
    messages = (await reloaded.messages()).model_dump(exclude_none=True)["mensajes"]
    assert [(m["role"], m["parts"][0]["text"]) for m in messages] == [
        ("user", "uno"),
        ("assistant", "Primera"),
        ("user", "dos"),
        ("assistant", "Segunda"),
    ]
