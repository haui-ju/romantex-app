import csv
import json
import shutil
from pathlib import Path

import pytest

from app.carga import catalogo, embeddings
from app.carga.config import Config

from . import entorno_bd
from .falsos import VectorizadorFalso, vector_falso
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


def test_todos_los_fragmentos_quedan_con_su_embedding(config, servidor):
    falso = VectorizadorFalso()
    assert embeddings.calcular_embeddings(config, falso) == 20
    assert contar(servidor, "rag.fragmentos") == 80
    with conectar(servidor) as conn:
        dimensiones = {fila[0] for fila in conn.execute("SELECT vector_dims(embedding) FROM rag.fragmentos")}
    assert dimensiones == {1536} and falso.textos == 80 and falso.llamadas == 1


def test_la_segunda_ejecucion_no_llama_al_servicio(config):
    embeddings.calcular_embeddings(config, VectorizadorFalso())
    falso = VectorizadorFalso()
    assert embeddings.calcular_embeddings(config, falso) == 0
    assert falso.llamadas == 0


def copia_con_ficha_modificada(destino: Path) -> Path:
    shutil.copytree(CATALOGO_REAL / "csv", destino / "csv")
    for tabla, cambio in (("fragmentos", ("contenido", "Texto nuevo de la ficha.")), ("documentos", ("hash", "hash-nuevo"))):
        ruta = destino / "csv" / f"{tabla}.csv"
        filas = list(csv.DictReader(open(ruta, encoding="utf-8")))
        filas[0][cambio[0]] = cambio[1]
        with open(ruta, "w", encoding="utf-8", newline="") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]), lineterminator="\n")
            escritor.writeheader()
            escritor.writerows(filas)
    return destino


def test_cambiar_una_ficha_recalcula_solo_sus_cuatro_fragmentos(config, servidor, tmp_path):
    embeddings.calcular_embeddings(config, VectorizadorFalso())
    with conectar(servidor) as conn:
        antes = dict(conn.execute("SELECT id, embedding::text FROM rag.fragmentos WHERE documento_id <> 1"))
    nueva = Config(url_carga=config.url_carga, openai_api_key="clave", catalogo_dir=copia_con_ficha_modificada(tmp_path / "salida"))
    falso = VectorizadorFalso()
    assert embeddings.calcular_embeddings(nueva, falso) == 1
    assert falso.textos == 4
    with conectar(servidor) as conn:
        despues = dict(conn.execute("SELECT id, embedding::text FROM rag.fragmentos WHERE documento_id <> 1"))
        primero = conn.execute("SELECT embedding::text FROM rag.fragmentos WHERE id = 1").fetchone()[0]
    assert despues == antes
    assert json.loads(primero) == pytest.approx(vector_falso("Texto nuevo de la ficha."), abs=1e-6)


def test_un_error_del_servicio_no_deja_fragmentos_parciales_y_se_puede_repetir(config, servidor):
    def caido(textos):
        raise RuntimeError("servicio caído")

    with pytest.raises(RuntimeError):
        embeddings.calcular_embeddings(config, caido)
    assert contar(servidor, "rag.fragmentos") == 0
    assert embeddings.calcular_embeddings(config, VectorizadorFalso()) == 20
    assert contar(servidor, "rag.fragmentos") == 80
