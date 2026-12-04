import psycopg
import pytest

from ..support.helpers import connect, seed_minimal_catalog

pytestmark = pytest.mark.integration

VECTOR = "array_fill(0.1::real, ARRAY[1536])::vector"
OTHER_VECTOR = "array_fill(0.2::real, ARRAY[1536])::vector"


def insert_fragment(conn, fabric_id=1, section="usos", content="x", embedding=None):
    conn.execute(
        "INSERT INTO rag.fragmentos (tela_id, seccion, contenido, embedding) "
        f"VALUES (%s, %s, %s, {embedding or 'NULL'})",
        [fabric_id, section, content],
    )


def has_embedding(conn, section="usos") -> bool:
    row = conn.execute("SELECT embedding IS NOT NULL FROM rag.fragmentos WHERE seccion = %s", [section]).fetchone()
    return bool(row and row[0])


@pytest.fixture()
def conn(database_with_schema):
    with connect(database_with_schema) as conn:
        seed_minimal_catalog(conn)
        yield conn


def test_documents_table_no_longer_exists(conn):
    tables = {
        row[0] for row in conn.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='rag'")
    }
    assert tables == {"fragmentos"}


def test_a_fabric_has_one_fragment_per_section(conn):
    insert_fragment(conn)
    insert_fragment(conn, section="cuidado")  # otra sección de la misma tela: permitido
    with pytest.raises(psycopg.errors.UniqueViolation):
        insert_fragment(conn)


def test_fragment_requires_an_existing_fabric(conn):
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        insert_fragment(conn, fabric_id=99)


def test_deleting_a_fabric_deletes_its_sheet(conn):
    insert_fragment(conn)
    conn.execute("DELETE FROM negocio.telas WHERE id = 1")
    assert conn.execute("SELECT count(*) FROM rag.fragmentos").fetchone() == (0,)


def test_the_identifier_is_assigned_by_the_database(conn):
    insert_fragment(conn, section="usos")
    insert_fragment(conn, section="cuidado")
    ids = [row[0] for row in conn.execute("SELECT id FROM rag.fragmentos")]
    assert len(set(ids)) == 2


def test_section_must_be_one_of_the_four(conn):
    with pytest.raises(psycopg.errors.CheckViolation):
        insert_fragment(conn, section="otra")


def test_indexed_text_is_computed_automatically(conn):
    insert_fragment(conn, content="sofás resistentes a mascotas")
    matches = conn.execute(
        "SELECT count(*) FROM rag.fragmentos WHERE tsv @@ plainto_tsquery('spanish', 'mascota')"
    ).fetchone()
    assert matches == (1,)


def test_fragment_without_vector_is_accepted_and_excluded_from_similarity(conn):
    insert_fragment(conn, section="usos", content="sofás", embedding=VECTOR)
    insert_fragment(conn, section="cuidado", content="lavado")  # sin vector
    found = conn.execute(
        f"SELECT seccion FROM rag.fragmentos WHERE embedding IS NOT NULL ORDER BY embedding <=> {VECTOR} LIMIT 5"
    ).fetchall()
    by_text = conn.execute(
        "SELECT seccion FROM rag.fragmentos WHERE tsv @@ plainto_tsquery('spanish', 'lavado')"
    ).fetchall()
    assert found == [("usos",)] and by_text == [("cuidado",)]


def test_changing_the_text_empties_the_vector(conn):
    insert_fragment(conn, embedding=VECTOR)
    conn.execute("UPDATE rag.fragmentos SET contenido = 'otro texto'")
    assert not has_embedding(conn)


def test_updating_another_column_keeps_the_vector(conn):
    insert_fragment(conn, embedding=VECTOR)
    conn.execute("UPDATE rag.fragmentos SET seccion = 'cuidado'")
    conn.execute("UPDATE rag.fragmentos SET contenido = contenido")  # mismo texto: no cuenta como cambio
    assert has_embedding(conn, "cuidado")


def test_changing_text_and_vector_together_keeps_the_new_vector(conn):
    insert_fragment(conn, embedding=VECTOR)
    conn.execute(f"UPDATE rag.fragmentos SET contenido = 'otro texto', embedding = {OTHER_VECTOR}")
    row = conn.execute("SELECT contenido, embedding = " + OTHER_VECTOR + " FROM rag.fragmentos").fetchone()
    assert row == ("otro texto", True)
