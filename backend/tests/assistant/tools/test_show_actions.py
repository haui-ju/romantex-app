import logging

import pytest

from app.assistant.behavior.actions import ActionDefinition, ActionParam
from app.assistant.tools.show_actions import MAX_PARAM_CHARS, ActionButton, tool_show_actions

from ...support.behavior import actions


def show(*requests: dict):
    """Ejecuta la tool como lo hace el grafo y devuelve el ToolMessage."""
    tool = tool_show_actions(actions())
    call = {"name": tool.name, "args": {"actions": list(requests)}, "id": "1", "type": "tool_call"}
    return tool.invoke(call)


def test_builds_the_button_from_the_dictionary():
    result = show({"id": "hello"}, {"id": "buy", "params": {"meters": 50, "fabric": " lino "}})
    assert result.artifact == [
        ActionButton(label="Saludar", prompt="Hola"),
        ActionButton(label="Comprar 50 m de lino", prompt="Quiero 50 metros de lino"),
    ]
    assert result.content == "Botones mostrados: hello, buy."


def test_a_frontend_action_becomes_a_button_with_typed_params():
    definitions = [
        ActionDefinition(
            id="detail",
            label="Ver detalle",
            frontend_action="ver_detalle",
            when="Con una tela.",
            params=[ActionParam(name="sku", type="text", description="El sku")],
        ),
        ActionDefinition(
            id="many",
            label="Pedir",
            frontend_action="pedir",
            when="Siempre.",
            params=[ActionParam(name="meters", type="number", description="Metros")],
        ),
    ]
    tool = tool_show_actions(definitions)
    call = {
        "name": tool.name,
        "args": {
            "actions": [{"id": "detail", "params": {"sku": " CHN-PRE-RUBI "}}, {"id": "many", "params": {"meters": 5}}]
        },
        "id": "1",
        "type": "tool_call",
    }
    detail, many = tool.invoke(call).artifact
    assert detail == ActionButton(label="Ver detalle", action="ver_detalle", params=(("sku", "CHN-PRE-RUBI"),))
    assert many.params == (("meters", 5.0),) and many.prompt is None


@pytest.mark.parametrize("both", [True, False])
def test_an_action_needs_exactly_one_of_prompt_or_frontend_action(both):
    extra = {"prompt": "x", "frontend_action": "y"} if both else {}
    with pytest.raises(ValueError, match="exactamente uno de prompt o frontend_action"):
        ActionDefinition(id="a", label="A", when="Siempre.", **extra)


@pytest.mark.parametrize("meters", ["2.5", 2.5])
def test_numbers_may_have_decimals(meters):
    (button,) = show({"id": "buy", "params": {"meters": meters, "fabric": "lino"}}).artifact
    assert button.prompt == "Quiero 2.5 metros de lino"


def test_an_invented_id_is_discarded_logged_and_told_to_the_model(caplog):
    with caplog.at_level(logging.WARNING, logger="app"):
        result = show({"id": "hello"}, {"id": "comprar_ahora"})
    assert [button.label for button in result.artifact] == ["Saludar"]
    assert "Descartados: comprar_ahora (no existe)" in result.content
    assert "comprar_ahora" in caplog.text


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"meters": 5},
        {"meters": 5, "fabric": "lino", "extra": "x"},
        {"meters": 0, "fabric": "lino"},
        {"meters": "muchos", "fabric": "lino"},
        {"meters": "inf", "fabric": "lino"},
        {"meters": 5, "fabric": "   "},
        {"meters": 5, "fabric": "x" * (MAX_PARAM_CHARS + 1)},
    ],
)
def test_wrong_params_discard_the_button_without_logging_their_values(caplog, params):
    with caplog.at_level(logging.WARNING, logger="app"):
        result = show({"id": "buy", "params": params})
    assert result.artifact == [] and "Botones mostrados: ninguno." in result.content
    assert "lino" not in caplog.text


def test_the_description_lists_the_actions_for_the_model():
    description = tool_show_actions(actions()).description
    assert "- hello: Para saludar. Parámetros: ninguno." in description
    assert "meters (number: Metros)" in description
