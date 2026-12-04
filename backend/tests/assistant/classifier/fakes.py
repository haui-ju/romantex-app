from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import RunnableLambda


class StructuredFakeModel(BaseChatModel):
    """Modelo falso que sabe dar salida estructurada: devuelve `reply` validado con el schema pedido.

    El FakeListChatModel no puede (no sabe llamar herramientas), así que el clasificador se prueba con este.
    """

    reply: Any
    seen: list[Any] = []
    options: dict[str, Any] = {}

    @property
    def _llm_type(self) -> str:
        return "structured-fake"

    def _generate(self, *args: Any, **kwargs: Any) -> Any:
        raise NotImplementedError("solo se usa con with_structured_output")

    def with_structured_output(self, schema: Any, **kwargs: Any) -> Any:  # type: ignore[override]
        self.options.update(kwargs)

        def respond(messages: Any) -> Any:
            self.seen.append(messages)
            # Igual que el parser real: lo que no cumple el schema falla.
            return schema.model_validate(self.reply)

        return RunnableLambda(respond)
