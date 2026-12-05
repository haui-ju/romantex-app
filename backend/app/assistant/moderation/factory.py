import logging

from openai import AsyncOpenAI

from ...common.settings import ServerSettings
from .service import ModerationService

logger = logging.getLogger("app.moderation")


def build_moderation(settings: ServerSettings) -> ModerationService | None:
    """La moderación de la entrada, o None si está apagada o falta la clave (el agente arranca igual)."""
    if settings.fake_llm or not settings.moderation_model:
        return None
    api_key = settings.openai_api_key.get_secret_value()
    if not api_key:
        logger.warning("Sin moderación de la entrada: falta OPENAI_API_KEY")
        return None
    client = AsyncOpenAI(api_key=api_key)
    model = settings.moderation_model

    async def check(text: str) -> bool:
        response = await client.moderations.create(model=model, input=text)
        return response.results[0].flagged

    return ModerationService(check)
