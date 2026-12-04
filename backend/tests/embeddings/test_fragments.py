import csv
import json
import shutil
from pathlib import Path

import pytest

from app.loader.embeddings.service import compute_fragment_embeddings

from ..support.fakes import FakeEmbedder, fake_vector
from ..support.helpers import REAL_CATALOG, connect, count_rows

pytestmark = pytest.mark.integration


def copy_with_modified_sheet(target: Path) -> Path:
    """Copia los CSV y cambia el texto de un fragmento y el hash de su documento (el primero de cada tabla)."""
    shutil.copytree(REAL_CATALOG / "csv", target / "csv")
    for table, (field, value) in (
        ("fragmentos", ("contenido", "Texto nuevo de la ficha.")),
        ("documentos", ("hash", "hash-nuevo")),
    ):
        path = target / "csv" / f"{table}.csv"
        with open(path, encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        rows[0][field] = value
        with open(path, "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    return target


def test_all_fragments_get_their_embedding(catalog_settings, server):
    fake = FakeEmbedder()
    assert compute_fragment_embeddings(catalog_settings, fake) == 20
    assert count_rows(server, "rag.fragmentos") == 80
    with connect(server) as conn:
        dimensions = {row[0] for row in conn.execute("SELECT vector_dims(embedding) FROM rag.fragmentos")}
    assert dimensions == {1536} and fake.texts == 80 and fake.calls == 1


def test_the_second_run_does_not_call_the_service(catalog_settings):
    compute_fragment_embeddings(catalog_settings, FakeEmbedder())
    fake = FakeEmbedder()
    assert compute_fragment_embeddings(catalog_settings, fake) == 0
    assert fake.calls == 0


def test_changing_a_sheet_recomputes_only_its_four_fragments(catalog_settings, server, tmp_path):
    compute_fragment_embeddings(catalog_settings, FakeEmbedder())
    with connect(server) as conn:
        before = dict(conn.execute("SELECT id, embedding::text FROM rag.fragmentos WHERE documento_id <> 1"))
    changed = catalog_settings.model_copy(update={"catalog_dir": copy_with_modified_sheet(tmp_path / "salida")})
    fake = FakeEmbedder()
    assert compute_fragment_embeddings(changed, fake) == 1
    assert fake.texts == 4
    with connect(server) as conn:
        after = dict(conn.execute("SELECT id, embedding::text FROM rag.fragmentos WHERE documento_id <> 1"))
        first = conn.execute("SELECT embedding::text FROM rag.fragmentos WHERE id = 1").fetchone()[0]
    assert after == before
    assert json.loads(first) == pytest.approx(fake_vector("Texto nuevo de la ficha."), abs=1e-6)


def test_a_service_error_leaves_no_partial_fragments_and_can_be_repeated(catalog_settings, server):
    def down(texts):
        raise RuntimeError("servicio caído")

    with pytest.raises(RuntimeError):
        compute_fragment_embeddings(catalog_settings, down)
    assert count_rows(server, "rag.fragmentos") == 0
    assert compute_fragment_embeddings(catalog_settings, FakeEmbedder()) == 20
    assert count_rows(server, "rag.fragmentos") == 80
