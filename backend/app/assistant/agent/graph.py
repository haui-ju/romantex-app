from langchain_core.language_models import BaseChatModel
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from ..behavior import Behavior, build_system_prompt
from ..intent import Intent
from ..tools import CatalogService, build_tools
from .nodes import ClassifyNode, DataQueryNode, IntentClassifier, PlaceholderNode
from .state import AgentState

CLASSIFY_NODE = "classify"
# Un camino por intención; estos nombres son los que se ven en LangSmith y en Studio.
REPLY_NODES = {
    Intent.DATA_QUERY: "data_query",
    Intent.RECOMMENDATION: "recommendation",
    Intent.CONTACT: "contact",
    Intent.OFF_TOPIC: "off_topic",
}
# tools_condition manda a este nodo cuando el modelo pide una tool.
TOOLS_NODE = "tools"
MAX_TOOL_ROUNDS = 3
# La ejecución más larga permitida son 2 pasos (clasificar y redactar) más 2 por ronda (tool y volver a redactar);
# LangGraph exige que el límite supere en uno a los pasos.
RECURSION_LIMIT = 3 + 2 * MAX_TOOL_ROUNDS


def build_graph(
    classifier: IntentClassifier, model: BaseChatModel, behavior: Behavior, catalog: CatalogService | None = None
) -> CompiledStateGraph:
    """START → classify → un camino según la intención → END, sin memoria: cada ejecución parte vacía.

    El camino de consulta redacta con `model` y puede dar vueltas por las tools; los demás responden un texto fijo.
    Los textos y el prompt llegan desde behavior-agent/ (ver app/assistant/behavior); el grafo no tiene texto propio.
    """
    messages = behavior.policy.messages

    builder = StateGraph(AgentState)
    builder.add_node(CLASSIFY_NODE, ClassifyNode(classifier, messages.understanding_status))
    builder.add_edge(START, CLASSIFY_NODE)
    builder.add_conditional_edges(CLASSIFY_NODE, lambda state: REPLY_NODES[state["intent"]], list(REPLY_NODES.values()))

    # Ciclo modelo ⇄ tools: termina cuando el modelo responde sin pedir ninguna.
    data_query = REPLY_NODES[Intent.DATA_QUERY]
    tools = build_tools(behavior, catalog)
    builder.add_node(data_query, DataQueryNode(model.bind_tools(tools), build_system_prompt(behavior)))
    builder.add_node(TOOLS_NODE, ToolNode(tools))
    builder.add_conditional_edges(data_query, tools_condition)
    builder.add_edge(TOOLS_NODE, data_query)

    for intent, text in messages.placeholder_replies.items():
        builder.add_node(REPLY_NODES[intent], PlaceholderNode(text))
        builder.add_edge(REPLY_NODES[intent], END)

    # La versión del perfil queda como metadato de las llamadas a los modelos, visible en LangSmith.
    return builder.compile().with_config(
        metadata={"profile_version": behavior.policy.version}, recursion_limit=RECURSION_LIMIT
    )
