"""Las dos reglas que mantienen ordenado a app/assistant (ver PATRON.md): se entra por la puerta de cada paquete
y las dependencias van en un solo sentido."""

import ast

import pytest

from app.common.settings import BACKEND_DIR

ASSISTANT = "app.assistant"
# Un paquete o pieza solo importa los de un nivel menor.
LEVELS = {
    "agent": 4,
    "tools": 3,
    "classifier": 2,
    "catalog": 2,
    "search": 1,
    "products": 1,
    "contact": 1,
    "moderation": 1,
    "memory": 1,
    "sql": 1,
    "behavior": 1,
    "llm": 0,
    "progress": 0,
    "intent": 0,
    "telemetry": 0,
    "cache": 0,
}


def _module_name(path) -> str:
    parts = path.relative_to(BACKEND_DIR).with_suffix("").parts
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


FILES = {_module_name(path): path for path in (BACKEND_DIR / "app").rglob("*.py")}
PACKAGES = {name for name, path in FILES.items() if path.name == "__init__.py"}


def imported_modules(module: str, source: str) -> list[str]:
    """Los módulos que importa `source`, con los imports relativos ya resueltos."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                parts = module.split(".")
                if module not in PACKAGES:
                    parts = parts[:-1]
                parts = parts[: len(parts) - (node.level - 1)]
                base = ".".join([*parts, base] if base else parts)
            for alias in node.names:
                # `from paquete import archivo` es importar el archivo, no un nombre de la puerta.
                submodule = f"{base}.{alias.name}"
                found.append(submodule if submodule in FILES else base)
    return found


def _inside(module: str, package: str) -> bool:
    return module == package or module.startswith(f"{package}.")


TOOLS = f"{ASSISTANT}.tools"
# Lo que una tool puede importar de su propia carpeta: el resto de tools solo lo conecta el registro.
TOOLS_SHARED = {f"{TOOLS}.base"}


def problems(module: str, source: str) -> list[str]:
    found = []
    for target in imported_modules(module, source):
        if not target.startswith(f"{ASSISTANT}."):
            continue
        parts = target.split(".")
        boxes = (".".join(parts[:end]) for end in range(3, len(parts)))
        skipped = next((box for box in boxes if box in PACKAGES and not _inside(module, box)), None)
        if skipped:
            found.append(f"{module} importa {target} sin pasar por la puerta de {skipped}")
        is_a_tool = _inside(module, TOOLS) and module not in (TOOLS, f"{TOOLS}.registry")
        if is_a_tool and _inside(target, TOOLS) and target not in TOOLS_SHARED:
            found.append(f"{module}: una tool no importa otra tool ({target}); las conecta registry.py")
        if module.startswith(f"{ASSISTANT}."):
            source_box, target_box = module.split(".")[2], parts[2]
            if source_box != target_box and LEVELS[source_box] <= LEVELS[target_box]:
                found.append(f"{module}: «{source_box}» no puede importar «{target_box}»")
    return found


def test_the_application_respects_doors_and_levels():
    found = [problem for module, path in FILES.items() for problem in problems(module, path.read_text("utf-8"))]
    assert not found, "\n".join(sorted(found))


@pytest.mark.parametrize(
    ("module", "source", "expected"),
    [
        (
            "app.api.chat.service",
            "from ...assistant.classifier.service import Classifier",
            "puerta de app.assistant.classifier",
        ),
        ("app.assistant.agent.graph", "from ..classifier import service", "puerta de app.assistant.classifier"),
        ("app.assistant.tools.registry", "from ..agent import build_agent", "«tools» no puede importar «agent»"),
        ("app.assistant.behavior.models", "from app.assistant.classifier import Classifier", "«behavior» no puede"),
        (
            "app.assistant.catalog.service",
            "from ..tools import build_query_tools",
            "«catalog» no puede importar «tools»",
        ),
        (
            "app.assistant.tools.search_fabrics",
            "from .show_product_cards import tool_show_product_cards",
            "una tool no importa otra tool",
        ),
    ],
)
def test_each_rule_catches_its_violation(module, source, expected):
    assert any(expected in problem for problem in problems(module, source))


@pytest.mark.parametrize(
    ("module", "source"),
    [
        ("app.assistant.agent.graph", "from ..classifier import build_classifier"),
        ("app.assistant.classifier.service", "from .models import Classification"),
        ("app.assistant.tools.registry", "from ..behavior import Behavior"),
        ("app.assistant.tools.registry", "from .show_actions import tool_show_actions"),
        ("app.assistant.tools.query_catalog", "from .base import announce, guarded"),
        ("app.assistant.tools.query_catalog", "from ..catalog import CatalogService"),
    ],
)
def test_the_allowed_imports_pass(module, source):
    assert problems(module, source) == []
