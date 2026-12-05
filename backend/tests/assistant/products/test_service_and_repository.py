import pytest

from app.assistant.products import ProductService, ProductsUnavailable, Variant, build_products
from app.assistant.products.models import ProductCard
from app.assistant.products.repository import find_fabric_variants, find_variants
from app.common.settings import ServerSettings

from ...support import database_env

pytestmark = pytest.mark.anyio


def variant(sku: str, fabric: str = "Lino", color: str = "Rojo", fabric_id: int = 1, price: float = 10.0) -> Variant:
    return Variant(
        card=ProductCard(
            id=1, sku=sku, name=fabric, color=color, price_per_meter=price, currency="PEN",
            thumbnail_url="t", image_url="i",
        ),
        fabric_id=fabric_id,
        fabric=fabric,
        attributes={"Precio por metro": f"S/ {price:.2f}", "Ancho": "140 cm"},
    )  # fmt: skip


def service(*variants: Variant) -> ProductService:
    async def find(skus: list[str]) -> dict[str, Variant]:
        return {v.card.sku: v for v in variants if v.card.sku in skus}

    async def find_of_fabrics(fabric_ids: list[int]) -> list[Variant]:
        return [v for v in variants if v.fabric_id in fabric_ids]

    return ProductService(find, find_of_fabrics)


async def test_cards_keep_the_requested_order_without_repeats_and_skip_unknown_skus():
    products = service(variant("A"), variant("B"))
    cards = await products.cards(["B", "NOPE", "A", "B"])
    assert [card.sku for card in cards] == ["B", "A"]


async def test_the_comparison_has_a_column_per_variant_and_a_value_per_row():
    table = await service(variant("A", "Lino", "Rojo"), variant("B", "Drill", "Azul", price=20)).comparison(["A", "B"])
    assert table is not None
    assert table.columns == ["Lino · Rojo", "Drill · Azul"]
    assert [(row.attribute, row.values) for row in table.rows] == [
        ("Precio por metro", ["S/ 10.00", "S/ 20.00"]),
        ("Ancho", ["140 cm", "140 cm"]),
    ]


async def test_a_comparison_needs_two_valid_variants():
    products = service(variant("A"), variant("B"))
    assert await products.comparison(["A", "NOPE"]) is None
    assert await products.comparison(["A", "A"]) is None


async def test_variants_of_each_fabric_come_grouped_and_empty_when_none_is_for_sale():
    products = service(variant("A", fabric_id=1), variant("B", fabric_id=1), variant("C", fabric_id=2))
    grouped = await products.of_fabrics([1, 2, 3])
    assert {fabric: [card.sku for card in cards] for fabric, cards in grouped.items()} == {
        1: ["A", "B"],
        2: ["C"],
        3: [],
    }


def settings(**values: object) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


def test_it_is_built_only_with_the_app_database():
    assert build_products(settings(DATABASE_URL_APP="postgresql://a:b@h/d")) is not None
    assert build_products(settings()) is None
    assert build_products(settings(DATABASE_URL_APP="postgresql://a:b@h/d", FAKE_LLM=True)) is None


async def test_an_unreachable_database_raises_without_connection_data():
    url = "postgresql://usuario:clave-secreta@127.0.0.1:1/base"
    with pytest.raises(ProductsUnavailable) as error:
        await find_variants(url, ["A"])
    assert "clave-secreta" not in str(error.value) and "usuario" not in str(error.value)


@pytest.mark.integration
async def test_reads_variants_on_sale_from_the_real_view(catalog_settings, server):
    url = server.url("app", database_env.TEST_DATABASE)
    first = (await find_fabric_variants(url, [1]))[0]
    found = await find_variants(url, [first.card.sku, "NO-EXISTE"])
    assert list(found) == [first.card.sku]
    assert found[first.card.sku].card.currency == "PEN" and found[first.card.sku].attributes["Ancho"].endswith("cm")


@pytest.mark.integration
async def test_a_variant_that_is_not_for_sale_is_not_returned(catalog_settings, server):
    from ...support.helpers import connect

    with connect(server) as conn:
        conn.execute("UPDATE negocio.variantes SET activo = false WHERE sku = 'CHN-PRE-RUBI'")
    url = server.url("app", database_env.TEST_DATABASE)
    assert await find_variants(url, ["CHN-PRE-RUBI"]) == {}
