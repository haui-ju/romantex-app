import shutil

import pytest
import yaml

from app.carga import catalogo, diccionario
from app.carga.config import Config

from . import entorno_bd
from .falsos import VectorizadorFalso
from .test_catalogo import CATALOGO_REAL, contar
from .test_esquema_negocio import conectar

pytestmark = pytest.mark.integracion


@pytest.fixture()
def config(base_con_estructura):
    if not (CATALOGO_REAL / "csv").is_dir():
        pytest.skip("falta data/salida/csv: genera el catálogo con la parte data")
    config = Config(url_carga=base_con_estructura.url("carga", entorno_bd.BASE_PRUEBAS), openai_api_key="clave", catalogo_dir=CATALOGO_REAL)
    catalogo.cargar(config)
    return config


def test_cada_columna_de_la_vista_esta_descrita_y_no_sobra_ninguna(config, servidor):
    definicion, _ = diccionario.leer_definiciones(diccionario.DIRECTORIO)
    with conectar(servidor) as conn:
        reales = {nombre for nombre, _ in diccionario.columnas_de_la_vista(conn)}
    assert set(definicion["columnas"]) == reales


def test_una_columna_sin_describir_se_rechaza(config, tmp_path):
    shutil.copytree(diccionario.DIRECTORIO, tmp_path / "dic")
    ruta = tmp_path / "dic" / "v_catalogo.yaml"
    definicion = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    del definicion["columnas"]["sku"]
    ruta.write_text(yaml.safe_dump(definicion, allow_unicode=True), encoding="utf-8")
    with pytest.raises(diccionario.DiccionarioInvalido, match="sku"):
        diccionario.cargar(config, VectorizadorFalso(), tmp_path / "dic")


def test_carga_tabla_columnas_y_ejemplos_con_embeddings(config, servidor):
    diccionario.cargar(config, VectorizadorFalso())
    assert contar(servidor, "diccionario_datos.tablas") == 1
    assert contar(servidor, "diccionario_datos.columnas") == 27
    assert contar(servidor, "diccionario_datos.ejemplos") == 22
    with conectar(servidor) as conn:
        vacios = conn.execute("SELECT count(*) FROM diccionario_datos.columnas WHERE embedding IS NULL").fetchone()[0]
    assert vacios == 0


def test_los_valores_de_familia_son_los_de_la_base(config, servidor):
    diccionario.cargar(config, VectorizadorFalso())
    with conectar(servidor) as conn:
        valores = conn.execute("SELECT valores_ejemplo FROM diccionario_datos.columnas WHERE nombre = 'familia'").fetchone()[0]
        familias = [fila[0] for fila in conn.execute("SELECT DISTINCT familia FROM negocio.colores ORDER BY 1")]
    assert valores == familias and "rojo" in valores


def test_repetir_la_carga_no_llama_al_servicio_ni_duplica(config, servidor):
    diccionario.cargar(config, VectorizadorFalso())
    falso = VectorizadorFalso()
    diccionario.cargar(config, falso)
    assert falso.llamadas == 0
    assert contar(servidor, "diccionario_datos.columnas") == 27 and contar(servidor, "diccionario_datos.ejemplos") == 22


def test_quitar_un_ejemplo_lo_borra_y_conserva_los_demas(config, servidor, tmp_path):
    diccionario.cargar(config, VectorizadorFalso())
    shutil.copytree(diccionario.DIRECTORIO, tmp_path / "dic")
    ruta = tmp_path / "dic" / "ejemplos.yaml"
    datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    quitado = datos["ejemplos"].pop()["pregunta"]
    ruta.write_text(yaml.safe_dump(datos, allow_unicode=True), encoding="utf-8")
    falso = VectorizadorFalso()
    diccionario.cargar(config, falso, tmp_path / "dic")
    assert falso.llamadas == 0 and contar(servidor, "diccionario_datos.ejemplos") == 21
    with conectar(servidor) as conn:
        assert conn.execute("SELECT count(*) FROM diccionario_datos.ejemplos WHERE pregunta = %s", [quitado]).fetchone()[0] == 0


def test_el_texto_de_la_columna_incluye_sinonimos_y_valores():
    columna = diccionario.Columna("familia", "text", "Color general.", ["azul", "rojo"], ["color", "gama"])
    assert columna.texto() == (
        "negocio.v_catalogo.familia (text): Color general. También se dice: color, gama. Valores: azul, rojo."
    )
