import psycopg
from pgvector import Vector

from . import bd, origen
from .config import Config
from .vectores import Vectorizador, calcular, vectorizador_openai

INSERTAR_FRAGMENTO = (
    "INSERT INTO rag.fragmentos (id, documento_id, tela_id, seccion, contenido, embedding) "
    "VALUES (%s, %s, %s, %s, %s, %s)"
)


def esta_vigente(conn: psycopg.Connection, documento: dict[str, str], cantidad_fragmentos: int) -> bool:
    fila = conn.execute(
        "SELECT hash, (SELECT count(*) FROM rag.fragmentos WHERE documento_id = d.id) FROM rag.documentos d WHERE id = %s",
        [documento["id"]],
    ).fetchone()
    return fila is not None and fila == (documento["hash"], cantidad_fragmentos)


def reemplazar_fragmentos(
    conn: psycopg.Connection, documento: dict[str, str], fragmentos: list[dict[str, str]], vectores: list[list[float]]
) -> None:
    with conn.transaction():
        conn.execute("DELETE FROM rag.fragmentos WHERE documento_id = %s", [documento["id"]])
        for fragmento, vector in zip(fragmentos, vectores):
            conn.execute(
                INSERTAR_FRAGMENTO,
                [fragmento["id"], documento["id"], fragmento["tela_id"], fragmento["seccion"], fragmento["contenido"], Vector(vector)],
            )
        conn.execute("UPDATE rag.documentos SET hash = %s WHERE id = %s", [documento["hash"], documento["id"]])


def calcular_embeddings(config: Config, vectorizar: Vectorizador | None = None) -> int:
    config.exigir("url_carga", "openai_api_key")
    vectorizar = vectorizar or vectorizador_openai(config.openai_api_key)
    fragmentos_de: dict[str, list[dict[str, str]]] = {}
    for fragmento in origen.leer_filas(config.catalogo_dir, "fragmentos"):
        fragmentos_de.setdefault(fragmento["documento_id"], []).append(fragmento)
    with bd.conectar(config.url_carga) as conn:
        pendientes = [
            documento
            for documento in origen.leer_filas(config.catalogo_dir, "documentos")
            if not esta_vigente(conn, documento, len(fragmentos_de.get(documento["id"], [])))
        ]
        textos = [f["contenido"] for d in pendientes for f in fragmentos_de[d["id"]]]
        vectores = iter(calcular(textos, vectorizar)) if textos else iter(())
        for documento in pendientes:
            fragmentos = fragmentos_de[documento["id"]]
            reemplazar_fragmentos(conn, documento, fragmentos, [next(vectores) for _ in fragmentos])
    return len(pendientes)
