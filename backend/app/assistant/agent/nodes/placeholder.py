from langchain_core.messages import AIMessage

from ..state import AgentState


class PlaceholderNode:
    """Nodo de relleno: responde siempre lo mismo hasta que su camino tenga contenido propio."""

    def __init__(self, text: str) -> None:
        self._text = text

    async def __call__(self, state: AgentState) -> dict:
        return {"messages": [AIMessage(self._text)]}
