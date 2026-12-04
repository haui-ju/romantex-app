import psycopg

from ...database.queries import dynamic_sql


def verify_examples(conn: psycopg.Connection, sql_reader_url: str) -> list[str]:
    """Corre cada SQL de ejemplo con `sql_lector` y exige que no falle y devuelva filas."""
    examples = conn.execute("SELECT pregunta, sql FROM diccionario_datos.ejemplos ORDER BY id").fetchall()
    problems = []
    with psycopg.connect(sql_reader_url) as reader:
        for question, sql in examples:
            try:
                rows = reader.execute(dynamic_sql(sql)).fetchall()
            except psycopg.Error as error:
                reader.rollback()
                problems.append(f"ejemplo «{question}»: {str(error).splitlines()[0]}")
                continue
            if not rows:
                problems.append(f"ejemplo «{question}»: no devuelve filas")
    return problems
