import pytest

from app.carga import checkpointer
from app.carga.config import Config

from . import entorno_bd
from .test_esquema_negocio import conectar

pytestmark = pytest.mark.integracion


@pytest.fixture()
def config(base_con_estructura):
    return Config(url_carga=base_con_estructura.url("carga", entorno_bd.BASE_PRUEBAS))


def test_la_url_lleva_el_esquema_chat():
    url = checkpointer.url_con_esquema("postgresql://carga:x@h:5432/romantex", "chat")
    assert url.endswith("options=-c%20search_path%3Dchat")


def test_crea_las_cuatro_tablas_en_chat_y_app_las_usa(config, servidor):
    checkpointer.crear_tablas(config)
    with conectar(servidor) as conn:
        tablas = {fila[0] for fila in conn.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'chat'")}
    assert {"checkpoints", "checkpoint_blobs", "checkpoint_writes", "checkpoint_migrations"} <= tablas
    with conectar(servidor, "app") as conn:
        for tabla in ("checkpoints", "checkpoint_blobs", "checkpoint_writes", "checkpoint_migrations"):
            conn.execute(f"SELECT count(*) FROM chat.{tabla}")
        conn.execute("DELETE FROM chat.checkpoint_writes")


def test_una_segunda_ejecucion_no_falla(config):
    checkpointer.crear_tablas(config)
    checkpointer.crear_tablas(config)
