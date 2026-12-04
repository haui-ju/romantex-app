import psycopg
from pgvector import Vector

INSERT_FRAGMENT = (
    "INSERT INTO rag.fragmentos (id, documento_id, tela_id, seccion, contenido, embedding) "
    "VALUES (%s, %s, %s, %s, %s, %s)"
)


def is_current(conn: psycopg.Connection, document: dict[str, str], fragment_count: int) -> bool:
    """Un documento está vigente si su hash y su cantidad de fragmentos coinciden con los del CSV."""
    row = conn.execute(
        "SELECT hash, (SELECT count(*) FROM rag.fragmentos WHERE documento_id = d.id) "
        "FROM rag.documentos d WHERE id = %s",
        [document["id"]],
    ).fetchone()
    return row is not None and row == (document["hash"], fragment_count)


def replace_fragments(
    conn: psycopg.Connection,
    document: dict[str, str],
    fragments: list[dict[str, str]],
    vectors: list[list[float]],
) -> None:
    # Una transacción por documento: si falla a medias, el documento sigue con su versión anterior.
    with conn.transaction():
        conn.execute("DELETE FROM rag.fragmentos WHERE documento_id = %s", [document["id"]])
        for fragment, vector in zip(fragments, vectors, strict=True):
            conn.execute(
                INSERT_FRAGMENT,
                [
                    fragment["id"], document["id"], fragment["tela_id"], fragment["seccion"],
                    fragment["contenido"], Vector(vector),
                ],
            )  # fmt: skip
        conn.execute("UPDATE rag.documentos SET hash = %s WHERE id = %s", [document["hash"], document["id"]])
