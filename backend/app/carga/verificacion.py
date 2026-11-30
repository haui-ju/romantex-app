import psycopg

from . import bd, origen
from .config import Config
from .vectores import DIMENSIONES

PRIVILEGIOS = ("SELECT", "INSERT", "UPDATE", "DELETE")
ESQUEMAS = ("negocio", "rag", "diccionario_datos", "chat")
TABLAS_CON_EMBEDDING = ("rag.fragmentos", "diccionario_datos.tablas", "diccionario_datos.columnas", "diccionario_datos.ejemplos")


class VerificacionFallida(Exception):
    def __init__(self, problemas: list[str]):
        super().__init__(f"{len(problemas)} problema(s)")
        self.problemas = problemas


def privilegios_esperados(usuario: str, esquema: str) -> set[str]:
    if usuario == "app":
        return set(PRIVILEGIOS) if esquema == "chat" else {"SELECT"}
    return {"SELECT"} if esquema == "negocio" else set()


def verificar_conteos(conn: psycopg.Connection, config: Config) -> list[str]:
    problemas = []
    for tabla in origen.TABLAS:
        esperadas = len(origen.leer_filas(config.catalogo_dir, tabla))
        reales = conn.execute(f"SELECT count(*) FROM {origen.ESQUEMA_DE[tabla]}.{tabla}").fetchone()[0]
        if reales != esperadas:
            problemas.append(f"{origen.ESQUEMA_DE[tabla]}.{tabla}: tiene {reales} filas y el CSV tiene {esperadas}")
    return problemas


def verificar_embeddings(conn: psycopg.Connection) -> list[str]:
    problemas = []
    for tabla in TABLAS_CON_EMBEDDING:
        malos = conn.execute(f"SELECT count(*) FROM {tabla} WHERE vector_dims(embedding) <> %s", [DIMENSIONES]).fetchone()[0]
        if malos:
            problemas.append(f"{tabla}: {malos} filas sin embedding de {DIMENSIONES} dimensiones")
        if conn.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0] == 0:
            problemas.append(f"{tabla}: está vacía")
    return problemas


def verificar_permisos(conn: psycopg.Connection) -> list[str]:
    tablas = conn.execute(
        "SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema = ANY(%s) ORDER BY 1, 2",
        [list(ESQUEMAS)],
    ).fetchall()
    problemas = []
    for usuario in ("app", "sql_lector"):
        for esquema, tabla in tablas:
            esperados = privilegios_esperados(usuario, esquema)
            for privilegio in PRIVILEGIOS:
                tiene = conn.execute("SELECT has_table_privilege(%s, %s, %s)", [usuario, f"{esquema}.{tabla}", privilegio]).fetchone()[0]
                if tiene != (privilegio in esperados):
                    problemas.append(f"{usuario} {'tiene' if tiene else 'no tiene'} {privilegio} en {esquema}.{tabla}")
    return problemas


def verificar_ejemplos(conn: psycopg.Connection, url_sql_lector: str) -> list[str]:
    ejemplos = conn.execute("SELECT pregunta, sql FROM diccionario_datos.ejemplos ORDER BY id").fetchall()
    problemas = []
    with psycopg.connect(url_sql_lector) as lector:
        for pregunta, sql in ejemplos:
            try:
                filas = lector.execute(sql).fetchall()
            except psycopg.Error as error:
                lector.rollback()
                problemas.append(f"ejemplo «{pregunta}»: {str(error).splitlines()[0]}")
                continue
            if not filas:
                problemas.append(f"ejemplo «{pregunta}»: no devuelve filas")
    return problemas


def verificar(config: Config) -> None:
    config.exigir("url_carga", "url_sql_lector")
    with bd.conectar(config.url_carga) as conn:
        problemas = [
            *verificar_conteos(conn, config),
            *verificar_embeddings(conn),
            *verificar_permisos(conn),
            *verificar_ejemplos(conn, config.url_sql_lector),
        ]
    if problemas:
        raise VerificacionFallida(problemas)
