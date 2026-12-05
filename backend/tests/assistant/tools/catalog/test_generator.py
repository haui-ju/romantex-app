import pytest

from app.assistant.tools.catalog.generator import SqlGenerator
from app.assistant.tools.catalog.models import Attempt

from .fakes import CONTEXT, sql_model

pytestmark = pytest.mark.anyio


async def test_the_model_gets_prompt_dictionary_examples_and_question():
    model = sql_model("SELECT 1")
    assert await SqlGenerator(model, "Escribes SQL.").generate("¿Telas rojas?", CONTEXT, []) == "SELECT 1"
    system, human = model.seen[0]
    assert system.content.startswith("Escribes SQL.")
    assert "## negocio.v_catalogo" in system.content
    assert "- familia (text): Color También se dice: tono. Valores: rojo." in system.content
    assert "Pregunta: ¿Rojas?\nSQL: SELECT tela" in system.content
    assert human.content == "Pregunta: ¿Telas rojas?"


async def test_a_retry_shows_the_previous_sql_and_its_error():
    model = sql_model("SELECT 2")
    await SqlGenerator(model, "p").generate("x", CONTEXT, [Attempt(sql="SELECT mal", error="no existe mal")])
    assert "Intento anterior:\nSELECT mal\nError: no existe mal" in model.seen[0][1].content
