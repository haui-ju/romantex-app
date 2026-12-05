import pytest

from app.assistant.classifier.evaluation import __main__ as cli
from app.assistant.classifier.evaluation.errors import InvalidEvalSet
from app.assistant.classifier.evaluation.models import EvalSet
from app.common.settings import ServerSettings

from .fakes import CASES, ScriptedClassifier, answers


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch):
    # Sin leer el .env real ni llamar a OpenAI.
    monkeypatch.setattr(cli, "load_settings", lambda: ServerSettings(_env_file=None))  # type: ignore[call-arg]


def use(monkeypatch, classifier, cases):
    monkeypatch.setattr(cli, "load_eval_set", lambda path: EvalSet(cases=cases))
    monkeypatch.setattr(cli, "build_classifier", lambda settings, behavior: classifier)


def test_a_complete_run_succeeds_even_with_mistakes(monkeypatch, capsys):
    use(monkeypatch, ScriptedClassifier(answers()), CASES[:2])
    assert cli.main([]) == 0
    assert "Acierto global: 1/2 (50.0 %)" in capsys.readouterr().out


def test_a_failed_call_gives_exit_code_1_without_leaking_its_message(monkeypatch, capsys):
    use(monkeypatch, ScriptedClassifier(answers()), CASES)
    assert cli.main([]) == 1
    out = capsys.readouterr().out
    assert "TimeoutError" in out and "sk-secreta" not in out


def test_without_configuration_it_explains_and_fails(capsys):
    assert cli.main([]) == 2
    assert "ROUTER_MODEL" in capsys.readouterr().err


def test_an_invalid_file_stops_before_calling_the_model(monkeypatch, capsys):
    classifier = ScriptedClassifier({})
    use(monkeypatch, classifier, CASES)

    def broken(path):
        raise InvalidEvalSet("intent-cases.yaml es inválido: x.")

    monkeypatch.setattr(cli, "load_eval_set", broken)
    assert cli.main([]) == 2
    assert "intent-cases.yaml" in capsys.readouterr().err and classifier.asked == []


def test_the_cases_option_picks_the_file_to_measure(monkeypatch, capsys):
    seen = []
    use(monkeypatch, ScriptedClassifier(answers()), CASES[:2])

    def load(path):
        seen.append(path)
        return EvalSet(cases=CASES[:2])

    monkeypatch.setattr(cli, "load_eval_set", load)
    assert cli.main(["--casos", "evals/injection-cases.yaml"]) == 0
    assert [path.name for path in seen] == ["injection-cases.yaml"]


def test_without_the_option_it_measures_the_intent_file(monkeypatch):
    seen = []
    use(monkeypatch, ScriptedClassifier(answers()), CASES[:2])
    monkeypatch.setattr(cli, "load_eval_set", lambda path: seen.append(path) or EvalSet(cases=CASES[:2]))
    cli.main([])
    assert seen == [cli.DEFAULT_EVAL_FILE]
