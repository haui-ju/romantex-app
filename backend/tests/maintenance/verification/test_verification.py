import shutil

import pytest
import yaml
from psycopg import sql

from app.loader.errors import VerificationFailed
from app.loader.maintenance.dictionary import reader
from app.loader.maintenance.dictionary.service import load_dictionary
from app.loader.maintenance.embeddings.service import reembed
from app.loader.maintenance.verification.service import verify
from app.loader.seed.service import seed

from ...support.fakes import FakeEmbedder
from ...support.helpers import add_fabric, connect

pytestmark = pytest.mark.integration


@pytest.fixture()
def settings(loader_settings):
    seed(loader_settings)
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


def test_a_fabric_missing_a_section_is_detected_and_named(settings, server):
    with connect(server) as conn:
        conn.execute("DELETE FROM rag.fragmentos WHERE tela_id = 1 AND seccion = 'usos'")
    with pytest.raises(VerificationFailed) as error:
        verify(settings)
    assert any("CHN-PRE" in problem and "«usos»" in problem for problem in error.value.problems)


def test_fibers_that_do_not_add_to_100_are_detected_and_the_fabric_named(settings, server):
    with connect(server) as conn:
        conn.execute("UPDATE negocio.tela_fibras SET porcentaje = porcentaje - 1 WHERE tela_id = 1 AND fibra_id = 1")
    with pytest.raises(VerificationFailed) as error:
        verify(settings)
    assert any("CHN-PRE" in problem and "suman 99" in problem for problem in error.value.problems)


def test_a_misaligned_sequence_is_detected_and_the_table_named(settings, server):
    with connect(server) as conn:
        conn.execute("INSERT INTO negocio.usos (id, nombre) VALUES (500, 'nuevo uso')")
    with pytest.raises(VerificationFailed) as error:
        verify(settings)
    assert any("negocio.usos" in problem and "secuencia" in problem for problem in error.value.problems)


def test_an_empty_catalog_is_detected(settings, server):
    with connect(server) as conn:
        conn.execute("DELETE FROM negocio.variantes")
        conn.execute("DELETE FROM negocio.telas")
    with pytest.raises(VerificationFailed) as error:
        verify(settings)
    assert "negocio.telas: está vacía; ejecuta `semilla`" in error.value.problems


def test_a_complete_fabric_added_by_sql_passes(settings, server):
    with connect(server) as conn:
        add_fabric(conn)
    reembed(settings, FakeEmbedder())
    verify(settings)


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
