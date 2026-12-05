from langgraph.graph import MessagesState

from ..classifier.models import Intent


class AgentState(MessagesState):
    """Lo que viaja entre nodos: los mensajes y la intención que decide el camino."""

    intent: Intent
