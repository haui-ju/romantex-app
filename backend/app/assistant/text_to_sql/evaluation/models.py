from pydantic import BaseModel, ConfigDict, Field, model_validator


class _Definition(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)


class SqlCase(_Definition):
    question: str = Field(min_length=1)
    # La primera columna del resultado de este SQL son los valores que la respuesta debe traer.
    sql: str = Field(min_length=1)


class SqlCases(_Definition):
    cases: list[SqlCase] = Field(min_length=1)

    @model_validator(mode="after")
    def _no_repeated_questions(self) -> "SqlCases":
        questions = [case.question.casefold() for case in self.cases]
        if len(set(questions)) != len(questions):
            raise ValueError("hay preguntas repetidas")
        return self


class CaseResult(_Definition):
    """Acierto o fallo de una pregunta; con `failure` el caso no se pudo medir."""

    case: SqlCase
    hit: bool = False
    sql: str | None = None
    failure: str | None = None
