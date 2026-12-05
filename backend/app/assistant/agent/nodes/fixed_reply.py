from langchain_core.messages import AIMessage

from ..state import AgentState


class FixedReplyNode:
    """Responde siempre el mismo texto, sin modelo: no hay entrada del cliente que lo cambie."""

    def __init__(self, text: str) -> None:
        self._text = text

    async def __call__(self, state: AgentState) -> dict:
        return {"messages": [AIMessage(self._text)]}
