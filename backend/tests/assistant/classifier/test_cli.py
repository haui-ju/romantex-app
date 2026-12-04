import pytest

from app.assistant.classifier import __main__ as cli
from app.assistant.classifier.service import Classifier
from app.common.settings import ServerSettings

from .fakes import StructuredFakeModel


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch):
    # Sin leer el .env real: así la prueba no toca LangSmith ni depende de tu configuración.
    monkeypatch.setattr(cli, "load_settings", lambda: ServerSettings(_env_file=None))  # type: ignore[call-arg]


def test_prints_one_line_per_phrase(monkeypatch, capsys):
    classifier = Classifier(StructuredFakeModel(reply={"intent": "recomendacion"}), "prompt")
    monkeypatch.setattr(cli, "build_classifier", lambda settings, behavior: classifier)
    assert cli.main(["Algo para un sofá", "Otra frase"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "Algo para un sofá → recomendacion",
        "Otra frase → recomendacion",
    ]


def test_without_configuration_it_explains_and_fails(capsys):
    assert cli.main(["hola"]) == 2
    err = capsys.readouterr().err
    assert "ROUTER_MODEL" in err and "no está configurado" in err


def test_a_broken_behavior_file_is_reported_in_spanish(monkeypatch, capsys):
    from app.assistant.behavior.errors import InvalidBehavior

    def broken():
        raise InvalidBehavior("Falta classifier-prompt.md en /x.")

    monkeypatch.setattr(cli, "load_behavior", broken)
    assert cli.main(["hola"]) == 2
    assert "classifier-prompt.md" in capsys.readouterr().err
