from app.assistant.classifier.evaluation.models import CaseResult, EvalCase, EvaluationResult
from app.assistant.classifier.evaluation.report import format_report
from app.assistant.classifier.models import Intent

CASE = EvalCase(phrase="Cotización", expected=Intent.CONTACT)


def report(*results: CaseResult) -> str:
    return format_report(EvaluationResult(results=list(results)), "modelo-r", 3)


def test_identifies_the_run_and_gives_the_scores():
    hit = CaseResult(case=CASE, obtained=Intent.CONTACT)
    text = report(*[hit] * 36, *[CaseResult(case=CASE, obtained=Intent.DATA_QUERY)] * 4)
    assert "Modelo: modelo-r · versión del perfil: 3" in text
    assert "Acierto global: 36/40 (90.0 %)" in text
    assert "contacto       36/40 (90.0 %)" in text
    assert "consulta       sin frases" in text


def test_lists_each_mistake():
    text = report(CaseResult(case=CASE, obtained=Intent.DATA_QUERY))
    assert "«Cotización» · esperada: contacto · obtenida: consulta" in text
    assert "fallaron" not in text


def test_says_when_there_are_no_mistakes():
    assert "Sin frases mal clasificadas." in report(CaseResult(case=CASE, obtained=Intent.CONTACT))


def test_lists_failed_calls_apart():
    text = report(CaseResult(case=CASE, failure="TimeoutError"))
    assert "Llamadas que fallaron (1)" in text and "«Cotización» · TimeoutError" in text
