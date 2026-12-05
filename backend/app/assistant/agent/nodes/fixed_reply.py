from langchain_core.messages import AIMessage, RemoveMessage

from ..state import AgentState


class FixedReplyNode:
    """Responde siempre el mismo texto, sin modelo: no hay entrada del cliente que lo cambie.

    Con `forget_input` quita del estado el mensaje del cliente: lo rechazado no vuelve a llegar a ningún modelo.
    """

    def __init__(self, text: str, forget_input: bool = False) -> None:
        self._text = text
        self._forget_input = forget_input

    async def __call__(self, state: AgentState) -> dict:
        forgotten = [RemoveMessage(id=state["messages"][-1].id)] if self._forget_input else []  # type: ignore[arg-type]
        return {"messages": [*forgotten, AIMessage(self._text)]}
