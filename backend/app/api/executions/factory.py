from collections.abc import Awaitable, Callable
from functools import partial

from ...common.settings import ServerSettings
from .models import Execution
from .repository import insert_execution

SaveExecution = Callable[[int, Execution], Awaitable[None]]


def build_executions(settings: ServerSettings) -> SaveExecution | None:
    """La función que guarda cada ejecución, o None si falta la base o FAKE_LLM está encendido: no se guarda."""
    if settings.fake_llm:
        return None
    database_url = settings.app_database_url.get_secret_value()
    if not database_url:
        return None  # el historial ya avisó que falta DATABASE_URL_APP
    return partial(insert_execution, database_url)
