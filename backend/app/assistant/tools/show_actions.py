import logging
import math

from langchain_core.tools import BaseTool, StructuredTool
from pydantic import BaseModel, ConfigDict, Field

from ..behavior import PLACEHOLDER, ActionDefinition, ActionParam

logger = logging.getLogger("app.tools")

SHOW_ACTIONS = "show_actions"
# Cabe «comparar» con cuatro nombres de tela, el máximo de la tabla.
MAX_PARAM_CHARS = 160


class ActionButton(BaseModel):
    """Un botón ya armado desde el diccionario; viaja como artefacto de la tool."""

    model_config = ConfigDict(frozen=True)

    label: str
    # Un botón envía `prompt` o ejecuta el método `action` del frontend con `params` (tupla: el botón es hashable).
    prompt: str | None = None
    action: str | None = None
    params: tuple[tuple[str, str | float], ...] = ()


class ActionRequest(BaseModel):
    id: str = Field(description="Id de la acción, tal como aparece en la lista")
    params: dict[str, str | float] = Field(default={}, description="Valor de cada parámetro de la acción")


class ShowActionsInput(BaseModel):
    actions: list[ActionRequest] = Field(min_length=1, description="Botones que se quieren mostrar")


def _value(param: ActionParam, raw: str | float) -> str:
    """El valor como se escribe en el botón; ValueError si no cumple su tipo."""
    if param.type == "number":
        number = float(raw)
        if not (math.isfinite(number) and number > 0):
            raise ValueError(f"{param.name} debe ser un número mayor que 0")
        return str(int(number)) if number.is_integer() else str(number)
    text = str(raw).strip()
    if not 0 < len(text) <= MAX_PARAM_CHARS:
        raise ValueError(f"{param.name} debe tener entre 1 y {MAX_PARAM_CHARS} caracteres")
    return text


def _button(definition: ActionDefinition, params: dict[str, str | float]) -> ActionButton:
    expected = {param.name for param in definition.params}
    if set(params) != expected:
        raise ValueError(f"los parámetros deben ser exactamente {sorted(expected)}")
    values = {param.name: _value(param, params[param.name]) for param in definition.params}

    def fill(template: str) -> str:
        return PLACEHOLDER.sub(lambda match: values[match.group(1)], template)

    label = fill(definition.label)
    if definition.frontend_action is not None:
        # Los números viajan como números y los textos limpios: el frontend los recibe como parámetros del método.
        typed = tuple(
            (param.name, float(values[param.name]) if param.type == "number" else values[param.name])
            for param in definition.params
        )
        return ActionButton(label=label, action=definition.frontend_action, params=typed)
    assert definition.prompt is not None  # lo garantiza la validación de la definición
    return ActionButton(label=label, prompt=fill(definition.prompt))


def _describe(definition: ActionDefinition) -> str:
    params = ", ".join(f"{param.name} ({param.type}: {param.description})" for param in definition.params)
    return f"- {definition.id}: {definition.when} Parámetros: {params or 'ninguno'}."


def tool_show_actions(definitions: list[ActionDefinition]) -> BaseTool:
    """La tool de botones, limitada al diccionario: el modelo elige ids y valores, nunca el texto."""
    catalog = {definition.id: definition for definition in definitions}

    def show_actions(actions: list[ActionRequest]) -> tuple[str, list[ActionButton]]:
        buttons: list[ActionButton] = []
        shown: list[str] = []
        discarded: list[str] = []
        for request in actions:
            definition = catalog.get(request.id)
            try:
                if definition is None:
                    raise ValueError("no existe")
                buttons.append(_button(definition, request.params))
                shown.append(request.id)
            except ValueError as error:
                # Sin los valores: pueden traer texto del cliente.
                logger.warning("acción descartada: %.80s", request.id)
                discarded.append(f"{request.id} ({error})")
        summary = f"Botones mostrados: {', '.join(shown) or 'ninguno'}."
        if discarded:
            summary += f" Descartados: {'; '.join(discarded)}."
        return summary, buttons

    listing = "\n".join(_describe(definition) for definition in definitions)
    return StructuredTool.from_function(
        show_actions,
        name=SHOW_ACTIONS,
        description=f"Muestra botones debajo de tu respuesta. Solo existen estas acciones:\n{listing}",
        args_schema=ShowActionsInput,
        # El modelo ve el resumen; los botones armados quedan en ToolMessage.artifact.
        response_format="content_and_artifact",
    )
