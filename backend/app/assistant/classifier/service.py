import logging

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from ...common.settings import ServerSettings
from ..behavior import Behavior
from ..intent import Intent
from ..llm import build_router_model
from .models import Classification

logger = logging.getLogger("app.classifier")

# Lo que imprimen los comandos cuando build_classifier devuelve None.
NOT_CONFIGURED = (
    "El clasificador no está configurado: define OPENAI_API_KEY y ROUTER_MODEL en backend/.env "
    "(con FAKE_LLM=true no hay clasificador)."
)


class Classifier:
    """Lee el mensaje de un cliente y decide su intención, con salida estructurada."""

    def __init__(self, model: BaseChatModel, prompt: str) -> None:
        self._prompt = prompt
        # Por dentro es tool calling: el modelo "llama" a una herramienta cuyo schema es Classification.
        self._model = model.with_structured_output(Classification, method="function_calling")

    async def classify(self, message: str) -> Intent:
        # El texto del cliente va tal cual, solo como mensaje de usuario: nunca se mezcla con el prompt.
        result = await self._model.ainvoke([SystemMessage(self._prompt), HumanMessage(message)])
        # Una respuesta fuera del schema falla aquí en lugar de colarse como una intención inventada.
        return Classification.model_validate(result).intent


def build_classifier(settings: ServerSettings, behavior: Behavior) -> Classifier | None:
    """El clasificador con el modelo de ROUTER_MODEL, o None si falta configuración (el servidor arranca igual)."""
    model = build_router_model(settings)
    if model is None:
        return None
    return Classifier(model, behavior.classifier_prompt)
