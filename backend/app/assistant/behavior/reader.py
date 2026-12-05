import re
from pathlib import Path

import yaml
from pydantic import BaseModel, ValidationError

from ...common.settings import BACKEND_DIR
from ...common.validation import describe_errors
from .actions import ActionCatalog
from .errors import InvalidBehavior
from .models import Behavior, Policy

DEFAULT_BEHAVIOR_DIR = BACKEND_DIR / "behavior-agent"
PROMPT_FILE = "system-prompt.md"
CLASSIFIER_PROMPT_FILE = "classifier-prompt.md"
SQL_PROMPT_FILE = "sql-prompt.md"
RECOMMENDATION_PROMPT_FILE = "recommendation-prompt.md"
CONTACT_PROMPT_FILE = "contact-prompt.md"
PREFERENCES_PROMPT_FILE = "preferences-prompt.md"
_HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
POLICY_FILE = "policy.yaml"
ACTIONS_FILE = "actions.yaml"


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


def _read_yaml[Model: BaseModel](directory: Path, name: str, model: type[Model]) -> Model:
    try:
        data = yaml.safe_load(_read_text(directory, name))
    except yaml.YAMLError as error:
        raise InvalidBehavior(f"{name} no es un YAML válido: {error}") from error
    try:
        return model.model_validate(data)
    except ValidationError as error:
        raise InvalidBehavior(f"{name} es inválido: {describe_errors(error)}.") from error


def load_behavior(directory: Path = DEFAULT_BEHAVIOR_DIR) -> Behavior:
    """Lee y valida los archivos de behavior-agent/; si algo está mal, falla con un mensaje claro."""
    return Behavior(
        system_prompt=_read_prompt(directory, PROMPT_FILE),
        classifier_prompt=_read_prompt(directory, CLASSIFIER_PROMPT_FILE),
        sql_prompt=_read_prompt(directory, SQL_PROMPT_FILE),
        recommendation_prompt=_read_prompt(directory, RECOMMENDATION_PROMPT_FILE),
        contact_prompt=_read_prompt(directory, CONTACT_PROMPT_FILE),
        preferences_prompt=_read_prompt(directory, PREFERENCES_PROMPT_FILE),
        policy=_read_yaml(directory, POLICY_FILE, Policy),
        actions=_read_yaml(directory, ACTIONS_FILE, ActionCatalog).actions,
    )
