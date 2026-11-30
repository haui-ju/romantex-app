import re
from pathlib import Path

import pytest

from . import entorno_bd
from .test_esquema_negocio import conectar

pytestmark = pytest.mark.integracion

DB_MD = entorno_bd.BACKEND.parents[2] / "db.md"
EQUIVALENTES = {
    "int": "integer",
    "int[]": "integer[]",
    "timestamptz": "timestamp with time zone",
    "char(7)": "character(7)",
}


def tablas_de_db_md(ruta: Path = DB_MD) -> dict[tuple[str, str], dict[str, dict]]:
    texto = ruta.read_text(encoding="utf-8")
    seccion = texto[texto.find("## 4."):texto.find("\n## 5.")]
    tablas, actual = {}, None
    for linea in seccion.splitlines():
        encabezado = re.match(r"\*\*`(\w+)\.(\w+)`\*\*", linea)
        if encabezado:
            actual = (encabezado.group(1), encabezado.group(2))
            tablas[actual] = {}
        elif actual and linea.startswith("|"):
            celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
            if len(celdas) >= 3 and celdas[0] not in ("", "Columna") and not set(celdas[0]) <= set("-: "):
                tipo = celdas[1].replace("`", "")
                tablas[actual][celdas[0]] = {"tipo": EQUIVALENTES.get(tipo, tipo), "pk": bool(re.search(r"\bPK\b", celdas[2]))}
        elif linea.startswith(("**", "#")) and not linea.startswith("**`"):
            actual = None
    return tablas


def tablas_creadas(conn) -> dict[tuple[str, str], dict[str, dict]]:
    columnas = conn.execute(
        """
        SELECT n.nspname, c.relname, a.attname, format_type(a.atttypid, a.atttypmod),
               EXISTS (SELECT 1 FROM pg_index i WHERE i.indrelid = c.oid AND i.indisprimary AND a.attnum = ANY (i.indkey))
        FROM pg_attribute a
        JOIN pg_class c ON c.oid = a.attrelid AND c.relkind = 'r'
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = ANY(%s) AND a.attnum > 0 AND NOT a.attisdropped
        ORDER BY 1, 2, a.attnum
        """,
        [list(entorno_bd.ESQUEMAS)],
    ).fetchall()
    tablas = {}
    for esquema, tabla, columna, tipo, pk in columnas:
        tablas.setdefault((esquema, tabla), {})[columna] = {"tipo": tipo, "pk": pk}
    return tablas


def test_las_tablas_coinciden_con_db_md(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        creadas = tablas_creadas(conn)
    esperadas = tablas_de_db_md()
    assert set(creadas) == set(esperadas)
    for tabla, columnas in esperadas.items():
        assert creadas[tabla] == columnas, tabla


def test_el_parser_detecta_un_tipo_distinto(tmp_path):
    md = tmp_path / "db.md"
    md.write_text(
        "## 4. Tablas\n\n**`negocio.telas`**\n\n| Columna | Tipo | Restricciones |\n|---|---|---|\n| id | bigint | PK |\n\n## 5. x\n"
    )
    assert tablas_de_db_md(md)[("negocio", "telas")]["id"] == {"tipo": "bigint", "pk": True}


def test_los_cinco_sql_se_pueden_ejecutar_dos_veces_sin_cambiar_nada(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        antes = tablas_creadas(conn)
        conversaciones = conn.execute("SELECT count(*) FROM chat.conversaciones").fetchone()[0]
    entorno_bd.ejecutar_sql_backend(base_con_estructura)
    with conectar(base_con_estructura) as conn:
        assert tablas_creadas(conn) == antes
        assert conn.execute("SELECT count(*) FROM chat.conversaciones").fetchone()[0] == conversaciones == 1
