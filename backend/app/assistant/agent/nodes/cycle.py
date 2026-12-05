from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from .model import ModelNode


def node_tool_cycle(
    builder: StateGraph,
    name: str,
    tools_name: str,
    model: BaseChatModel,
    prompt: str,
    tools: list[BaseTool],
    history_messages: int,
    next_node: str,
    lookup_first: str | None = None,
) -> None:
    """Un camino con modelo y su ToolNode propio, para que ninguno vea las tools del otro.

    El ciclo termina cuando el modelo responde sin pedir ninguna tool, y sigue en `next_node`.
    """
    builder.add_node(name, ModelNode(name, model, tools, prompt, history_messages, lookup_first))
    builder.add_node(tools_name, ToolNode(tools))
    # tools_condition devuelve "tools" o END; "tools" se traduce al nodo de este camino.
    builder.add_conditional_edges(name, tools_condition, {"tools": tools_name, END: next_node})
    builder.add_edge(tools_name, name)
