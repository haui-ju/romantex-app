from contextvars import ContextVar
from dataclasses import dataclass, field


@dataclass
class TokenUsage:
    input: int = 0
    output: int = 0


@dataclass(frozen=True)
class QueryRun:
    """Una consulta al catálogo: el último SQL que se generó y cómo le fue."""

    sql: str
    ok: bool
    retries: int


@dataclass
class RunRecorder:
    """Junta, durante una petición, lo que el flujo de eventos no trae: tokens por modelo y consultas SQL.

    Es un objeto mutable y compartido a propósito: LangGraph corre cada nodo en su propia tarea, y lo que un
    nodo anota aquí lo ve quien lo creó al terminar la respuesta.
    """

    usage: dict[str, TokenUsage] = field(default_factory=dict)
    # Qué modelo habló en cada nodo del grafo: así el servicio sabe cuál redactó la respuesta.
    model_by_node: dict[str, str] = field(default_factory=dict)
    queries: list[QueryRun] = field(default_factory=list)
    # Cuántas consultas de la petición se respondieron desde la caché sin llamar a un modelo ni a la base.
    cache_hits: int = 0

    def add_usage(self, model: str, input_tokens: int, output_tokens: int) -> None:
        total = self.usage.setdefault(model, TokenUsage())
        total.input += input_tokens
        total.output += output_tokens

    def add_cache_hit(self) -> None:
        self.cache_hits += 1

    def add_query(self, sql: str, ok: bool, retries: int) -> None:
        self.queries.append(QueryRun(sql, ok, retries))

    @property
    def input_tokens(self) -> int | None:
        """Tokens de entrada de todas las llamadas; None si ninguna los reportó (modelo falso)."""
        return sum(tokens.input for tokens in self.usage.values()) if self.usage else None

    @property
    def output_tokens(self) -> int | None:
        return sum(tokens.output for tokens in self.usage.values()) if self.usage else None

    @property
    def last_query(self) -> QueryRun | None:
        """Si hubo varias consultas en la petición, la última: es la que explica la respuesta."""
        return self.queries[-1] if self.queries else None


# La tool de consulta lo lee con `.get()`: sin recolector (pruebas, evaluaciones) funciona igual.
current_recorder: ContextVar[RunRecorder | None] = ContextVar("current_recorder", default=None)
