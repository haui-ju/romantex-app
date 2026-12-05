from pydantic import BaseModel, ConfigDict


class Definition(BaseModel):
    """Base de todo lo que se lee de behavior-agent/."""

    # `forbid` hace que una clave mal escrita en el YAML falle en lugar de ignorarse.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)
