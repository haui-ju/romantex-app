"""Partes de un mensaje del asistente (message.parts del AI SDK).

El backend es el dueño de este formato: el frontend lo lee con useChat y el historial
(chat.mensajes.partes) guarda lo mismo. Los `type` son los del AI SDK; las claves de `data` siguen solucion.md.
"""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class _Model(BaseModel):
    # `forbid` hace que una clave mal escrita o sobrante falle en lugar de colarse al cliente.
    model_config = ConfigDict(extra="forbid", frozen=True)


class TextPart(_Model):
    type: Literal["text"] = "text"
    text: str


class Product(_Model):
    id: int
    sku: str
    nombre: str
    color: str
    precio_metro: float
    moneda: str
    imagen_miniatura_url: str
    imagen_url: str


class ProductCardsData(_Model):
    items: list[Product] = Field(min_length=1)


class ProductCardsPart(_Model):
    type: Literal["data-product_cards"] = "data-product_cards"
    id: str | None = None
    data: ProductCardsData


class ComparisonRow(_Model):
    atributo: str
    # Un valor por columna, en el mismo orden.
    valores: list[str]


class ComparisonTableData(_Model):
    # Una columna por tela comparada.
    columnas: list[str] = Field(min_length=2)
    filas: list[ComparisonRow] = Field(min_length=1)

    @model_validator(mode="after")
    def _each_row_has_one_value_per_column(self) -> Self:
        for row in self.filas:
            if len(row.valores) != len(self.columnas):
                raise ValueError(f"la fila «{row.atributo}» debe tener un valor por columna ({len(self.columnas)})")
        return self


class ComparisonTablePart(_Model):
    type: Literal["data-comparison_table"] = "data-comparison_table"
    id: str | None = None
    data: ComparisonTableData


class ButtonAction(_Model):
    """Un método del frontend y los valores con que se ejecuta (por ejemplo `ver_detalle` con un `sku`)."""

    nombre: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    parametros: dict[str, str | float] = {}


class Button(_Model):
    etiqueta: str = Field(min_length=1)
    # `prompt` envía un mensaje nuevo al asistente, `url` abre un enlace y `accion` ejecuta un método del frontend.
    # Exactamente uno de los tres.
    prompt: str | None = None
    url: str | None = None
    accion: ButtonAction | None = None

    @model_validator(mode="after")
    def _exactly_one_mode(self) -> Self:
        if sum(mode is not None for mode in (self.prompt, self.url, self.accion)) != 1:
            raise ValueError("el botón necesita exactamente uno de `prompt`, `url` o `accion`")
        return self


class ActionsData(_Model):
    botones: list[Button] = Field(min_length=1)


class ActionsPart(_Model):
    type: Literal["data-actions"] = "data-actions"
    id: str | None = None
    data: ActionsData


class ContactData(_Model):
    etiqueta: str = Field(min_length=1)
    # Enlace de WhatsApp ya armado, con el mensaje escrito que resume la consulta.
    url: str = Field(min_length=1)
    motivo: str = Field(min_length=1)


class ContactPart(_Model):
    type: Literal["data-contact"] = "data-contact"
    id: str | None = None
    data: ContactData


class StatusData(_Model):
    etiqueta: str = Field(min_length=1)


class StatusPart(_Model):
    """Avance que el cliente ve pero no se guarda en el historial."""

    type: Literal["data-status"] = "data-status"
    id: str | None = None
    data: StatusData
    transient: Literal[True] = True


Part = Annotated[
    TextPart | ProductCardsPart | ComparisonTablePart | ActionsPart | ContactPart | StatusPart,
    Field(discriminator="type"),
]
