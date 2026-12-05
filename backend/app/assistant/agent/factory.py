from langgraph.graph.state import CompiledStateGraph

from ...common.settings import ServerSettings
from ..behavior import Behavior
from ..catalog import build_catalog
from ..classifier import build_classifier
from ..contact import build_contact
from ..intent import Intent
from ..llm import build_chat_model
from ..moderation import build_moderation
from ..products import build_products
from ..search import build_search
from .graph import build_graph
from .nodes import IntentClassifier


class FakeClassifier:
    """Sin red y sin costo, para pruebas automáticas y ensayos de carga: todo es una consulta."""

    async def classify(self, message: str) -> Intent:
        return Intent.DATA_QUERY


def build_agent(settings: ServerSettings, behavior: Behavior) -> CompiledStateGraph | None:
    """El grafo del asistente, o None si falta configuración (el servidor arranca igual)."""
    # Se construyen los dos antes de decidir, para que el log nombre todo lo que falta.
    classifier: IntentClassifier | None = (
        FakeClassifier() if settings.fake_llm else build_classifier(settings, behavior)
    )
    model = build_chat_model(settings)
    if classifier is None or model is None:
        return None
    messages = behavior.policy.messages
    return build_graph(
        classifier,
        model,
        behavior,
        build_catalog(settings, behavior),
        build_search(settings),
        build_products(settings),
        build_contact(settings, model, behavior.contact_prompt, messages.contact_button),
        build_moderation(settings),
    )
