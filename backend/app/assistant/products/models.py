from pydantic import BaseModel, ConfigDict


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ProductCard(_Model):
    """Una variante lista para dibujar como tarjeta; todo sale de la base."""

    id: int
    sku: str
    name: str
    color: str
    price_per_meter: float
    currency: str
    thumbnail_url: str
    image_url: str


class ComparisonRow(_Model):
    attribute: str
    values: list[str]  # un valor por columna


class Comparison(_Model):
    columns: list[str]  # una por variante: «Tela · color»
    rows: list[ComparisonRow]


class Variant(_Model):
    """Lo que se lee de la base de cada variante; de aquí se arman tarjetas y tabla."""

    card: ProductCard
    fabric_id: int
    fabric: str
    attributes: dict[str, str]  # por atributo de la tabla, ya formateado
