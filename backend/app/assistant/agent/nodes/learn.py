import logging
from typing import Protocol

from ..state import AgentState

logger = logging.getLogger("app.agent")


class PreferenceUpdater(Protocol):
    async def update(self, saved: list[str], message: str) -> list[str]: ...


class LearnNode:
    """Último paso de consulta y recomendación: guarda en el estado lo que el cliente declaró de sí mismo."""

    def __init__(self, extractor: PreferenceUpdater) -> None:
        self._extractor = extractor

    async def __call__(self, state: AgentState) -> dict:
        # El mensaje del cliente es el último HumanMessage: tras la respuesta hay mensajes de la IA y de tools.
        human = next(message for message in reversed(state["messages"]) if message.type == "human")
        try:
            return {"preferences": await self._extractor.update(state.get("preferences", []), human.text)}
        except Exception:
            # La respuesta ya salió: aprender es un extra y no debe convertirla en error.
            logger.exception("falló la extracción de preferencias; se conservan las anteriores")
            return {}
