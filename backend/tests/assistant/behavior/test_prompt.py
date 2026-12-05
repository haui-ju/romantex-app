from app.assistant.behavior.models import Behavior
from app.assistant.behavior.prompt import build_recommendation_prompt, build_system_prompt

from ...support.behavior import actions, messages


def behavior(rules: list[str]) -> Behavior:
    return Behavior.model_validate(
        {
            "system_prompt": "Eres un asistente.",
            "classifier_prompt": "Clasificas mensajes.",
            "sql_prompt": "Clasificas mensajes.",
            "recommendation_prompt": "Recomiendas telas.",
            "contact_prompt": "Resumes consultas.",
            "preferences_prompt": "Extraes preferencias.",
            "policy": {
                "version": 1,
                "limits": {"max_message_chars": 10},
                "rules": rules,
                "messages": messages(),
            },
            "actions": actions(),
        }
    )


def test_rules_are_appended_as_bullets_in_order():
    prompt = build_system_prompt(behavior(["Primera.", "Segunda."]))
    assert prompt == "Eres un asistente.\n\nReglas:\n- Primera.\n- Segunda."


def test_without_rules_the_prompt_is_only_the_file():
    assert build_system_prompt(behavior([])) == "Eres un asistente."


def test_the_recommendation_prompt_carries_the_same_rules():
    prompt = build_recommendation_prompt(behavior(["Primera."]))
    assert prompt == "Recomiendas telas.\n\nReglas:\n- Primera."
