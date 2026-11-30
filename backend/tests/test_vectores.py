import pytest

from app.carga import vectores
from app.carga.config import Config, ConfiguracionIncompleta

from .falsos import VectorizadorFalso


def test_los_textos_se_envian_en_lotes_de_cien():
    falso = VectorizadorFalso()
    resultado = vectores.calcular([f"texto {i}" for i in range(250)], falso)
    assert falso.llamadas == 3 and len(resultado) == 250


def test_cada_vector_tiene_1536_dimensiones():
    assert all(len(v) == 1536 for v in vectores.calcular(["a", "b"], VectorizadorFalso()))


def test_una_dimension_distinta_se_rechaza():
    with pytest.raises(vectores.EmbeddingInvalido):
        vectores.calcular(["a"], lambda textos: [[0.0] * 10 for _ in textos])


def test_el_modelo_es_fijo():
    assert vectores.MODELO == "text-embedding-3-small" and vectores.DIMENSIONES == 1536


def test_sin_api_key_se_exige_la_variable():
    with pytest.raises(ConfiguracionIncompleta, match="OPENAI_API_KEY"):
        Config.desde_entorno({}).exigir("openai_api_key")
