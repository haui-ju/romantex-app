from collections.abc import Sequence
from typing import Any

from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.runnables import Runnable


class ToolCallingModel(FakeMessagesListChatModel):
    """Modelo falso que responde `responses` en orden (se repiten) y guarda lo que le ofrecen y le envían."""

    # Un elemento por cada bind_tools, en el orden en que el grafo enlaza sus caminos (consulta, recomendación).
    offered: list[list[str]] = []
    seen: list[list[BaseMessage]] = []
    # El `tool_choice` de cada bind_tools.
    choices: list[str | None] = []

    def bind_tools(self, tools: Sequence[Any], **kwargs: Any) -> Runnable:
        self.offered.append([tool.name for tool in tools])
        self.choices.append(kwargs.get("tool_choice"))
        return self

    def _generate(self, messages: list[BaseMessage], *args: Any, **kwargs: Any) -> Any:
        self.seen.append(list(messages))
        return super()._generate(messages, *args, **kwargs)


def asks(name: str, **arguments: Any) -> AIMessage:
    """Una salida del modelo que pide una tool."""
    return AIMessage("", tool_calls=[{"name": name, "args": arguments, "id": "llamada-1"}])


def says(text: str) -> AIMessage:
    return AIMessage(text)


def model(*responses: AIMessage) -> ToolCallingModel:
    return ToolCallingModel(responses=list(responses), offered=[], seen=[], choices=[])


class BrokenModel(ToolCallingModel):
    """Pide las `responses` en orden y, cuando se acaban, falla como un proveedor caído."""

    def _generate(self, messages: list[BaseMessage], *args: Any, **kwargs: Any) -> Any:
        if len(self.seen) == len(self.responses):
            raise ConnectionError("detalle del proveedor")
        return super()._generate(messages, *args, **kwargs)


def broken(*responses: AIMessage) -> BrokenModel:
    return BrokenModel(responses=list(responses), offered=[], seen=[], choices=[])
