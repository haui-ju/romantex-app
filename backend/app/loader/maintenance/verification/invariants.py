import psycopg

from ...database.queries import dynamic_sql
from ...seed.repository import IDENTITY_TABLES

SECTIONS = ("descripcion", "usos", "especificaciones", "cuidado")


def verify_invariants(conn: psycopg.Connection) -> list[str]:
    """Reglas que debe cumplir el catálogo vivo, sin compararlo con ningún archivo.

    Las llaves foráneas no se revisan: la base ya las impone.
    """
    problems = []
    if conn.execute("SELECT NOT EXISTS (SELECT 1 FROM negocio.telas)").fetchone() == (True,):
        problems.append("negocio.telas: está vacía; ejecuta `semilla`")
    problems += _missing_sections(conn)
    problems += _fibers_not_adding_to_100(conn)
    problems += _misaligned_sequences(conn)
    return problems


def _missing_sections(conn: psycopg.Connection) -> list[str]:
    rows = conn.execute(
        "SELECT t.codigo, s.seccion FROM negocio.telas t CROSS JOIN unnest(%s::text[]) AS s(seccion) "
        "WHERE NOT EXISTS (SELECT 1 FROM rag.fragmentos f WHERE f.tela_id = t.id AND f.seccion = s.seccion) "
        "ORDER BY t.codigo, s.seccion",
        [list(SECTIONS)],
    ).fetchall()
    return [f"rag.fragmentos: a la tela {code} le falta la sección «{section}»" for code, section in rows]


def _fibers_not_adding_to_100(conn: psycopg.Connection) -> list[str]:
    # Una tela sin fibras tampoco suma 100: por eso se parte de `telas` y no de `tela_fibras`.
    rows = conn.execute(
        "SELECT t.codigo, coalesce(sum(tf.porcentaje), 0) FROM negocio.telas t "
        "LEFT JOIN negocio.tela_fibras tf ON tf.tela_id = t.id GROUP BY t.id, t.codigo "
        "HAVING coalesce(sum(tf.porcentaje), 0) <> 100 ORDER BY t.codigo"
    ).fetchall()
    return [
        f"negocio.tela_fibras: las fibras de la tela {code} suman {total} y deben sumar 100" for code, total in rows
    ]


def _misaligned_sequences(conn: psycopg.Connection) -> list[str]:
    problems = []
    for table in IDENTITY_TABLES:
        sequence = conn.execute("SELECT pg_get_serial_sequence(%s, 'id')", [table]).fetchone()
        assert sequence is not None and sequence[0] is not None
        # `last_value` solo cuenta si la secuencia ya se usó (`is_called`).
        state = conn.execute(dynamic_sql(f"SELECT last_value, is_called FROM {sequence[0]}")).fetchone()
        highest = conn.execute(dynamic_sql(f"SELECT max(id) FROM {table}")).fetchone()
        assert state is not None and highest is not None
        last = state[0] if state[1] else 0
        if highest[0] is not None and highest[0] > last:
            problems.append(f"{table}: la secuencia está en {last} y el mayor id es {highest[0]}")
    return problems
