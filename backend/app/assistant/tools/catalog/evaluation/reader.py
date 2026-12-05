from pathlib import Path

import yaml
from pydantic import ValidationError

from .....common.settings import BACKEND_DIR
from .....common.validation import describe_errors
from .errors import InvalidSqlCases
from .models import SqlCases

DEFAULT_CASES_FILE = BACKEND_DIR / "evals" / "sql-cases.yaml"


def load_cases(path: Path = DEFAULT_CASES_FILE) -> SqlCases:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise InvalidSqlCases(f"Falta {path.name} en {path.parent}.") from error
    except yaml.YAMLError as error:
        raise InvalidSqlCases(f"{path.name} no es un YAML válido: {error}") from error
    try:
        return SqlCases.model_validate(data)
    except ValidationError as error:
        raise InvalidSqlCases(f"{path.name} es inválido: {describe_errors(error)}.") from error
