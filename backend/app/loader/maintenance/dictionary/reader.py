from pathlib import Path

import yaml
from pydantic import ValidationError

from ...errors import InvalidDictionary
from .models import ExampleDefinition, ExamplesFile, TableDefinition

DICTIONARY_DIR = Path(__file__).resolve().parents[4] / "dictionary"


def _load_yaml(path: Path) -> object:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise InvalidDictionary(f"{path.name}: no se pudo leer ({error})") from error


def read_tables(directory: Path) -> list[TableDefinition]:
    """Lee una definición por archivo y exige que el nombre del archivo sea `<esquema>.<tabla>.yaml`."""
    paths = sorted((directory / "tables").glob("*.yaml"))
    if not paths:
        raise InvalidDictionary(f"no hay definiciones en {directory / 'tables'}")
    tables = []
    for path in paths:
        try:
            table = TableDefinition.model_validate(_load_yaml(path))
        except ValidationError as error:
            raise InvalidDictionary(f"{path.name}: {_first_problem(error)}") from error
        if path.stem != table.qualified_name:
            raise InvalidDictionary(f"{path.name}: el archivo debe llamarse {table.qualified_name}.yaml")
        tables.append(table)
    return tables


def read_examples(directory: Path) -> list[ExampleDefinition]:
    path = directory / "examples.yaml"
    try:
        return ExamplesFile.model_validate(_load_yaml(path)).examples
    except ValidationError as error:
        raise InvalidDictionary(f"{path.name}: {_first_problem(error)}") from error


def _first_problem(error: ValidationError) -> str:
    problem = error.errors()[0]
    location = ".".join(str(part) for part in problem["loc"])
    return f"{location}: {problem['msg']}"
