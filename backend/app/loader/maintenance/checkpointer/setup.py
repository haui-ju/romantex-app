from langgraph.checkpoint.postgres import PostgresSaver

from ....common.database import url_with_schema
from ...settings import LoaderSettings


def create_tables(settings: LoaderSettings) -> None:
    settings.require("loader_database_url")
    with PostgresSaver.from_conn_string(url_with_schema(settings.loader_database_url, "chat")) as saver:
        saver.setup()
