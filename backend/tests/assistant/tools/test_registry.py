import pytest
from pydantic import ValidationError

from app.assistant.tools.meters_to_yards import tool_meters_to_yards
from app.assistant.tools.registry import build_query_tools, build_recommendation_tools

from ...support.behavior import behavior


def test_converts_meters_to_yards():
    assert tool_meters_to_yards().invoke({"meters": 10}) == 10.94


@pytest.mark.parametrize("meters", [0, -5, 100_001, "mucho"])
def test_rejects_amounts_out_of_range(meters):
    with pytest.raises(ValidationError):
        tool_meters_to_yards().invoke({"meters": meters})


def test_every_registered_tool_has_a_unique_name_and_a_description():
    tools = build_query_tools(behavior())
    assert [tool.name for tool in tools] == ["meters_to_yards", "show_actions"]
    assert all(tool.description for tool in tools)


def test_the_search_is_offered_only_to_recommendation_and_only_when_configured():
    configured = [tool.name for tool in build_recommendation_tools(behavior(), object())]  # type: ignore[arg-type]
    assert configured == ["show_actions", "search_fabrics"]
    assert [tool.name for tool in build_recommendation_tools(behavior())] == ["show_actions"]
    assert "search_fabrics" not in [tool.name for tool in build_query_tools(behavior())]
