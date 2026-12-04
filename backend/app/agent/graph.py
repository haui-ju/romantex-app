from langchain_core.language_models import BaseChatModel
from langchain_core.messages import SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.state import CompiledStateGraph

ANSWER_NODE = "answer"

# Provisional: en B9 el prompt pasa a behavior-agent/ y el nodo deja de tener texto en el código.
SYSTEM_PROMPT = (
    "Eres el asistente web de ROMANTEX, una empresa que vende telas. Responde en español, de forma breve y amable."
)


def build_graph(model: BaseChatModel) -> CompiledStateGraph:
    """Grafo de un solo nodo (START → answer → END), sin memoria: cada ejecución parte vacía."""

    async def answer(state: MessagesState) -> dict:
        reply = await model.ainvoke([SystemMessage(SYSTEM_PROMPT), *state["messages"]])
        return {"messages": [reply]}

    builder = StateGraph(MessagesState)
    builder.add_node(ANSWER_NODE, answer)
    builder.add_edge(START, ANSWER_NODE)
    builder.add_edge(ANSWER_NODE, END)
    return builder.compile()
