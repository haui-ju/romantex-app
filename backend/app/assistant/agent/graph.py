from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from ..behavior import Behavior, build_recommendation_prompt, build_system_prompt
from ..intent import Intent
from ..products import ProductService
from ..search import SearchService
from ..tools import CatalogService, build_query_tools, build_recommendation_tools
from .nodes import ClassifyNode, IntentClassifier, ModelNode, PlaceholderNode
from .state import AgentState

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
# La ejecución más larga permitida son 2 pasos (clasificar y redactar) más 2 por ronda (tool y volver a redactar);
# LangGraph exige que el límite supere en uno a los pasos.
RECURSION_LIMIT = 3 + 2 * MAX_TOOL_ROUNDS


def _add_tool_cycle(
    builder: StateGraph, name: str, tools_name: str, model: BaseChatModel, prompt: str, tools: list[BaseTool]
) -> None:
    """Un camino con modelo y su ToolNode propio, para que ninguno vea las tools del otro."""
    builder.add_node(name, ModelNode(model.bind_tools(tools), prompt))
    builder.add_node(tools_name, ToolNode(tools))
    # tools_condition devuelve "tools" o END; "tools" se traduce al nodo de este camino.
    builder.add_conditional_edges(name, tools_condition, {"tools": tools_name, END: END})
    builder.add_edge(tools_name, name)


def build_graph(
    classifier: IntentClassifier,
    model: BaseChatModel,
    behavior: Behavior,
    catalog: CatalogService | None = None,
    search: SearchService | None = None,
    products: ProductService | None = None,
) -> CompiledStateGraph:
    """START → classify → un camino según la intención → END, sin memoria: cada ejecución parte vacía.

    Los caminos de consulta y recomendación redactan con `model` y pueden dar vueltas por sus tools (cada uno las
    suyas); los demás responden un texto fijo.
    Los textos y el prompt llegan desde behavior-agent/ (ver app/assistant/behavior); el grafo no tiene texto propio.
    """
    messages = behavior.policy.messages

    builder = StateGraph(AgentState)
    builder.add_node(CLASSIFY_NODE, ClassifyNode(classifier, messages.understanding_status))
    builder.add_edge(START, CLASSIFY_NODE)
    builder.add_conditional_edges(CLASSIFY_NODE, lambda state: REPLY_NODES[state["intent"]], list(REPLY_NODES.values()))

    # Ciclo modelo ⇄ tools: termina cuando el modelo responde sin pedir ninguna.
    _add_tool_cycle(
        builder,
        REPLY_NODES[Intent.DATA_QUERY],
        TOOLS_NODE,
        model,
        build_system_prompt(behavior),
        build_query_tools(behavior, catalog, products),
    )
    _add_tool_cycle(
        builder,
        REPLY_NODES[Intent.RECOMMENDATION],
        RECOMMENDATION_TOOLS_NODE,
        model,
        build_recommendation_prompt(behavior),
        build_recommendation_tools(behavior, search, products),
    )

    for intent, text in messages.placeholder_replies.items():
        builder.add_node(REPLY_NODES[intent], PlaceholderNode(text))
        builder.add_edge(REPLY_NODES[intent], END)

    # La versión del perfil queda como metadato de las llamadas a los modelos, visible en LangSmith.
    return builder.compile().with_config(
        metadata={"profile_version": behavior.policy.version}, recursion_limit=RECURSION_LIMIT
    )
