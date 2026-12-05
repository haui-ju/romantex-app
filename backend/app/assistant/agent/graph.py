from langchain_core.language_models import BaseChatModel
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from ..behavior import Behavior, build_recommendation_prompt, build_system_prompt
from ..catalog import CatalogService
from ..contact import ContactService
from ..intent import Intent
from ..moderation import ModerationService
from ..products import ProductService
from ..search import SearchService
from ..tools import build_query_tools, build_recommendation_tools
from .nodes import ClassifyNode, ContactNode, FixedReplyNode, IntentClassifier, ModerateNode, node_tool_cycle
from .state import AgentState

MODERATE_NODE = "moderate"
# Camino de los mensajes que la moderación rechaza: responde el texto fijo de la política.
MODERATED_NODE = "moderated"
CLASSIFY_NODE = "classify"
# Un camino por intención; estos nombres son los que se ven en LangSmith y en Studio.
REPLY_NODES = {
    Intent.DATA_QUERY: "data_query",
    Intent.RECOMMENDATION: "recommendation",
    Intent.CONTACT: "contact",
    Intent.OFF_TOPIC: "off_topic",
}
# tools_condition manda a estos nodos cuando el modelo pide una tool; cada camino con modelo tiene el suyo.
TOOLS_NODE = "tools"
RECOMMENDATION_TOOLS_NODE = "recommendation_tools"
MAX_TOOL_ROUNDS = 3
# La ejecución más larga permitida son 3 pasos (moderar, clasificar y redactar) más 2 por ronda
# (tool y volver a redactar); LangGraph exige que el límite supere en uno a los pasos.
RECURSION_LIMIT = 4 + 2 * MAX_TOOL_ROUNDS


def build_graph(
    classifier: IntentClassifier,
    model: BaseChatModel,
    behavior: Behavior,
    catalog: CatalogService | None = None,
    search: SearchService | None = None,
    products: ProductService | None = None,
    contact: ContactService | None = None,
    moderation: ModerationService | None = None,
) -> CompiledStateGraph:
    """START → [moderate →] classify → un camino según la intención → END, sin memoria: cada ejecución parte vacía.

    Con moderación, un mensaje rechazado va de `moderate` a `moderated` (texto fijo) sin clasificar; sin ella el
    grafo empieza en `classify`.

    Los caminos de consulta y recomendación redactan con `model` y pueden dar vueltas por sus tools (cada uno las
    suyas); contacto arma el botón de WhatsApp y fuera de tema responde un texto fijo.
    Los textos y el prompt llegan desde behavior-agent/ (ver app/assistant/behavior); el grafo no tiene texto propio.
    """
    messages = behavior.policy.messages

    builder = StateGraph(AgentState)
    builder.add_node(CLASSIFY_NODE, ClassifyNode(classifier, messages.understanding_status))
    if moderation is None:
        builder.add_edge(START, CLASSIFY_NODE)
    else:
        builder.add_node(MODERATE_NODE, ModerateNode(moderation))
        builder.add_node(MODERATED_NODE, FixedReplyNode(messages.moderated_reply))
        builder.add_edge(START, MODERATE_NODE)
        builder.add_conditional_edges(
            MODERATE_NODE, lambda state: MODERATED_NODE if state["flagged"] else CLASSIFY_NODE
        )
        builder.add_edge(MODERATED_NODE, END)
    builder.add_conditional_edges(CLASSIFY_NODE, lambda state: REPLY_NODES[state["intent"]], list(REPLY_NODES.values()))

    # Ciclo modelo ⇄ tools: termina cuando el modelo responde sin pedir ninguna.
    node_tool_cycle(
        builder,
        REPLY_NODES[Intent.DATA_QUERY],
        TOOLS_NODE,
        model,
        build_system_prompt(behavior),
        build_query_tools(behavior, catalog, products),
    )
    node_tool_cycle(
        builder,
        REPLY_NODES[Intent.RECOMMENDATION],
        RECOMMENDATION_TOOLS_NODE,
        model,
        build_recommendation_prompt(behavior),
        build_recommendation_tools(behavior, search, products),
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
        builder.add_node(REPLY_NODES[intent], FixedReplyNode(text))
        builder.add_edge(REPLY_NODES[intent], END)

    # La versión del perfil queda como metadato de las llamadas a los modelos, visible en LangSmith.
    return builder.compile().with_config(
        metadata={"profile_version": behavior.policy.version}, recursion_limit=RECURSION_LIMIT
    )
