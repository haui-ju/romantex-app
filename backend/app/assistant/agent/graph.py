from langchain_core.language_models import BaseChatModel
from langchain_core.messages import SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.state import CompiledStateGraph

ANSWER_NODE = "answer"


def build_graph(model: BaseChatModel, system_prompt: str, profile_version: int | None = None) -> CompiledStateGraph:
    """Grafo de un solo nodo (START → answer → END), sin memoria: cada ejecución parte vacía.

    El prompt llega ya construido desde behavior-agent/ (ver app/behavior); el grafo no tiene texto propio.
    """

    # La versión del perfil queda como metadato de la llamada al modelo, visible en LangSmith.
    traced_model = model.with_config(metadata={"profile_version": profile_version})

    async def answer(state: MessagesState) -> dict:
        reply = await traced_model.ainvoke([SystemMessage(system_prompt), *state["messages"]])
        return {"messages": [reply]}

    builder = StateGraph(MessagesState)
    builder.add_node(ANSWER_NODE, answer)
    builder.add_edge(START, ANSWER_NODE)
    builder.add_edge(ANSWER_NODE, END)
    return builder.compile()
