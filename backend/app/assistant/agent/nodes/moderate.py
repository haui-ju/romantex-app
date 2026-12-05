import logging

from ...moderation import ModerationService, ModerationUnavailable
from ..state import AgentState

logger = logging.getLogger("app.agent")


class ModerateNode:
    """Primer paso del grafo con moderación: anota si el mensaje del cliente se rechaza."""

    def __init__(self, moderation: ModerationService) -> None:
        self._moderation = moderation

    async def __call__(self, state: AgentState) -> dict:
        try:
            flagged = await self._moderation.is_flagged(state["messages"][-1].text)
        except ModerationUnavailable:
            # Falla abierta: la moderación es una capa extra y su caída no debe dejar sin servicio al cliente.
            logger.exception("falló la moderación; el mensaje sigue su camino")
            flagged = False
        return {"flagged": flagged}
