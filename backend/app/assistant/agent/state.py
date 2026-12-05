from langgraph.graph import MessagesState
from typing_extensions import TypedDict

from ..intent import Intent


class AgentInput(TypedDict):
    """Lo único que se envía al grafo: el mensaje del cliente (el resto lo anotan los nodos)."""

    messages: list


class AgentState(MessagesState):
    """Lo que viaja entre nodos: los mensajes, si la moderación rechazó el mensaje y la intención del camino."""

    flagged: bool
    intent: Intent
    # Lo que el cliente dijo de sí mismo; se guarda en la memoria y llega al modelo como datos.
    preferences: list[str]
