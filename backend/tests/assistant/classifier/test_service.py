import pytest
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import ValidationError

from app.assistant.behavior.models import Behavior
from app.assistant.classifier.service import Classifier, build_classifier
from app.assistant.intent import Intent
from app.common.settings import ServerSettings

from ...support.behavior import actions, messages
from .fakes import StructuredFakeModel

pytestmark = pytest.mark.anyio

PROMPT = "Clasificas mensajes."


async def test_returns_the_intent_the_model_chose():
    classifier = Classifier(StructuredFakeModel(reply={"intent": "consulta"}), PROMPT)
    assert await classifier.classify("¿Qué telas rojas tienen?") is Intent.DATA_QUERY


@pytest.mark.parametrize("intent", list(Intent))
async def test_every_intent_can_come_back(intent):
    classifier = Classifier(StructuredFakeModel(reply={"intent": intent.value}), PROMPT)
    assert await classifier.classify("hola") is intent


async def test_an_answer_outside_the_schema_is_an_error_not_an_invented_intent():
    classifier = Classifier(StructuredFakeModel(reply={"intent": "otra_cosa"}), PROMPT)
    with pytest.raises(ValidationError):
        await classifier.classify("hola")


async def test_the_model_gets_the_prompt_as_system_and_the_text_untouched():
    model = StructuredFakeModel(reply={"intent": "contacto"})
    await Classifier(model, PROMPT).classify("Cotización por 200 metros")
    system, human = model.seen[0]
    assert isinstance(system, SystemMessage) and system.content == PROMPT
    assert isinstance(human, HumanMessage) and human.content == "Cotización por 200 metros"


async def test_structured_output_is_asked_as_tool_calling():
    model = StructuredFakeModel(reply={"intent": "contacto"})
    Classifier(model, PROMPT)
    assert model.options["method"] == "function_calling"


def _behavior() -> Behavior:
    return Behavior.model_validate(
        {
            "system_prompt": "Eres un asistente.",
            "classifier_prompt": PROMPT,
            "sql_prompt": PROMPT,
            "recommendation_prompt": PROMPT,
            "contact_prompt": PROMPT,
            "preferences_prompt": PROMPT,
            "policy": {
                "version": 1,
                "limits": {"max_message_chars": 10},
                "messages": messages(),
            },
            "actions": actions(),
        }
    )


def settings(**values: object) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


def test_build_classifier_needs_the_router_model():
    assert build_classifier(settings(OPENAI_API_KEY="sk-prueba", ANSWER_MODEL="x"), _behavior()) is None


def test_build_classifier_with_configuration():
    configured = settings(OPENAI_API_KEY="sk-prueba", ROUTER_MODEL="modelo-r")
    assert isinstance(build_classifier(configured, _behavior()), Classifier)


async def test_the_recent_conversation_goes_in_its_own_user_message_before_the_text():
    model = StructuredFakeModel(reply={"intent": "consulta"}, seen=[])
    await Classifier(model, PROMPT).classify("Compáralas", ["Cliente: telas para sofá", "Asistente: hay dos"])
    system, context, human = model.seen[0]
    assert system.content == PROMPT and human.content == "Compáralas"
    assert isinstance(context, HumanMessage)
    assert str(context.content).endswith("Cliente: telas para sofá\nAsistente: hay dos")
