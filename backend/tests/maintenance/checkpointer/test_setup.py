import pytest

from app.loader.maintenance.checkpointer import setup

from ...support.helpers import connect

pytestmark = pytest.mark.integration

TABLES = ("checkpoints", "checkpoint_blobs", "checkpoint_writes", "checkpoint_migrations", "store", "store_vectors")


def test_url_carries_the_chat_schema():
    url = setup.url_with_schema("postgresql://carga:x@h:5432/romantex", "chat")
    assert url.endswith("options=-c%20search_path%3Dchat")


def test_creates_the_memory_tables_in_chat_and_app_uses_them(loader_settings, server):
    setup.create_tables(loader_settings)
    with connect(server) as conn:
        created = {
            row[0]
            for row in conn.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'chat'")
        }
    assert set(TABLES) <= created
    with connect(server, "app") as conn:
        for table in TABLES:
            conn.execute(f"SELECT count(*) FROM chat.{table}")  # type: ignore[arg-type]
        conn.execute("DELETE FROM chat.checkpoint_writes")


def test_a_second_run_does_not_fail(loader_settings):
    setup.create_tables(loader_settings)
    setup.create_tables(loader_settings)
