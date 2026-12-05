from langchain_core.language_models import BaseChatModel
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from ..behavior import Behavior, build_recommendation_prompt, build_system_prompt
from ..catalog import CatalogService
from ..contact import ContactService
from ..intent import Intent
from ..memory import PreferenceStore
from ..moderation import ModerationService
from ..products import ProductService
from ..search import SearchService
from ..tools import QUERY_CATALOG, build_query_tools, build_recommendation_tools
from .nodes import (
    MAX_ROUNDS,
    ClassifyNode,
    ContactNode,
    FixedReplyNode,
    IntentClassifier,
    LearnNode,
    ModerateNode,
    PreferenceUpdater,
    RecallNode,
    node_tool_cycle,
)
from .state import AgentInput, AgentState

MODERATE_NODE = "moderate"
# Camino de los mensajes que la moderación rechaza: responde el texto fijo de la política.
MODERATED_NODE = "moderated"
CLASSIFY_NODE = "classify"
# Último paso de consulta y recomendación: guarda lo que el cliente declaró de sí mismo.
LEARN_NODE = "learn"
# Antes de consultar o recomendar: lee las preferencias de la memoria de largo plazo.
RECALL_NODE = "recall"
# Un camino por intención; estos nombres son los que se ven en LangSmith y en Studio.
REPLY_NODES = {
    Intent.DATA_QUERY: "data_query",
    Intent.RECOMMENDATION: "recommendation",
    Intent.CONTACT: "contact",
    Intent.OFF_TOPIC: "off_topic",
}
# Los caminos que redactan con un modelo: solo ellos leen y aprenden preferencias.
REMEMBERING_INTENTS = (Intent.DATA_QUERY, Intent.RECOMMENDATION)
# tools_condition manda a estos nodos cuando el modelo pide una tool; cada camino con modelo tiene el suyo.
TOOLS_NODE = "tools"
RECOMMENDATION_TOOLS_NODE = "recommendation_tools"
# Los nodos de tools: de ahí sale lo que las tools arman para el cliente.
TOOL_NODES = frozenset({TOOLS_NODE, RECOMMENDATION_TOOLS_NODE})
# La ejecución más larga permitida son 2 pasos (clasificar y redactar) más 2 por ronda (tool y volver a redactar),
# más uno por cada paso opcional (moderar y aprender); LangGraph exige que el límite supere en uno a los pasos.
# El tope real lo pone el cupo de tools (nodes/budget.py): este es la red de seguridad.
BASE_RECURSION_LIMIT = 3 + 2 * MAX_ROUNDS


def build_graph(
    classifier: IntentClassifier,
    model: BaseChatModel,
    behavior: Behavior,
    catalog: CatalogService | None = None,
    search: SearchService | None = None,
    products: ProductService | None = None,
    contact: ContactService | None = None,
    moderation: ModerationService | None = None,
    preferences: PreferenceUpdater | None = None,
    checkpointer: BaseCheckpointSaver | None = None,
    store: PreferenceStore | None = None,
) -> CompiledStateGraph:
    """START → [moderate →] classify → un camino según la intención → END, con memoria si hay checkpointer.

    Con moderación, un mensaje rechazado va de `moderate` a `moderated` (texto fijo) sin clasificar; sin ella el
    grafo empieza en `classify`.

    Los caminos de consulta y recomendación redactan con `model` y pueden dar vueltas por sus tools (cada uno las
    suyas); contacto arma el botón de WhatsApp y fuera de tema responde un texto fijo.
    Consulta y recomendación terminan en `learn` si hay extractor de preferencias. Con `checkpointer` el estado se
    guarda por hilo (la conversación se recuerda); sin él cada ejecución parte vacía. Con `store` las preferencias
    se leen en `recall` antes de esos dos caminos y sobreviven entre conversaciones.
    Los textos y el prompt llegan desde behavior-agent/ (ver app/assistant/behavior); el grafo no tiene texto propio.
    """
    messages = behavior.policy.messages

    builder = StateGraph(AgentState, input_schema=AgentInput)
    builder.add_node(CLASSIFY_NODE, ClassifyNode(classifier, messages.understanding_status))
    if moderation is None:
        builder.add_edge(START, CLASSIFY_NODE)
    else:
        builder.add_node(MODERATE_NODE, ModerateNode(moderation))
        # Lo rechazado se olvida: no vuelve a llegar a ningún modelo en los turnos siguientes.
        builder.add_node(MODERATED_NODE, FixedReplyNode(messages.moderated_reply, forget_input=True))
        builder.add_edge(START, MODERATE_NODE)
        # La lista de destinos es para dibujar el grafo (Studio, LangSmith): sin ella no se ven las aristas.
        builder.add_conditional_edges(
            MODERATE_NODE,
            lambda state: MODERATED_NODE if state["flagged"] else CLASSIFY_NODE,
            [MODERATED_NODE, CLASSIFY_NODE],
        )
        builder.add_edge(MODERATED_NODE, END)

    def reply_node(state: AgentState) -> str:
        return REPLY_NODES[state["intent"]]

    if store is None:
        builder.add_conditional_edges(CLASSIFY_NODE, reply_node, list(REPLY_NODES.values()))
    else:
        remembering = [REPLY_NODES[intent] for intent in REMEMBERING_INTENTS]
        others = [node for node in REPLY_NODES.values() if node not in remembering]
        builder.add_node(RECALL_NODE, RecallNode(store))
        builder.add_conditional_edges(
            CLASSIFY_NODE,
            lambda state: RECALL_NODE if state["intent"] in REMEMBERING_INTENTS else reply_node(state),
            [RECALL_NODE, *others],
        )
        builder.add_conditional_edges(RECALL_NODE, reply_node, remembering)

    # Tras responder, consulta y recomendación aprenden las preferencias; sin extractor terminan.
    after_reply = END
    if preferences is not None:
        builder.add_node(LEARN_NODE, LearnNode(preferences, store))
        builder.add_edge(LEARN_NODE, END)
        after_reply = LEARN_NODE
    history_messages = behavior.policy.limits.history_messages

    # Ciclo modelo ⇄ tools: termina cuando el modelo responde sin pedir ninguna.
    node_tool_cycle(
        builder,
        REPLY_NODES[Intent.DATA_QUERY],
        TOOLS_NODE,
        model,
        build_system_prompt(behavior),
        build_query_tools(behavior, catalog, products),
        history_messages,
        after_reply,
        lookup_first=QUERY_CATALOG,
    )
    node_tool_cycle(
        builder,
        REPLY_NODES[Intent.RECOMMENDATION],
        RECOMMENDATION_TOOLS_NODE,
        model,
        build_recommendation_prompt(behavior),
        build_recommendation_tools(behavior, search, products),
        history_messages,
        after_reply,
    )

    # Sin número de WhatsApp el camino responde que no puede derivar, igual que un texto fijo.
    contact_node = (
        ContactNode(contact, messages.contact_reply, messages.contact_status)
        if contact is not None
        else FixedReplyNode(messages.contact_unavailable)
    )
    builder.add_node(REPLY_NODES[Intent.CONTACT], contact_node)
    builder.add_edge(REPLY_NODES[Intent.CONTACT], END)

    for intent, text in messages.fixed_replies.items():
        builder.add_node(REPLY_NODES[intent], FixedReplyNode(text, forget_input=True))
        builder.add_edge(REPLY_NODES[intent], END)

    recursion_limit = BASE_RECURSION_LIMIT + sum(step is not None for step in (moderation, preferences, store))
    # La versión del perfil queda como metadato de las llamadas a los modelos, visible en LangSmith.
    return builder.compile(checkpointer=checkpointer).with_config(
        metadata={"profile_version": behavior.policy.version}, recursion_limit=recursion_limit
    )
