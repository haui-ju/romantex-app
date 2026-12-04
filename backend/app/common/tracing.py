import os

from .settings import ServerSettings


def configure_tracing(settings: ServerSettings) -> bool:
    """Enciende las trazas de LangSmith solo si se pidieron y hay clave; devuelve si quedaron encendidas.

    El SDK de LangSmith lee su configuración de os.environ, y pydantic-settings no exporta el .env,
    por eso se copia aquí, y solo cuando el usuario lo pidió.
    """
    api_key = settings.langsmith_api_key.get_secret_value()
    if not (settings.langsmith_tracing and api_key):
        return False
    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ["LANGSMITH_API_KEY"] = api_key
    os.environ["LANGSMITH_PROJECT"] = settings.langsmith_project
    return True
