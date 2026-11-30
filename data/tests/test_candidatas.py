import json
import urllib.error

import pytest

from catalogo import candidatas as C
from catalogo import definiciones as D


def ov(i, lic, ver="4.0", ancho=2000):
    return {"id": f"ov{i}", "title": f"t{i}", "creator": f"autor{i}", "license": lic, "license_version": ver,
            "foreign_landing_url": f"https://ej.org/{i}", "url": f"https://img.org/{i}.jpg", "thumbnail": f"https://img.org/{i}.t.jpg", "width": ancho}


def cm(i, lic, ancho=2000, mime="image/jpeg"):
    return {"title": f"File:foto{i}.jpg", "imageinfo": [{"url": f"https://c.org/{i}.jpg", "thumburl": f"https://c.org/{i}.t.jpg",
            "descriptionurl": f"https://c.org/p{i}", "mime": mime, "width": ancho,
            "extmetadata": {"LicenseShortName": {"value": lic}, "Artist": {"value": f'<a href="x">Ana {i}</a>'}}}]}


def falso(llamadas=None):
    def http(url, parametros=None):
        if llamadas is not None:
            llamadas.append(url)
        if "openverse" in url:
            return {"results": [ov(1, "by"), ov(2, "by-nc", "2.0"), ov(3, "by-nd", "4.0"), ov(4, "cc0", ""), ov(5, "pdm", ""),
                                ov(6, "by", "3.0"), ov(7, "by-sa", "4.0"), ov(8, "by", "4.0", ancho=300)]}
        return {"query": {"pages": {"1": cm(1, "CC BY 4.0"), "2": cm(2, "CC BY-NC 4.0"), "3": cm(3, "CC BY-SA 3.0"),
                                    "4": cm(4, "Public domain"), "5": cm(5, "CC0"), "6": cm(6, "CC BY 2.0", mime="image/svg+xml")}}}
    return http


def test_descarta_licencias_nc_nd_sa_y_desconocidas():
    lics = {c["licencia"] for c in C.buscar_openverse("x", falso()) + C.buscar_commons("x", falso())}
    assert lics <= {"CC0 1.0", "Dominio público", "CC BY 4.0", "CC BY 3.0", "CC BY 2.0"}
    assert len(C.buscar_openverse("x", falso())) == 4  # 1, 4, 5 y 6; fuera NC, ND, SA y la de poco ancho
    assert len(C.buscar_commons("x", falso())) == 3   # CC BY 4.0, dominio público y CC0


def test_cada_candidata_trae_autor_licencia_y_url():
    for c in C.buscar_openverse("x", falso()) + C.buscar_commons("x", falso()):
        assert c["autor"] and c["licencia"] and c["pagina"] and c["url_imagen"] and c["url_miniatura"]
    assert C.buscar_commons("x", falso())[0]["autor"].startswith("Ana")


def test_segunda_llamada_usa_la_cache(tmp_path):
    llamadas = []
    C.pool_del_tipo("chenille", "chenille fabric", http=falso(llamadas), cache=tmp_path, dormir=lambda s: None)
    n = len(llamadas)
    C.pool_del_tipo("chenille", "chenille fabric", http=falso(llamadas), cache=tmp_path, dormir=lambda s: None)
    assert n == 2 and len(llamadas) == n
    C.pool_del_tipo("chenille", "chenille fabric", refrescar=True, http=falso(llamadas), cache=tmp_path, dormir=lambda s: None)
    assert len(llamadas) == 4


def test_telas_del_mismo_tipo_reciben_tajadas_distintas(tmp_path):
    import copy

    telas = copy.deepcopy(D.cargar_telas())
    for t in telas:
        t.pop("imagen_consulta", None)
    res = C.candidatas_por_tela(telas=telas, http=falso(), cache=tmp_path, dormir=lambda s: None)
    assert all(3 <= len(v) <= 5 for v in res.values())
    a, b = res["CHN-PRE"], res["CHN-SOF"]
    assert [c["id"] for c in a] != [c["id"] for c in b]


def test_una_tela_con_imagen_consulta_usa_su_propia_busqueda(tmp_path):
    consultas = []

    def http(url, parametros=None):
        consultas.append((parametros or {}).get("q") or (parametros or {}).get("gsrsearch", "").split(" filetype")[0])
        return falso()(url, parametros)

    res = C.candidatas_por_tela(http=http, cache=tmp_path, dormir=lambda s: None, solo=["TER-REA"])
    assert set(res) == {"TER-REA"} and "velvet texture" in consultas and len(res["TER-REA"]) >= 3


def test_reintenta_ante_429(monkeypatch):
    espera = []

    class R:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return json.dumps({"ok": True}).encode()

    estado = {"n": 0}

    def abrir(req, timeout=0):
        estado["n"] += 1
        if estado["n"] < 3:
            raise urllib.error.HTTPError(req.full_url, 429, "x", {"Retry-After": "1"}, None)
        return R()

    r = C.http_json("https://ej.org", dormir=espera.append, abrir=abrir)
    assert r == {"ok": True} and espera == [1.0, 1.0]


def test_otro_error_no_se_reintenta():
    def abrir(req, timeout=0):
        raise urllib.error.HTTPError(req.full_url, 500, "x", {}, None)

    with pytest.raises(urllib.error.HTTPError):
        C.http_json("https://ej.org", abrir=abrir, dormir=lambda s: None)


def test_un_resultado_vacio_no_se_guarda_en_la_cache(tmp_path):
    vacio = lambda url, parametros=None: {"results": []} if "openverse" in url else {"query": {}}
    assert C.pool_del_tipo("lino", "linen", http=vacio, cache=tmp_path, dormir=lambda s: None) == []
    assert not list(tmp_path.glob("*.json"))
