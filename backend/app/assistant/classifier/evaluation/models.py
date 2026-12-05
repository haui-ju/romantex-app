from pydantic import BaseModel, ConfigDict, Field, model_validator

from ...intent import Intent


class _Definition(BaseModel):
    # `forbid` hace que una clave mal escrita en el YAML falle en lugar de ignorarse.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)


class EvalCase(_Definition):
    phrase: str = Field(min_length=1)
    expected: Intent


class EvalSet(_Definition):
    cases: list[EvalCase] = Field(min_length=1)

    @model_validator(mode="after")
    def _no_repeated_phrases(self) -> "EvalSet":
        # Una frase repetida pesaría doble en el porcentaje de acierto.
        seen: set[str] = set()
        for case in self.cases:
            key = case.phrase.casefold()
            if key in seen:
                raise ValueError(f"frase repetida: «{case.phrase}»")
            seen.add(key)
        return self


class CaseResult(_Definition):
    """Lo que pasó con una frase: la intención obtenida o, si la llamada falló, el tipo de error."""

    case: EvalCase
    obtained: Intent | None = None
    failure: str | None = None

    @property
    def hit(self) -> bool:
        return self.obtained == self.case.expected


class EvaluationResult(_Definition):
    """Los resultados en el orden del archivo, con las cuentas del informe."""

    results: list[CaseResult]

    @property
    def total(self) -> int:
        return len(self.results)

    @property
    def hits(self) -> int:
        return sum(result.hit for result in self.results)

    @property
    def mistakes(self) -> list[CaseResult]:
        return [result for result in self.results if result.obtained is not None and not result.hit]

    @property
    def failures(self) -> list[CaseResult]:
        return [result for result in self.results if result.failure is not None]

    def for_intent(self, intent: Intent) -> "EvaluationResult":
        return EvaluationResult(results=[result for result in self.results if result.case.expected is intent])
