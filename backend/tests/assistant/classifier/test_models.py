import re

import pytest
from pydantic import ValidationError

from app.assistant.classifier.models import Classification
from app.assistant.intent import Intent
from app.common.settings import BACKEND_DIR


def test_intent_values_are_the_ones_of_the_database_check():
    sql = (BACKEND_DIR / "db" / "04-chat.sql").read_text(encoding="utf-8")
    check = re.search(r"intencion\s+text NOT NULL CHECK \(intencion IN \(([^)]*)\)\)", sql)
    assert check, "no se encontró el CHECK de chat.ejecuciones.intencion"
    in_database = set(re.findall(r"'([^']+)'", check.group(1)))
    assert {intent.value for intent in Intent} == in_database


def test_classification_accepts_a_value_or_an_intent():
    assert Classification.model_validate({"intent": "contacto"}).intent is Intent.CONTACT
    assert Classification(intent=Intent.OFF_TOPIC).intent is Intent.OFF_TOPIC


@pytest.mark.parametrize("raw", [{"intent": "otra"}, {}, {"intent": "consulta", "extra": 1}])
def test_classification_rejects_anything_else(raw):
    with pytest.raises(ValidationError):
        Classification.model_validate(raw)
