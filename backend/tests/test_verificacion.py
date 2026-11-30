import shutil

import pytest
import yaml

from app.carga import catalogo, diccionario, embeddings, verificacion
from app.carga.config import Config

from . import entorno_bd
from .falsos import VectorizadorFalso
from .test_catalogo import CATALOGO_REAL
from .test_esquema_negocio import conectar

pytestmark = pytest.mark.integracion


@pytest.fixture()
def config(base_con_estructura):
    if not (CATALOGO_REAL / "csv").is_dir():
        pytest.skip("falta data/salida/csv: genera el catálogo con la parte data")
    servidor = base_con_estructura
    config = Config(
        url_carga=servidor.url("carga", entorno_bd.BASE_PRUEBAS),
        url_sql_lector=servidor.url("sql_lector", entorno_bd.BASE_PRUEBAS),
        openai_api_key="clave",
        catalogo_dir=CATALOGO_REAL,
    )
    catalogo.cargar(config)
    embeddings.calcular_embeddings(config, VectorizadorFalso())
    diccionario.cargar(config, VectorizadorFalso())
    return config


def test_una_base_cargada_pasa_la_verificacion(config):
    verificacion.verificar(config)


def con_ejemplo_distinto(config, tmp_path, sql):
    shutil.copytree(diccionario.DIRECTORIO, tmp_path / "dic")
    ruta = tmp_path / "dic" / "ejemplos.yaml"
    datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    datos["ejemplos"][0]["sql"] = sql
    ruta.write_text(yaml.safe_dump(datos, allow_unicode=True), encoding="utf-8")
    diccionario.cargar(config, VectorizadorFalso(), tmp_path / "dic")
    return datos["ejemplos"][0]["pregunta"]


@pytest.mark.parametrize(
    "sql",
    ["DELETE FROM negocio.telas", "SELECT * FROM chat.mensajes", "SELECT * FROM negocio.v_catalogo WHERE sku = 'no existe'"],
)
def test_un_ejemplo_que_escribe_toca_otro_esquema_o_no_devuelve_filas_falla(config, tmp_path, sql):
    pregunta = con_ejemplo_distinto(config, tmp_path, sql)
    with pytest.raises(verificacion.VerificacionFallida) as error:
        verificacion.verificar(config)
    assert any(pregunta in problema for problema in error.value.problemas)


def test_un_permiso_de_mas_se_detecta(config, servidor):
    with conectar(servidor) as conn:
        conn.execute("GRANT INSERT ON negocio.telas TO app")
    with pytest.raises(verificacion.VerificacionFallida) as error:
        verificacion.verificar(config)
    assert "app tiene INSERT en negocio.telas" in error.value.problemas


def test_un_conteo_distinto_al_csv_se_detecta(config, servidor):
    with conectar(servidor) as conn:
        conn.execute("DELETE FROM negocio.tela_usos WHERE tela_id = 1")
    with pytest.raises(verificacion.VerificacionFallida) as error:
        verificacion.verificar(config)
    assert any("negocio.tela_usos" in problema for problema in error.value.problemas)
