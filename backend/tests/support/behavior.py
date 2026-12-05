from app.assistant.behavior.actions import ActionDefinition, ActionParam
from app.assistant.behavior.models import FIXED_REPLY_INTENTS, Behavior, Limits, Messages, Policy


def messages() -> Messages:
    """Textos mínimos de la política, con una respuesta distinta por camino fijo."""
    return Messages(
        model_error="Texto-de-error-de-la-politica",
        understanding_status="Pensando…",
        querying_status="Consultando…",
        searching_status="Buscando…",
        contact_status="Preparando…",
        contact_reply="Te paso con un asesor.",
        contact_button="Hablar con un asesor",
        contact_unavailable="No puedo derivar ahora.",
        moderated_reply="Texto-de-moderacion",
        fixed_replies={intent: f"Respuesta de {intent.value}" for intent in FIXED_REPLY_INTENTS},
    )


def actions() -> list[ActionDefinition]:
    return [
        ActionDefinition(id="hello", label="Saludar", prompt="Hola", when="Para saludar."),
        ActionDefinition(
            id="buy",
            label="Comprar {meters} m de {fabric}",
            prompt="Quiero {meters} metros de {fabric}",
            when="Para comprar.",
            params=[
                ActionParam(name="meters", type="number", description="Metros"),
                ActionParam(name="fabric", type="text", description="Tela"),
            ],
        ),
    ]


def behavior(version: int = 1) -> Behavior:
    return Behavior(
        system_prompt="Eres un asistente.",
        classifier_prompt="Clasificas mensajes.",
        sql_prompt="Escribes SQL.",
        recommendation_prompt="Recomiendas telas.",
        contact_prompt="Resumes consultas.",
        preferences_prompt="Extraes preferencias.",
        actions=actions(),
        policy=Policy(version=version, limits=Limits(max_message_chars=10), messages=messages()),
    )
