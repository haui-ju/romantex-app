import re
from pathlib import Path

import yaml
from pydantic import ValidationError
from pydantic_core import ErrorDetails

from ...common.settings import BACKEND_DIR
from .errors import InvalidBehavior
from .models import Behavior, Policy

DEFAULT_BEHAVIOR_DIR = BACKEND_DIR / "behavior-agent"
PROMPT_FILE = "system-prompt.md"
CLASSIFIER_PROMPT_FILE = "classifier-prompt.md"
_HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
POLICY_FILE = "policy.yaml"


# Textos en español para los errores de validación más comunes; el resto usa el mensaje de Pydantic.
_ERROR_TEXTS = {
    "extra_forbidden": "clave no permitida",
    "missing": "falta este campo",
    "string_too_short": "no puede estar vacío",
    "greater_than": "debe ser mayor que {gt}",
    "less_than_equal": "debe ser como máximo {le}",
    "int_parsing": "debe ser un número entero",
    "string_type": "debe ser texto",
    "list_type": "debe ser una lista",
    "dict_type": "debe ser un bloque con claves",
    "model_type": "debe ser un bloque con claves",
}


def _describe(item: ErrorDetails) -> str:
    where = ".".join(str(part) for part in item["loc"]) or "(raíz)"
    template = _ERROR_TEXTS.get(item["type"])
    text = template.format(**item.get("ctx", {})) if template else item["msg"]
    return f"{where}: {text}"


def _read_text(directory: Path, name: str) -> str:
    path = directory / name
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise InvalidBehavior(f"Falta {name} en {directory}.") from error


def _read_prompt(directory: Path, name: str) -> str:
    # Los comentarios HTML son notas para quien edita el archivo: no se envían al modelo.
    text = _HTML_COMMENT.sub("", _read_text(directory, name)).strip()
    if not text:
        raise InvalidBehavior(f"{name} está vacío: escribe el prompt.")
    return text


def _read_policy(directory: Path) -> Policy:
    try:
        data = yaml.safe_load(_read_text(directory, POLICY_FILE))
    except yaml.YAMLError as error:
        raise InvalidBehavior(f"{POLICY_FILE} no es un YAML válido: {error}") from error
    try:
        return Policy.model_validate(data)
    except ValidationError as error:
        problems = "; ".join(_describe(item) for item in error.errors())
        raise InvalidBehavior(f"{POLICY_FILE} es inválido: {problems}.") from error


def load_behavior(directory: Path = DEFAULT_BEHAVIOR_DIR) -> Behavior:
    """Lee y valida los archivos de behavior-agent/; si algo está mal, falla con un mensaje claro."""
    return Behavior(
        system_prompt=_read_prompt(directory, PROMPT_FILE),
        classifier_prompt=_read_prompt(directory, CLASSIFIER_PROMPT_FILE),
        policy=_read_policy(directory),
    )
