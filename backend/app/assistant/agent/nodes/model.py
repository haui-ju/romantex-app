from langchain_core.language_models import LanguageModelInput
from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.runnables import Runnable

from ..state import AgentState


class ModelNode:
    """Un camino con modelo: responde, o pide una tool y vuelve a entrar con su resultado.

    Consulta y recomendación son el mismo nodo con distinto prompt y distintas tools.
    """

    def __init__(self, model: Runnable[LanguageModelInput, AIMessage], system_prompt: str) -> None:
        # `model` ya llega con las tools enlazadas.
        self._model = model
        self._system_prompt = system_prompt

    async def __call__(self, state: AgentState) -> dict:
        # El prompt se antepone en cada llamada y no se guarda en el estado.
        reply = await self._model.ainvoke([SystemMessage(self._system_prompt), *state["messages"]])
        return {"messages": [reply]}
