from app.assistant.behavior.models import PLACEHOLDER_INTENTS, Behavior, Limits, Messages, Policy


def messages() -> Messages:
    """Textos mínimos de la política, con una respuesta distinta por camino de relleno."""
    return Messages(
        model_error="Texto-de-error-de-la-politica",
        understanding_status="Pensando…",
        placeholder_replies={intent: f"Respuesta de {intent.value}" for intent in PLACEHOLDER_INTENTS},
    )


def behavior(version: int = 1) -> Behavior:
    return Behavior(
        system_prompt="Eres un asistente.",
        classifier_prompt="Clasificas mensajes.",
        policy=Policy(version=version, limits=Limits(max_message_chars=10), messages=messages()),
    )
