import numpy as np
import pytest

from catalogo import recolor as R


def base_sintetica(n=96, semilla=3):
    """Foto base sintética: tela beige con trama de hilos y sombras suaves."""
    az = np.random.default_rng(semilla)
    y, x = np.mgrid[0:n, 0:n]
    trama = 0.5 + 0.18 * np.sin(x * 1.3) * np.sin(y * 1.1) + 0.06 * az.standard_normal((n, n))
    sombra = 0.12 * np.sin(x / 17.0) + 0.08 * np.cos(y / 23.0)
    g = np.clip(trama + sombra, 0.05, 0.95)
    rgb = np.stack([g * 215, g * 195, g * 165], axis=-1)
    return rgb.astype(np.uint8)


@pytest.mark.parametrize("hex_", ["#9B1B30", "#3A3B3F", "#D8C3A5"])
def test_color_medio_cerca_del_hex(hex_):
    base = base_sintetica()
    sal = R.recolorear(base, hex_)
    de = R.delta_e(R.color_medio_lab(sal), R.rgb_a_lab(R.hex_a_rgb(hex_)))
    assert de <= 12, f"ΔE {de:.1f} para {hex_}"


@pytest.mark.parametrize("hex_", ["#9B1B30", "#3A3B3F", "#D8C3A5"])
def test_conserva_la_variacion_de_luminancia(hex_):
    base = base_sintetica()
    sal = R.recolorear(base, hex_)
    s0 = R.rgb_a_lab(base)[..., 0].std()
    s1 = R.rgb_a_lab(sal)[..., 0].std()
    assert s1 >= 0.4 * s0, f"desviación {s1:.1f} frente a {s0:.1f}"
    # la textura sigue correlacionada con la de la foto base
    c = np.corrcoef(R.rgb_a_lab(base)[..., 0].ravel(), R.rgb_a_lab(sal)[..., 0].ravel())[0, 1]
    assert c > 0.9


def test_ida_y_vuelta_lab():
    rgb = np.array([[[155, 27, 48], [20, 200, 120], [250, 250, 240]]], dtype=np.float64)
    assert np.abs(R.lab_a_rgb(R.rgb_a_lab(rgb)) - rgb).max() < 0.6


def test_salida_en_8_bits_y_misma_forma():
    sal = R.recolorear(base_sintetica(40), "#9B1B30")
    assert sal.shape == (40, 40, 3) and sal.dtype == np.uint8
