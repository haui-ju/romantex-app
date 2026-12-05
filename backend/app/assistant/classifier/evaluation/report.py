from ...intent import Intent
from .models import EvaluationResult


def _score(result: EvaluationResult) -> str:
    # Un conjunto pequeño puede no traer ninguna frase de una intención.
    if not result.total:
        return "sin frases"
    return f"{result.hits}/{result.total} ({100 * result.hits / result.total:.1f} %)"


def format_report(result: EvaluationResult, model: str, profile_version: int) -> str:
    lines = [
        f"Modelo: {model} · versión del perfil: {profile_version}",
        f"Acierto global: {_score(result)}",
        "",
        "Por intención:",
        *(f"  {intent.value:<14} {_score(result.for_intent(intent))}" for intent in Intent),
        "",
    ]
    if result.mistakes:
        lines.append("Errores:")
        lines += [
            f"  «{item.case.phrase}» · esperada: {item.case.expected.value} · obtenida: {item.obtained}"
            for item in result.mistakes
        ]
    else:
        lines.append("Sin frases mal clasificadas.")
    if result.failures:
        lines += ["", f"Llamadas que fallaron ({len(result.failures)}); la medición está incompleta:"]
        lines += [f"  «{item.case.phrase}» · {item.failure}" for item in result.failures]
    return "\n".join(lines)
