from .models import CaseResult


def format_report(results: list[CaseResult], model: str, profile_version: int) -> str:
    hits = sum(result.hit for result in results)
    lines = [
        f"Modelo del SQL: {model} · versión del perfil: {profile_version}",
        f"Acierto: {hits}/{len(results)} ({100 * hits / len(results):.1f} %)",
    ]
    misses = [result for result in results if not result.hit and result.failure is None]
    if misses:
        lines += ["", "Fallos:"]
        for result in misses:
            lines += [f"  «{result.case.question}»", f"    SQL: {result.sql}"]
    unmeasured = [result for result in results if result.failure]
    if unmeasured:
        lines += ["", f"Sin medir ({len(unmeasured)}); la medición está incompleta:"]
        lines += [f"  «{result.case.question}» · {result.failure}" for result in unmeasured]
    return "\n".join(lines)
