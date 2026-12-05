import pytest
from pydantic import TypeAdapter, ValidationError

from app.api.contract.parts import (
    ActionsPart,
    Button,
    ComparisonTablePart,
    ContactPart,
    Part,
    ProductCardsPart,
    StatusPart,
    TextPart,
)

PRODUCT = {
    "id": 4,
    "sku": "CHN-PRE-RUBI",
    "nombre": "Chenille Premium",
    "color": "Rubí",
    "precio_metro": 58.9,
    "moneda": "PEN",
    "imagen_miniatura_url": "https://x/m.jpg",
    "imagen_url": "https://x/g.jpg",
}

VALID_PARTS = [
    {"type": "text", "text": "Hola"},
    {"type": "data-product_cards", "id": "c1", "data": {"items": [PRODUCT]}},
    {
        "type": "data-comparison_table",
        "data": {"columnas": ["A", "B"], "filas": [{"atributo": "Ancho", "valores": ["140 cm", "150 cm"]}]},
    },
    {"type": "data-actions", "data": {"botones": [{"etiqueta": "Comparar", "prompt": "Compara las 3 telas"}]}},
    {"type": "data-contact", "data": {"etiqueta": "Asesor", "url": "https://wa.me/1", "motivo": "cotización"}},
    {"type": "data-status", "data": {"etiqueta": "Consultando el catálogo…"}, "transient": True},
]

part_adapter: TypeAdapter[Part] = TypeAdapter(Part)


@pytest.mark.parametrize("raw", VALID_PARTS, ids=lambda raw: raw["type"])
def test_each_part_round_trips_through_the_union(raw):
    part = part_adapter.validate_python(raw)
    dumped = part.model_dump(exclude_none=True)
    assert dumped["type"] == raw["type"]
    assert part_adapter.validate_python(dumped) == part


def test_the_union_picks_the_class_by_type():
    kinds = [type(part_adapter.validate_python(raw)) for raw in VALID_PARTS]
    assert kinds == [TextPart, ProductCardsPart, ComparisonTablePart, ActionsPart, ContactPart, StatusPart]


def test_product_cards_keep_the_contract_keys():
    dumped = part_adapter.validate_python(VALID_PARTS[1]).model_dump()
    assert set(dumped["data"]["items"][0]) == set(PRODUCT)


@pytest.mark.parametrize(
    "raw",
    [
        {"type": "data-nueva", "data": {}},  # tipo desconocido
        {"type": "text", "text": "x", "extra": 1},  # clave sobrante
        {"type": "data-product_cards", "data": {"items": [{**PRODUCT, "campo_raro": 1}]}},
        {"type": "data-product_cards", "data": {"items": [{k: v for k, v in PRODUCT.items() if k != "sku"}]}},
        {"type": "data-product_cards", "data": {"items": []}},
        {"type": "data-status", "data": {"etiqueta": "x"}, "transient": False},
        {"type": "data-contact", "data": {"etiqueta": "x", "url": "https://wa.me/1"}},  # falta motivo
    ],
)
def test_invalid_parts_are_rejected(raw):
    with pytest.raises(ValidationError):
        part_adapter.validate_python(raw)


@pytest.mark.parametrize(
    "button",
    [
        {"etiqueta": "x"},
        {"etiqueta": "x", "prompt": "p", "url": "https://x"},
        {"etiqueta": "x", "prompt": "p", "accion": {"nombre": "ver_detalle"}},
        {"etiqueta": "x", "accion": {"nombre": "Ver Detalle"}},
        {"prompt": "p"},
    ],
    ids=["ninguno", "prompt y url", "prompt y accion", "nombre inválido", "sin etiqueta"],
)
def test_a_button_needs_a_label_and_exactly_one_of_prompt_url_or_action(button):
    with pytest.raises(ValidationError):
        Button.model_validate(button)


def test_buttons_with_prompt_or_url_are_valid():
    assert Button.model_validate({"etiqueta": "a", "prompt": "p"}).url is None
    assert Button.model_validate({"etiqueta": "a", "url": "https://x"}).prompt is None


def test_a_button_with_an_action_serializes_without_prompt_or_url():
    button = Button.model_validate({"etiqueta": "Ver", "accion": {"nombre": "ver_detalle", "parametros": {"sku": "A"}}})
    assert button.model_dump(exclude_none=True) == {
        "etiqueta": "Ver",
        "accion": {"nombre": "ver_detalle", "parametros": {"sku": "A"}},
    }


def test_a_comparison_row_must_have_one_value_per_column():
    raw = {"columnas": ["A", "B"], "filas": [{"atributo": "Ancho", "valores": ["140 cm"]}]}
    with pytest.raises(ValidationError, match="un valor por columna"):
        part_adapter.validate_python({"type": "data-comparison_table", "data": raw})


def test_status_is_always_transient():
    assert part_adapter.validate_python({"type": "data-status", "data": {"etiqueta": "x"}}).transient is True  # type: ignore[union-attr]
