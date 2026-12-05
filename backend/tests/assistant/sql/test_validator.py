import pytest

from app.assistant.sql.errors import RejectedSql
from app.assistant.sql.validator import MAX_ROWS, validate


@pytest.mark.parametrize(
    "query",
    [
        "SELECT tela, precio_metro FROM negocio.v_catalogo WHERE color ILIKE '%rojo%' ORDER BY precio_metro",
        "select Tela from NEGOCIO.V_Catalogo;",
        "SELECT tela FROM negocio.v_catalogo; -- fin",
        "SELECT nombre FROM negocio.telas UNION SELECT nombre FROM negocio.colores",
        "WITH caras AS (SELECT * FROM negocio.variantes WHERE precio_metro > 40) SELECT sku FROM caras",
        "WITH a AS (SELECT id FROM negocio.telas), b AS (SELECT id FROM a) SELECT * FROM b",
        "SELECT nombre FROM negocio.telas WHERE id IN (SELECT tela_id FROM negocio.variantes)",
        "SELECT count(*), round(avg(precio_metro), 2), max(stock_metros) FROM negocio.variantes",
        "SELECT lower(tela), coalesce(lavado, '-'), array_to_string(usos, ', ') FROM negocio.v_catalogo",
        "SELECT tela FROM negocio.v_catalogo WHERE 'sofá' = ANY(usos) AND apto_mascotas",
        "SELECT t.nombre FROM negocio.telas t WHERE t.descripcion_corta = 'DROP TABLE; delete'",
    ],
)
def test_accepts_read_queries_over_the_catalog(query):
    assert validate(query).text.upper().startswith(("SELECT", "WITH"))


@pytest.mark.parametrize(
    "query",
    [
        "DROP TABLE negocio.telas",
        "dRoP /* ups */ TaBlE negocio.telas",
        "UPDATE negocio.variantes SET precio_metro = 1",
        "DELETE FROM negocio.telas",
        "INSERT INTO negocio.fibras (nombre) VALUES ('x')",
        "TRUNCATE negocio.telas",
        "ALTER TABLE negocio.telas ADD COLUMN x int",
        "CREATE TABLE negocio.x (id int)",
        "GRANT SELECT ON negocio.telas TO public",
        "SET statement_timeout = 0",
        "COPY negocio.telas TO '/tmp/x'",
        "EXPLAIN ANALYZE DELETE FROM negocio.telas",
        "SELECT nombre FROM negocio.telas; DELETE FROM negocio.telas",
        "SELECT 1 -- inocente\n; DROP TABLE negocio.telas",
        "WITH d AS (DELETE FROM negocio.telas RETURNING *) SELECT * FROM d",
        "SELECT * INTO negocio.copia FROM negocio.telas",
        "SELECT * FROM negocio.telas FOR UPDATE",
        "SELECT * FROM negocio.telas FOR SHARE",
        "(((",
        "",
        "hola, dame las telas",
    ],
)
def test_rejects_everything_that_is_not_a_single_read(query):
    with pytest.raises(RejectedSql):
        validate(query)


@pytest.mark.parametrize(
    "query",
    [
        "SELECT * FROM chat.mensajes",
        "SELECT * FROM rag.fragmentos",
        "SELECT * FROM pg_catalog.pg_user",
        "SELECT * FROM information_schema.tables",
        "SELECT * FROM telas",
        "SELECT * FROM pg_user",
        'SELECT * FROM "Negocio".telas',
        "SELECT * FROM otra.negocio.telas",
        "TABLE chat.mensajes",
        "SELECT * FROM ONLY chat.mensajes",
        "SELECT nombre FROM negocio.telas WHERE id IN (SELECT id FROM chat.mensajes)",
        "SELECT nombre FROM negocio.telas UNION SELECT contenido FROM chat.mensajes",
        # El nombre del WITH no vale dentro de su propia definición ni fuera de su alcance.
        "WITH pg_user AS (SELECT * FROM pg_user) SELECT * FROM pg_user",
        "SELECT * FROM (WITH x AS (SELECT 1) SELECT * FROM x) s, x",
        "WITH a AS (SELECT * FROM b), b AS (SELECT 1) SELECT * FROM a",
    ],
)
def test_rejects_tables_outside_the_catalog(query):
    with pytest.raises(RejectedSql, match="Tabla no permitida"):
        validate(query)


@pytest.mark.parametrize(
    ("query", "function"),
    [
        ("SELECT pg_sleep(60)", "pg_sleep"),
        ("SELECT pg_catalog.pg_sleep(60)", "pg_sleep"),
        ("SELECT * FROM pg_read_file('/etc/passwd')", "pg_read_file"),
        ("SELECT set_config('statement_timeout', '0', false)", "set_config"),
        ("SELECT query_to_xml('select * from chat.mensajes', true, true, '')", "query_to_xml"),
        ("SELECT current_user", "current_user"),
        ("SELECT user", "user"),
        ("SELECT version()", "version"),
    ],
)
def test_rejects_dangerous_functions_and_names_them(query, function):
    with pytest.raises(RejectedSql, match=f"(?i)Función no permitida: .*{function}"):
        validate(query)


def test_rejects_casts_that_read_system_catalogs():
    with pytest.raises(RejectedSql, match="Conversión"):
        validate("SELECT 'chat.mensajes'::regclass")


@pytest.mark.parametrize(
    ("tail", "expected"),
    [
        ("", MAX_ROWS),
        (" LIMIT 5", 5),
        (" LIMIT 100000", MAX_ROWS),
        (" LIMIT ALL", MAX_ROWS),
        (" LIMIT 2 + 3", MAX_ROWS),
        (" FETCH FIRST 5000 ROWS ONLY", MAX_ROWS),
        (" FETCH FIRST 7 ROWS ONLY", 7),
    ],
)
def test_always_leaves_a_bounded_limit(tail, expected):
    assert validate(f"SELECT nombre FROM negocio.telas{tail}").text.endswith(f"LIMIT {expected}")


def test_a_limit_inside_a_subquery_does_not_count():
    text = validate("SELECT * FROM (SELECT nombre FROM negocio.telas LIMIT 3) s").text
    assert "LIMIT 3" in text and text.endswith(f"LIMIT {MAX_ROWS}")


def test_a_union_gets_one_limit_and_the_offset_stays():
    text = validate("SELECT 1 UNION SELECT 2 OFFSET 1").text
    assert f"LIMIT {MAX_ROWS}" in text and "OFFSET 1" in text


def test_comments_never_reach_the_database():
    assert "secreto" not in validate("SELECT nombre /* secreto */ FROM negocio.telas -- secreto").text
