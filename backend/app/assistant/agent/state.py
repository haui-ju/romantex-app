from langgraph.graph import MessagesState

from ..intent import Intent


class AgentState(MessagesState):
    """Lo que viaja entre nodos: los mensajes, si la moderación rechazó el mensaje y la intención del camino."""

    flagged: bool
    intent: Intent
