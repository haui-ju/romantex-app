from collections.abc import Sequence

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph

from ...common.settings import ServerSettings
from ..behavior import Behavior
from ..cache import TtlCache
from ..catalog import build_catalog
from ..classifier import build_classifier
from ..contact import build_contact
from ..intent import Intent
from ..llm import build_chat_model
from ..memory import PreferenceStore, build_extractor
from ..moderation import build_moderation
from ..products import build_products
from ..search import FabricMatch, build_search
from .graph import build_graph
from .nodes import IntentClassifier


class FakeClassifier:
    """Sin red y sin costo, para pruebas automáticas y ensayos de carga: todo es una consulta."""

    async def classify(self, message: str, history: Sequence[str] = ()) -> Intent:
        return Intent.DATA_QUERY


def build_agent(
    settings: ServerSettings,
    behavior: Behavior,
    checkpointer: BaseCheckpointSaver | None = None,
    store: PreferenceStore | None = None,
) -> CompiledStateGraph | None:
    """El grafo del asistente, o None si falta configuración (el servidor arranca igual).

    Con `checkpointer` recuerda la conversación; sin él cada mensaje parte vacío. Con `store` recuerda las
    preferencias del cliente entre conversaciones.
    """
    # Se construyen los dos antes de decidir, para que el log nombre todo lo que falta.
    classifier: IntentClassifier | None = (
        FakeClassifier() if settings.fake_llm else build_classifier(settings, behavior)
    )
    model = build_chat_model(settings)
    if classifier is None or model is None:
        return None
    messages = behavior.policy.messages
    cache = behavior.policy.cache
    return build_graph(
        classifier,
        model,
        behavior,
        build_catalog(settings, behavior),
        build_search(settings, TtlCache[list[FabricMatch]](cache.ttl_seconds, cache.max_entries)),
        build_products(settings),
        build_contact(settings, model, behavior.contact_prompt, messages.contact_button),
        build_moderation(settings),
        build_extractor(settings, model, behavior.preferences_prompt),
        checkpointer,
        store,
    )
