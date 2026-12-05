import pytest
from pydantic import ValidationError

from app.assistant.tools.registry import build_tools
from app.assistant.tools.units import meters_to_yards

from ...support.behavior import behavior


def test_converts_meters_to_yards():
    assert meters_to_yards.invoke({"meters": 10}) == 10.94


@pytest.mark.parametrize("meters", [0, -5, 100_001, "mucho"])
def test_rejects_amounts_out_of_range(meters):
    with pytest.raises(ValidationError):
        meters_to_yards.invoke({"meters": meters})


def test_every_registered_tool_has_a_unique_name_and_a_description():
    tools = build_tools(behavior())
    assert [tool.name for tool in tools] == ["meters_to_yards", "show_actions"]
    assert all(tool.description for tool in tools)
