import pytest

from app.assistant.behavior.errors import InvalidBehavior
from app.assistant.behavior.reader import load_behavior
from app.common.settings import ServerSettings
from app.main import create_app


def test_create_app_fails_when_a_behavior_file_is_broken(tmp_path, monkeypatch):
    (tmp_path / "system-prompt.md").write_text("Eres un asistente.", encoding="utf-8")
    (tmp_path / "classifier-prompt.md").write_text("Clasificas mensajes.", encoding="utf-8")
    (tmp_path / "sql-prompt.md").write_text("Escribes SQL.", encoding="utf-8")
    (tmp_path / "recommendation-prompt.md").write_text("Recomiendas.", encoding="utf-8")
    (tmp_path / "contact-prompt.md").write_text("Resumes.", encoding="utf-8")
    (tmp_path / "preferences-prompt.md").write_text("Extraes.", encoding="utf-8")
    (tmp_path / "policy.yaml").write_text(
        ("version: 1\nlimits:\n  max_message_chars: 10\nclave_rara: 1\n"),
        encoding="utf-8",
    )
    monkeypatch.setattr("app.main.load_behavior", lambda: load_behavior(tmp_path))
    settings = ServerSettings(_env_file=None, FAKE_LLM=True)  # type: ignore[call-arg]
    with pytest.raises(InvalidBehavior, match=r"policy\.yaml"):
        create_app(settings)


def test_create_app_fails_when_the_classifier_prompt_is_missing(tmp_path, monkeypatch):
    (tmp_path / "system-prompt.md").write_text("Eres un asistente.", encoding="utf-8")
    (tmp_path / "policy.yaml").write_text(
        "version: 1\nlimits:\n  max_message_chars: 10\nmessages:\n  model_error: x\n", encoding="utf-8"
    )
    monkeypatch.setattr("app.main.load_behavior", lambda: load_behavior(tmp_path))
    settings = ServerSettings(_env_file=None, FAKE_LLM=True)  # type: ignore[call-arg]
    with pytest.raises(InvalidBehavior, match="classifier-prompt.md"):
        create_app(settings)
