import logging
from collections.abc import Sequence

from langchain_core.language_models import BaseChatModel, LanguageModelInput
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage, trim_messages
from langchain_core.runnables import Runnable
from langchain_core.tools import BaseTool

from ...memory import describe_preferences
from ...tools import INTERFACE_TOOLS
from ..state import AgentState
from .budget import MAX_DATA_ROUNDS, MAX_ROUNDS, available_tools, turn_usage
from .history import well_formed

logger = logging.getLogger("app.agent")


class ModelNode:
    """Un camino con modelo: responde, o pide una tool y vuelve a entrar con su resultado.

    Consulta y recomendación son el mismo nodo con distinto prompt y distintas tools.
    """

    def __init__(
        self,
        name: str,
        model: BaseChatModel,
        tools: Sequence[BaseTool],
        system_prompt: str,
        history_messages: int = 10,
        lookup_first: str | None = None,
    ) -> None:
        self._name = name
        self._model = model
        self._tools = list(tools)
        self._with_all_tools = model.bind_tools(self._tools)
        self._system_prompt = system_prompt
        self._history_messages = history_messages
        # Con la tool `lookup_first` disponible, la primera llamada de cada mensaje está obligada a averiguar algo:
        # así no se responde sobre el catálogo con lo que quedó en la conversación.
        self._forced = None
        if lookup_first in {tool.name for tool in self._tools}:
            lookups = [tool for tool in self._tools if tool.name not in INTERFACE_TOOLS]
            self._forced = model.bind_tools(lookups, tool_choice="required")

    async def __call__(self, state: AgentState) -> dict:
        messages = well_formed(state["messages"])
        start = max((i for i, message in enumerate(messages) if message.type == "human"), default=0)
        earlier, turn = messages[:start], messages[start:]
        # Las preferencias son datos del cliente: van aparte, nunca dentro del prompt del sistema.
        known = describe_preferences(state.get("preferences", []))
        data = [HumanMessage(known)] if known else []
        # El prompt se antepone en cada llamada y no se guarda en el estado.
        prompt = [SystemMessage(self._system_prompt), *data, *self._recent(earlier, len(turn)), *turn]
        reply = await self._bound(turn).ainvoke(prompt)
        return {"messages": [reply]}

    def _recent(self, earlier: Sequence[BaseMessage], turn_length: int) -> list[BaseMessage]:
        """Lo anterior que cabe junto al turno en curso, que va siempre entero.

        Empieza en un mensaje del cliente: así no queda un resultado de tool sin su petición.
        """
        room = self._history_messages - turn_length
        if room <= 0 or not earlier:
            return []
        return trim_messages(list(earlier), max_tokens=room, token_counter=len, strategy="last", start_on="human")

    def _bound(self, turn: Sequence[BaseMessage]) -> Runnable[LanguageModelInput, AIMessage]:
        """El modelo con las tools que quedan; sin ninguna, no puede pedirlas y tiene que redactar."""
        usage = turn_usage(turn)
        if self._forced is not None and usage.rounds == 0:
            logger.info("%s: llama al modelo; primera ronda, obligado a consultar", self._name)
            return self._forced
        offered = available_tools(self._tools, usage)
        logger.info(
            "%s: llama al modelo; rondas de datos %d/%d, totales %d/%d; ofrece: %s",
            self._name,
            usage.data_rounds,
            MAX_DATA_ROUNDS,
            usage.rounds,
            MAX_ROUNDS,
            ", ".join(tool.name for tool in offered) or "ninguna",
        )
        if len(offered) == len(self._tools):
            return self._with_all_tools
        if offered:
            return self._model.bind_tools(offered)
        return self._model.bind_tools(self._tools, tool_choice="none")
