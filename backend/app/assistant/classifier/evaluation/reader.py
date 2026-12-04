from pathlib import Path

import yaml
from pydantic import ValidationError

from ....common.settings import BACKEND_DIR
from ....common.validation import describe_errors
from .errors import InvalidEvalSet
from .models import EvalSet

DEFAULT_EVAL_FILE = BACKEND_DIR / "evals" / "intent-cases.yaml"


def load_eval_set(path: Path = DEFAULT_EVAL_FILE) -> EvalSet:
    """Lee y valida el archivo de frases antes de gastar una sola llamada al modelo."""
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise InvalidEvalSet(f"Falta {path.name} en {path.parent}.") from error
    except yaml.YAMLError as error:
        raise InvalidEvalSet(f"{path.name} no es un YAML válido: {error}") from error
    try:
        return EvalSet.model_validate(data)
    except ValidationError as error:
        raise InvalidEvalSet(f"{path.name} es inválido: {describe_errors(error)}.") from error
