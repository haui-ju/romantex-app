import psycopg

from . import bd, origen
from .config import Config

TABLAS_A_CARGAR = (*origen.TABLAS[:8], "documentos")
NO_ACTUALIZAR = {"documentos": {"hash"}}
CAMPOS_DE_IMAGEN = ("imagen_miniatura_url", "imagen_url")


def url_completa(ruta: str, base: str) -> str:
    if not base or ruta.startswith(("http://", "https://")):
        return ruta
    return f"{base}/{ruta}"


def preparar_fila(tabla: str, fila: dict[str, str], cdn_base_url: str) -> dict[str, str]:
    if tabla != "variantes":
        return fila
    return {**fila, **{campo: url_completa(fila[campo], cdn_base_url) for campo in CAMPOS_DE_IMAGEN}}


def cargar_tabla(conn: psycopg.Connection, tabla: str, config: Config) -> None:
    esquema = origen.ESQUEMA_DE[tabla]
    destino = f"{esquema}.{tabla}"
    columnas = bd.columnas_cargables(conn, esquema, tabla)
    llave = bd.llave_primaria(conn, esquema, tabla)
    lista = ", ".join(columnas)
    temporal = f"carga_{tabla}"
    conn.execute(f"CREATE TEMP TABLE {temporal} ON COMMIT DROP AS SELECT {lista} FROM {destino} WITH NO DATA")
    with conn.cursor().copy(f"COPY {temporal} ({lista}) FROM STDIN") as copia:
        for fila in origen.leer_filas(config.catalogo_dir, tabla):
            fila = preparar_fila(tabla, fila, config.cdn_base_url)
            copia.write_row([fila[columna] for columna in columnas])
    actualizables = [c for c in columnas if c not in llave and c not in NO_ACTUALIZAR.get(tabla, ())]
    accion = "DO UPDATE SET " + ", ".join(f"{c} = EXCLUDED.{c}" for c in actualizables) if actualizables else "DO NOTHING"
    conn.execute(
        f"INSERT INTO {destino} ({lista}) SELECT {lista} FROM {temporal} ON CONFLICT ({', '.join(llave)}) {accion}"
    )


def cargar(config: Config) -> None:
    config.exigir("url_carga")
    with bd.conectar(config.url_carga) as conn:
        esperadas = {tabla: bd.columnas_cargables(conn, origen.ESQUEMA_DE[tabla], tabla) for tabla in origen.TABLAS}
        origen.validar_origen(config.catalogo_dir, esperadas)
        with conn.transaction():
            for tabla in TABLAS_A_CARGAR:
                cargar_tabla(conn, tabla, config)
