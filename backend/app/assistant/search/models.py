from pydantic import BaseModel, ConfigDict, Field


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SearchFilters(_Model):
    """Condiciones exactas que una tela debe cumplir; las no indicadas no filtran."""

    pet_friendly: bool = False
    outdoor: bool = False
    stain_resistant: bool = False
    water_repellent: bool = False
    use: str | None = None  # un valor de negocio.usos, por ejemplo «tapicería»
    color_family: str | None = None  # un valor de negocio.colores.familia
    max_price: float | None = Field(default=None, gt=0)  # soles por metro


class Section(_Model):
    name: str
    content: str


class FabricMatch(_Model):
    fabric_id: int
    name: str
    score: float
    meaning_rank: int
    word_rank: int | None  # None si ninguna palabra coincide
    sections: list[Section]  # de la más cercana a la consulta a la menos
