import pytest

from app.loader.maintenance.dictionary import reader
from app.loader.maintenance.dictionary.service import load_dictionary

from ...support.fakes import FakeEmbedder
from ...support.helpers import connect

pytestmark = pytest.mark.integration

VIEW_COMMENT = "SELECT obj_description('negocio.v_catalogo'::regclass, 'pg_class')"
COLUMN_COMMENT = (
    "SELECT col_description('negocio.v_catalogo'::regclass, attnum) FROM pg_attribute "
    "WHERE attrelid = 'negocio.v_catalogo'::regclass AND attname = %s"
)


def test_the_view_and_every_column_get_their_description_as_comment(catalog_settings, server):
    load_dictionary(catalog_settings, FakeEmbedder())
    [definition] = reader.read_tables(reader.DICTIONARY_DIR)
    with connect(server) as conn:
        assert conn.execute(VIEW_COMMENT).fetchone()[0] == definition.description
        for name, column in definition.columns.items():
            assert conn.execute(COLUMN_COMMENT, [name]).fetchone()[0] == column.description


def test_repeating_the_step_keeps_the_comments_without_calling_the_service(catalog_settings, server):
    load_dictionary(catalog_settings, FakeEmbedder())
    fake = FakeEmbedder()
    load_dictionary(catalog_settings, fake)
    with connect(server) as conn:
        assert conn.execute(COLUMN_COMMENT, ["sku"]).fetchone()[0] is not None
    assert fake.calls == 0
