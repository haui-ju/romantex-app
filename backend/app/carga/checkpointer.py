from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit

from langgraph.checkpoint.postgres import PostgresSaver

from .config import Config


def url_con_esquema(url: str, esquema: str) -> str:
    partes = urlsplit(url)
    consulta = [*parse_qsl(partes.query), ("options", f"-c search_path={esquema}")]
    return urlunsplit(partes._replace(query=urlencode(consulta, quote_via=quote)))


def crear_tablas(config: Config) -> None:
    config.exigir("url_carga")
    with PostgresSaver.from_conn_string(url_con_esquema(config.url_carga, "chat")) as guardador:
        guardador.setup()
