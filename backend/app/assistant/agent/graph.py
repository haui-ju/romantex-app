from typing import Protocol

from langchain_core.messages import AIMessage
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from ..behavior.models import Messages
from ..classifier.models import Intent
from .progress import Progress
from .state import AgentState

CLASSIFY_NODE = "classify"
# Un camino por intención; estos nombres son los que se ven en LangSmith y en Studio.
REPLY_NODES = {
    Intent.DATA_QUERY: "data_query",
    Intent.RECOMMENDATION: "recommendation",
    Intent.CONTACT: "contact",
    Intent.OFF_TOPIC: "off_topic",
}


class IntentClassifier(Protocol):
    async def classify(self, message: str) -> Intent: ...


class _FixedReply:
    """Nodo de relleno: responde siempre lo mismo hasta que su camino tenga contenido propio."""

    def __init__(self, text: str) -> None:
        self._text = text

    async def __call__(self, state: AgentState) -> dict:
        return {"messages": [AIMessage(self._text)]}


def build_graph(
    classifier: IntentClassifier, messages: Messages, profile_version: int | None = None
) -> CompiledStateGraph:
    """START → classify → un camino según la intención → END, sin memoria: cada ejecución parte vacía.

    Los textos llegan desde behavior-agent/ (ver app/assistant/behavior); el grafo no tiene texto propio.
    """

    async def classify(state: AgentState) -> dict:
        # El aviso sale antes de llamar al modelo: el cliente ve avance mientras espera.
        get_stream_writer()(Progress(label=messages.understanding_status))
        return {"intent": await classifier.classify(state["messages"][-1].text)}

    builder = StateGraph(AgentState)
    builder.add_node(CLASSIFY_NODE, classify)
    builder.add_edge(START, CLASSIFY_NODE)
    for intent, node in REPLY_NODES.items():
        builder.add_node(node, _FixedReply(messages.placeholder_replies[intent]))
        builder.add_edge(node, END)
    builder.add_conditional_edges(CLASSIFY_NODE, lambda state: REPLY_NODES[state["intent"]], list(REPLY_NODES.values()))
    # La versión del perfil queda como metadato de las llamadas al modelo, visible en LangSmith.
    return builder.compile().with_config(metadata={"profile_version": profile_version})
