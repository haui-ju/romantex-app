from .models import Behavior


def _with_rules(prompt: str, behavior: Behavior) -> str:
    """El texto del .md y, debajo, las reglas de la política como viñetas, en orden."""
    rules = behavior.policy.rules
    if not rules:
        return prompt
    bullets = "\n".join(f"- {rule}" for rule in rules)
    return f"{prompt}\n\nReglas:\n{bullets}"


def build_system_prompt(behavior: Behavior) -> str:
    """Prompt del camino de consulta."""
    return _with_rules(behavior.system_prompt, behavior)


def build_recommendation_prompt(behavior: Behavior) -> str:
    """Prompt del camino de recomendación: las mismas reglas firmes que el de consulta."""
    return _with_rules(behavior.recommendation_prompt, behavior)
