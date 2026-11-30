"""Recolor en CIELAB: la luminancia de la foto base es la textura; el color lo pone el destino."""
import numpy as np

# sRGB (D65) <-> XYZ <-> CIELAB
_M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
_MI = np.linalg.inv(_M)
_BLANCO = np.array([0.95047, 1.0, 1.08883])


def _lineal(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _gamma(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def rgb_a_lab(rgb):
    """rgb: arreglo (...,3) de 0 a 255 -> Lab (...,3)."""
    xyz = (_lineal(np.asarray(rgb, dtype=np.float64) / 255.0) @ _M.T) / _BLANCO
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def lab_a_rgb(lab):
    fy = (lab[..., 0] + 16) / 116
    fx, fz = fy + lab[..., 1] / 500, fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], axis=-1)
    xyz = np.where(f ** 3 > 216 / 24389, f ** 3, (116 * f - 16) / (24389 / 27)) * _BLANCO
    return np.clip(_gamma(xyz @ _MI.T) * 255.0, 0, 255)


def hex_a_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64)


def delta_e(lab1, lab2):
    """ΔE de CIE76 (distancia euclídea en Lab)."""
    return float(np.linalg.norm(np.asarray(lab1) - np.asarray(lab2)))


def recolorear(rgb, destino_hex):
    """Devuelve la imagen (H,W,3, uint8) con el color medio del destino y la textura de la foto base."""
    destino = rgb_a_lab(hex_a_rgb(destino_hex))
    lab = rgb_a_lab(rgb)
    l0 = float(lab[..., 0].mean())
    textura = lab[..., 0] - l0
    # k acota la textura para que casi no se recorte en destinos muy claros u oscuros
    p1, p99 = np.percentile(textura, [1, 99])
    k = 1.0
    if p1 < -1e-6:
        k = min(k, max(0.0, (destino[0] - 3.0) / -p1))
    if p99 > 1e-6:
        k = min(k, max(0.0, (97.0 - destino[0]) / p99))
    k = max(k, 0.55) if destino[0] > 6 and destino[0] < 94 else max(k, 0.3)
    nueva = np.empty_like(lab)
    capa = destino[0] + k * textura
    for _ in range(3):  # el recorte desplaza la media: se corrige y se vuelve a recortar
        capa = np.clip(capa, 0, 100)
        capa = capa + (destino[0] - capa.mean())
    nueva[..., 0] = np.clip(capa, 0, 100)
    nueva[..., 1], nueva[..., 2] = destino[1], destino[2]
    return lab_a_rgb(nueva).round().astype(np.uint8)


def color_medio_lab(rgb):
    return rgb_a_lab(np.asarray(rgb, dtype=np.float64).reshape(-1, 3)).mean(axis=0)
