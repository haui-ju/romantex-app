from dataclasses import dataclass
from pathlib import Path

import psycopg
import yaml
from pgvector import Vector

from . import bd
from .config import Config
from .vectores import Vectorizador, calcular, vectorizador_openai

DIRECTORIO = Path(__file__).resolve().parents[2] / "diccionario"
ESQUEMA, VISTA = "negocio", "v_catalogo"
TABLAS_DEL_EJEMPLO = [f"{ESQUEMA}.{VISTA}"]


class DiccionarioInvalido(Exception):
    pass


@dataclass
class Tabla:
    descripcion: str
    embedding: Vector | None = None

    def texto(self) -> str:
        return f"{ESQUEMA}.{VISTA}: {self.descripcion}"


@dataclass
class Columna:
    nombre: str
    tipo: str
    descripcion: str
    valores_ejemplo: list[str] | None
    sinonimos: list[str] | None
    embedding: Vector | None = None

    def texto(self) -> str:
        partes = [f"{ESQUEMA}.{VISTA}.{self.nombre} ({self.tipo}): {self.descripcion}"]
        if self.sinonimos:
            partes.append("También se dice: " + ", ".join(self.sinonimos) + ".")
        if self.valores_ejemplo:
            partes.append("Valores: " + ", ".join(self.valores_ejemplo) + ".")
        return " ".join(partes)


@dataclass
class Ejemplo:
    pregunta: str
    sql: str
    tablas_usadas: list[str]
    embedding: Vector | None = None

    def texto(self) -> str:
        return self.pregunta


def leer_definiciones(directorio: Path) -> tuple[dict, list[dict]]:
    vista = yaml.safe_load((directorio / "v_catalogo.yaml").read_text(encoding="utf-8"))
    ejemplos = yaml.safe_load((directorio / "ejemplos.yaml").read_text(encoding="utf-8"))["ejemplos"]
    return vista, ejemplos


def columnas_de_la_vista(conn: psycopg.Connection) -> list[tuple[str, str]]:
    return conn.execute(
        "SELECT attname, format_type(atttypid, atttypmod) FROM pg_attribute "
        "WHERE attrelid = %s::regclass AND attnum > 0 AND NOT attisdropped ORDER BY attnum",
        [f"{ESQUEMA}.{VISTA}"],
    ).fetchall()


def valores_distintos(conn: psycopg.Connection, columna: str, es_lista: bool) -> list[str]:
    origen = f"unnest({columna})" if es_lista else columna
    filas = conn.execute(f"SELECT DISTINCT {origen}::text FROM {ESQUEMA}.{VISTA} WHERE {columna} IS NOT NULL ORDER BY 1")
    return [valor for (valor,) in filas]


def armar_columnas(conn: psycopg.Connection, definicion: dict) -> list[Columna]:
    reales = columnas_de_la_vista(conn)
    nombres_reales = {nombre for nombre, _ in reales}
    nombres_descritos = set(definicion["columnas"])
    if nombres_reales != nombres_descritos:
        raise DiccionarioInvalido(
            f"las columnas de {ESQUEMA}.{VISTA} y las del diccionario no coinciden: "
            f"faltan {sorted(nombres_reales - nombres_descritos)}, sobran {sorted(nombres_descritos - nombres_reales)}"
        )
    columnas = []
    for nombre, tipo in reales:
        columna = definicion["columnas"][nombre]
        modo = columna.get("valores")
        columnas.append(
            Columna(
                nombre, tipo, columna["descripcion"],
                valores_distintos(conn, nombre, modo == "distintos_de_lista") if modo else None,
                columna.get("sinonimos") or None,
            )
        )
    return columnas


def recuperar_embeddings(conn: psycopg.Connection, tabla: Tabla, columnas: list[Columna], ejemplos: list[Ejemplo]) -> None:
    fila = conn.execute(
        "SELECT descripcion, embedding FROM diccionario_datos.tablas WHERE esquema = %s AND nombre = %s", [ESQUEMA, VISTA]
    ).fetchone()
    if fila and fila[0] == tabla.descripcion:
        tabla.embedding = fila[1]
    for columna in columnas:
        fila = conn.execute(
            "SELECT c.tipo, c.descripcion, c.valores_ejemplo, c.sinonimos, c.embedding FROM diccionario_datos.columnas c "
            "JOIN diccionario_datos.tablas t ON t.id = c.tabla_id WHERE t.esquema = %s AND t.nombre = %s AND c.nombre = %s",
            [ESQUEMA, VISTA, columna.nombre],
        ).fetchone()
        if fila and tuple(fila[:4]) == (columna.tipo, columna.descripcion, columna.valores_ejemplo, columna.sinonimos):
            columna.embedding = fila[4]
    for ejemplo in ejemplos:
        fila = conn.execute("SELECT embedding FROM diccionario_datos.ejemplos WHERE pregunta = %s", [ejemplo.pregunta]).fetchone()
        ejemplo.embedding = fila[0] if fila else None


def completar_embeddings(filas: list, vectorizar: Vectorizador) -> None:
    pendientes = [fila for fila in filas if fila.embedding is None]
    if pendientes:
        for fila, vector in zip(pendientes, calcular([fila.texto() for fila in pendientes], vectorizar)):
            fila.embedding = Vector(vector)


def guardar(conn: psycopg.Connection, tabla: Tabla, columnas: list[Columna], ejemplos: list[Ejemplo]) -> None:
    tabla_id = conn.execute(
        "INSERT INTO diccionario_datos.tablas (esquema, nombre, descripcion, embedding) VALUES (%s, %s, %s, %s) "
        "ON CONFLICT (esquema, nombre) DO UPDATE SET descripcion = EXCLUDED.descripcion, embedding = EXCLUDED.embedding "
        "RETURNING id",
        [ESQUEMA, VISTA, tabla.descripcion, tabla.embedding],
    ).fetchone()[0]
    conn.execute(
        "DELETE FROM diccionario_datos.columnas WHERE tabla_id = %s AND nombre <> ALL(%s)",
        [tabla_id, [columna.nombre for columna in columnas]],
    )
    for c in columnas:
        conn.execute(
            "INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, valores_ejemplo, sinonimos, embedding) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (tabla_id, nombre) DO UPDATE SET tipo = EXCLUDED.tipo, "
            "descripcion = EXCLUDED.descripcion, valores_ejemplo = EXCLUDED.valores_ejemplo, "
            "sinonimos = EXCLUDED.sinonimos, embedding = EXCLUDED.embedding",
            [tabla_id, c.nombre, c.tipo, c.descripcion, c.valores_ejemplo, c.sinonimos, c.embedding],
        )
    conn.execute("DELETE FROM diccionario_datos.ejemplos WHERE pregunta <> ALL(%s)", [[e.pregunta for e in ejemplos]])
    for e in ejemplos:
        actualizados = conn.execute(
            "UPDATE diccionario_datos.ejemplos SET sql = %s, tablas_usadas = %s WHERE pregunta = %s",
            [e.sql, e.tablas_usadas, e.pregunta],
        ).rowcount
        if not actualizados:
            conn.execute(
                "INSERT INTO diccionario_datos.ejemplos (pregunta, sql, tablas_usadas, embedding) VALUES (%s, %s, %s, %s)",
                [e.pregunta, e.sql, e.tablas_usadas, e.embedding],
            )


def cargar(config: Config, vectorizar: Vectorizador | None = None, directorio: Path = DIRECTORIO) -> None:
    config.exigir("url_carga", "openai_api_key")
    vectorizar = vectorizar or vectorizador_openai(config.openai_api_key)
    definicion, definiciones_ejemplos = leer_definiciones(directorio)
    ejemplos = [
        Ejemplo(e["pregunta"], e["sql"].strip(), e.get("tablas_usadas", TABLAS_DEL_EJEMPLO)) for e in definiciones_ejemplos
    ]
    with bd.conectar(config.url_carga) as conn:
        tabla = Tabla(definicion["descripcion"].strip())
        columnas = armar_columnas(conn, definicion)
        recuperar_embeddings(conn, tabla, columnas, ejemplos)
        completar_embeddings([tabla, *columnas, *ejemplos], vectorizar)
        with conn.transaction():
            guardar(conn, tabla, columnas, ejemplos)
