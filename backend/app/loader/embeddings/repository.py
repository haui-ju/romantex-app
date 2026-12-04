import psycopg
from pgvector import Vector

# Un fragmento (id, texto) que espera su vector.
Fragment = tuple[int, str]

PENDING = "SELECT id, contenido FROM rag.fragmentos WHERE embedding IS NULL ORDER BY id"
ALL = "SELECT id, contenido FROM rag.fragmentos ORDER BY id"


def fragments_to_embed(conn: psycopg.Connection, force: bool) -> list[Fragment]:
    """Los fragmentos sin vector; con `force`, todos."""
    return conn.execute(ALL if force else PENDING).fetchall()


def save_vectors(conn: psycopg.Connection, fragments: list[Fragment], vectors: list[list[float]]) -> int:
    """Guarda los vectores en una sola transacción y devuelve cuántos quedaron guardados.

    Se compara también el texto: si alguien lo editó mientras se calculaba, ese vector ya no le corresponde y se
    descarta (el fragmento sigue vacío por el trigger y la próxima corrida lo calcula).
    """
    saved = 0
    with conn.transaction():
        for (fragment_id, text), vector in zip(fragments, vectors, strict=True):
            cursor = conn.execute(
                "UPDATE rag.fragmentos SET embedding = %s WHERE id = %s AND contenido = %s",
                [Vector(vector), fragment_id, text],
            )
            saved += cursor.rowcount
    return saved
