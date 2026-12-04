import shutil

import pytest
import yaml
from psycopg import sql

from app.loader.catalog.service import load_catalog
from app.loader.dictionary import reader
from app.loader.dictionary.service import load_dictionary
from app.loader.embeddings.service import reembed
from app.loader.errors import VerificationFailed
from app.loader.verification.service import verify

from ..support.fakes import FakeEmbedder
from ..support.helpers import connect

pytestmark = pytest.mark.integration


@pytest.fixture()
def settings(loader_settings):
    load_catalog(loader_settings)
    reembed(loader_settings, FakeEmbedder())
    load_dictionary(loader_settings, FakeEmbedder())
    return loader_settings


def test_a_loaded_database_passes_the_verification(settings):
    verify(settings)


def load_with_different_example(settings, tmp_path, sql):
    shutil.copytree(reader.DICTIONARY_DIR, tmp_path / "dictionary")
    path = tmp_path / "dictionary" / "examples.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["examples"][0]["sql"] = sql
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    load_dictionary(settings, FakeEmbedder(), tmp_path / "dictionary")
    return data["examples"][0]["question"]


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM negocio.telas",
        "SELECT * FROM chat.mensajes",
        "SELECT * FROM negocio.v_catalogo WHERE sku = 'no existe'",
    ],
)
def test_an_example_that_writes_touches_another_schema_or_returns_no_rows_fails(settings, tmp_path, sql):
    question = load_with_different_example(settings, tmp_path, sql)
    with pytest.raises(VerificationFailed) as error:
        verify(settings)
    assert any(question in problem for problem in error.value.problems)


def test_an_extra_permission_is_detected(settings, server):
    with connect(server) as conn:
        conn.execute(sql.SQL("GRANT INSERT ON negocio.telas TO {}").format(sql.Identifier(server.users["app"])))
    with pytest.raises(VerificationFailed) as error:
        verify(settings)
    assert f"{server.users['app']} tiene INSERT en negocio.telas" in error.value.problems


def test_a_count_different_from_the_csv_is_detected(settings, server):
    with connect(server) as conn:
        conn.execute("DELETE FROM negocio.tela_usos WHERE tela_id = 1")
    with pytest.raises(VerificationFailed) as error:
        verify(settings)
    assert any("negocio.tela_usos" in problem for problem in error.value.problems)


def test_an_outdated_column_comment_is_detected_and_named(settings, server):
    with connect(server) as conn:
        conn.execute("COMMENT ON COLUMN negocio.v_catalogo.sku IS 'cambiado a mano'")
    with pytest.raises(VerificationFailed) as error:
        verify(settings)
    assert any("negocio.v_catalogo.sku" in problem for problem in error.value.problems)


def test_fragments_without_a_vector_are_detected_and_reembed_is_named(settings, server):
    with connect(server) as conn:
        conn.execute("UPDATE rag.fragmentos SET embedding = NULL WHERE id <= 3")
    with pytest.raises(VerificationFailed) as error:
        verify(settings)
    assert any("3 fragmentos sin vector" in problem and "reembed" in problem for problem in error.value.problems)
