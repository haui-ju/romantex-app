from app.assistant.behavior.models import Messages
from app.assistant.classifier.models import Intent


def messages() -> Messages:
    """Textos mínimos de la política, con una respuesta distinta por intención."""
    return Messages(
        model_error="Texto-de-error-de-la-politica",
        understanding_status="Pensando…",
        placeholder_replies={intent: f"Respuesta de {intent.value}" for intent in Intent},
    )
