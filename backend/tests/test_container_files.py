"""El Dockerfile y el .dockerignore: lo que no debe romperse sin darse cuenta. No construye nada ni necesita Docker."""

import re
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]


def dockerfile_lines(text: str | None = None) -> list[str]:
    content = text if text is not None else (BACKEND / "Dockerfile").read_text()
    return [line.strip() for line in content.splitlines() if line.strip() and not line.strip().startswith("#")]


def ignore_rules(text: str | None = None) -> list[str]:
    content = text if text is not None else (BACKEND / ".dockerignore").read_text()
    return [line.strip() for line in content.splitlines() if line.strip() and not line.strip().startswith("#")]


def runs_as_root(lines: list[str]) -> bool:
    """La imagen corre como root si no hay USER o el último USER es root (o uid 0)."""
    users = [line.split(maxsplit=1)[1].strip() for line in lines if line.upper().startswith("USER ")]
    return not users or users[-1].split(":")[0] in {"root", "0"}


def copies_the_env_file(lines: list[str]) -> bool:
    return any(re.match(r"(COPY|ADD)\b.*(\s|/)\.env\b", line, re.IGNORECASE) for line in lines)


def allows_only_what_the_server_needs(rules: list[str]) -> bool:
    """Lista de permitidos: empieza en `*` y nada vuelve a permitir secretos ni pruebas."""
    forbidden = {"!.env", "!tests", "!tests/", "!evals", "!evals/", "!db", "!db/", "!openspec", "!openspec/", "!*"}
    return bool(rules) and rules[0] == "*" and not forbidden & set(rules)


def test_the_image_does_not_run_as_root():
    assert not runs_as_root(dockerfile_lines())


def test_the_image_declares_its_health_check_and_how_to_start():
    lines = dockerfile_lines()
    assert any(line.startswith("HEALTHCHECK") for line in lines)
    assert any(line.startswith("CMD") and "app.main:app" in line for line in lines)


def test_the_env_file_is_never_copied_and_the_ignore_file_is_an_allow_list():
    assert not copies_the_env_file(dockerfile_lines())
    assert allows_only_what_the_server_needs(ignore_rules())


def test_the_dependencies_come_from_the_lock_file_without_the_dev_group():
    assert any("uv sync" in line and "--frozen" in line and "--no-dev" in line for line in dockerfile_lines())


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("FROM python:3.12-slim\nCMD x", True),  # sin USER
        ("FROM python:3.12-slim\nUSER root", True),
        ("FROM python:3.12-slim\nUSER app\nUSER root", True),  # cuenta el último
        ("FROM python:3.12-slim\nUSER 0:0", True),
        ("FROM python:3.12-slim\nUSER app", False),
    ],
)
def test_the_root_check_catches_the_usual_mistakes(text, expected):
    assert runs_as_root(dockerfile_lines(text)) is expected


def test_the_checks_fail_when_the_files_are_broken():
    assert copies_the_env_file(dockerfile_lines("COPY .env /app/.env"))
    assert copies_the_env_file(dockerfile_lines("COPY . ./\nCOPY --chown=app .env ."))
    assert not allows_only_what_the_server_needs(ignore_rules("*\n!app/\n!.env"))
    assert not allows_only_what_the_server_needs(ignore_rules("__pycache__\n!app/"))
    assert not allows_only_what_the_server_needs(ignore_rules("*\n!tests/"))
