import logging

from langgraph.graph.state import CompiledStateGraph

from ...common.settings import ServerSettings
from ..behavior.models import Behavior
from ..classifier.models import Intent
from ..classifier.service import build_classifier
from .graph import IntentClassifier, build_graph

logger = logging.getLogger("app.agent")


class FakeClassifier:
    """Sin red y sin costo, para pruebas automáticas y ensayos de carga: todo es una consulta."""

    async def classify(self, message: str) -> Intent:
        return Intent.DATA_QUERY


def build_agent(settings: ServerSettings, behavior: Behavior) -> CompiledStateGraph | None:
    """El grafo del asistente, o None si falta configuración (el servidor arranca igual)."""
    classifier: IntentClassifier | None
    if settings.fake_llm:
        # Se avisa fuerte por si queda encendido en el uso normal.
        logger.warning("FAKE_LLM está encendido: el agente no llama a OpenAI y clasifica todo como consulta")
        classifier = FakeClassifier()
    else:
        classifier = build_classifier(settings, behavior)
    if classifier is None:
        return None
    return build_graph(classifier, behavior.policy.messages, behavior.policy.version)
