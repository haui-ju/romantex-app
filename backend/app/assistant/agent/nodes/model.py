from langchain_core.language_models import LanguageModelInput
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, trim_messages
from langchain_core.runnables import Runnable

from ...memory import describe_preferences
from ..state import AgentState


class ModelNode:
    """Un camino con modelo: responde, o pide una tool y vuelve a entrar con su resultado.

    Consulta y recomendación son el mismo nodo con distinto prompt y distintas tools.
    """

    def __init__(
        self, model: Runnable[LanguageModelInput, AIMessage], system_prompt: str, history_messages: int = 10
    ) -> None:
        # `model` ya llega con las tools enlazadas.
        self._model = model
        self._system_prompt = system_prompt
        self._history_messages = history_messages

    async def __call__(self, state: AgentState) -> dict:
        # El estado guarda toda la conversación; al modelo solo van los últimos mensajes, desde uno del cliente
        # (así no queda un resultado de tool sin su petición).
        recent = trim_messages(
            state["messages"],
            max_tokens=self._history_messages,
            token_counter=len,
            strategy="last",
            start_on="human",
        )
        # Las preferencias son datos del cliente: van aparte, nunca dentro del prompt del sistema.
        known = describe_preferences(state.get("preferences", []))
        data = [HumanMessage(known)] if known else []
        # El prompt se antepone en cada llamada y no se guarda en el estado.
        reply = await self._model.ainvoke([SystemMessage(self._system_prompt), *data, *recent])
        return {"messages": [reply]}
