import json
from typing import LiteralString

import pytest

from app.loader.errors import IncompleteSettings
from app.loader.maintenance.embeddings.service import reembed

from ...support.fakes import FakeEmbedder, fake_vector
from ...support.helpers import connect, count_rows

pytestmark = pytest.mark.integration


def insert_sheet_by_sql(server, text="Ficha nueva escrita por una persona."):
    """Un alta como la haría el negocio: el texto por SQL, sin vector."""
    with connect(server) as conn:
        conn.execute(
            "INSERT INTO negocio.telas (id, codigo, nombre, tipo_tejido_id, gramaje_gm2, ancho_cm, descripcion_corta) "
            "VALUES (99, 'NUE-TEL', 'Tela Nueva', 1, 300, 140, 'x')"
        )
        conn.execute(
            "INSERT INTO rag.fragmentos (tela_id, seccion, contenido) VALUES (99, 'usos', %s)",
            [text],
        )


def vector_of(server, where: LiteralString):
    with connect(server) as conn:
        text = conn.execute("SELECT embedding::text FROM rag.fragmentos WHERE " + where).fetchone()[0]
    return json.loads(text)


def test_the_loaded_sheets_get_their_vector(catalog_settings, server):
    fake = FakeEmbedder()
    assert reembed(catalog_settings, fake) == 80
    with connect(server) as conn:
        dimensions = {row[0] for row in conn.execute("SELECT vector_dims(embedding) FROM rag.fragmentos")}
    assert dimensions == {1536} and fake.texts == 80 and fake.calls == 1


def test_a_sheet_inserted_by_sql_gets_its_vector(catalog_settings, server):
    reembed(catalog_settings, FakeEmbedder())
    insert_sheet_by_sql(server)
    fake = FakeEmbedder()
    assert reembed(catalog_settings, fake) == 1
    assert fake.texts == 1
    assert vector_of(server, "tela_id = 99") == pytest.approx(
        fake_vector("Ficha nueva escrita por una persona."), abs=1e-6
    )


def test_nothing_pending_does_not_call_the_service(catalog_settings):
    reembed(catalog_settings, FakeEmbedder())
    fake = FakeEmbedder()
    assert reembed(catalog_settings, fake) == 0
    assert fake.calls == 0


def test_force_recomputes_every_fragment(catalog_settings):
    reembed(catalog_settings, FakeEmbedder())
    fake = FakeEmbedder()
    assert reembed(catalog_settings, fake, force=True) == 80
    assert fake.texts == 80


def test_editing_one_text_recomputes_only_that_fragment(catalog_settings, server):
    reembed(catalog_settings, FakeEmbedder())
    with connect(server) as conn:
        conn.execute("UPDATE rag.fragmentos SET contenido = 'Texto corregido.' WHERE id = 1")
    fake = FakeEmbedder()
    assert reembed(catalog_settings, fake) == 1 and fake.texts == 1
    assert vector_of(server, "id = 1") == pytest.approx(fake_vector("Texto corregido."), abs=1e-6)


def test_a_vector_is_discarded_if_the_text_changed_while_it_was_computed(catalog_settings, server):
    def embedder_that_edits_a_text(texts):
        with connect(server) as conn:
            conn.execute("UPDATE rag.fragmentos SET contenido = 'Editado a mitad del cálculo.' WHERE id = 1")
        return FakeEmbedder()(texts)

    assert reembed(catalog_settings, embedder_that_edits_a_text) == 79
    with connect(server) as conn:
        pending = conn.execute("SELECT id FROM rag.fragmentos WHERE embedding IS NULL").fetchall()
    assert pending == [(1,)]
    assert reembed(catalog_settings, FakeEmbedder()) == 1


def test_a_service_error_leaves_the_database_as_it_was_and_can_be_repeated(catalog_settings, server):
    def down(texts):
        raise RuntimeError("servicio caído")

    with pytest.raises(RuntimeError):
        reembed(catalog_settings, down)
    with connect(server) as conn:
        assert conn.execute("SELECT count(*) FROM rag.fragmentos WHERE embedding IS NOT NULL").fetchone() == (0,)
    assert reembed(catalog_settings, FakeEmbedder()) == 80
    assert count_rows(server, "rag.fragmentos") == 80


def test_without_the_embedding_model_it_names_the_variable(catalog_settings):
    settings = catalog_settings.model_copy(update={"embedding_model": ""})
    with pytest.raises(IncompleteSettings, match="EMBEDDING_MODEL"):
        reembed(settings)
