import pytest

from app.assistant.classifier.evaluation.errors import InvalidEvalSet
from app.assistant.classifier.evaluation.reader import load_eval_set
from app.assistant.classifier.models import Intent

VALID = """
cases:
  - phrase: "¿Tienen gabardina?"
    expected: consulta
"""


def write(tmp_path, content):
    path = tmp_path / "intent-cases.yaml"
    path.write_text(content, encoding="utf-8")
    return path


def test_reads_a_valid_file(tmp_path):
    (case,) = load_eval_set(write(tmp_path, VALID)).cases
    assert case.phrase == "¿Tienen gabardina?" and case.expected is Intent.DATA_QUERY


def test_a_missing_file_is_named(tmp_path):
    with pytest.raises(InvalidEvalSet, match="Falta intent-cases.yaml"):
        load_eval_set(tmp_path / "intent-cases.yaml")


@pytest.mark.parametrize(
    ("content", "problem"),
    [
        ("cases: [", "no es un YAML válido"),
        (VALID + "    nota: x\n", "cases.0.nota: clave no permitida"),
        (VALID.replace("consulta", "venta"), "cases.0.expected: valor no permitido"),
        (VALID.replace("¿Tienen gabardina?", "   "), "cases.0.phrase: no puede estar vacío"),
        (VALID + '  - phrase: "¿TIENEN gabardina?"\n    expected: contacto\n', "frase repetida"),
        ("cases: []", "cases: no puede estar vacío"),
        ("", "debe ser un bloque con claves"),
    ],
)
def test_an_invalid_file_says_what_is_wrong(tmp_path, content, problem):
    with pytest.raises(InvalidEvalSet) as raised:
        load_eval_set(write(tmp_path, content))
    assert "intent-cases.yaml" in str(raised.value) and problem in str(raised.value)
