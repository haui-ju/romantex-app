from .models import Behavior


def build_system_prompt(behavior: Behavior) -> str:
    """Prompt del sistema: el texto del .md y, debajo, las reglas de la política como viñetas, en orden."""
    rules = behavior.policy.rules
    if not rules:
        return behavior.system_prompt
    bullets = "\n".join(f"- {rule}" for rule in rules)
    return f"{behavior.system_prompt}\n\nReglas:\n{bullets}"
