"""Candidatas de foto base: Openverse y Wikimedia Commons (sin API key), solo CC0, dominio público o CC BY."""
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from . import definiciones as D
from . import rutas

AGENTE = "ROMANTEX-catalogo/1.0 (proyecto academico; catalogo de demostracion)"
POR_TELA = 5
MIN_ANCHO = 500
PAUSA = 1.5  # segundos entre peticiones a las APIs públicas
OPENVERSE = "https://api.openverse.org/v1/images/"
COMMONS = "https://commons.wikimedia.org/w/api.php"


def http_json(url, parametros=None, dormir=time.sleep, abrir=urllib.request.urlopen, intentos=4):
    """GET con JSON; reintenta con espera ante 429 y 503."""
    if parametros:
        url = url + "?" + urllib.parse.urlencode(parametros)
    for i in range(intentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENTE, "Accept": "application/json"})
            with abrir(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and i < intentos - 1:
                espera = e.headers.get("Retry-After") if e.headers else None
                dormir(float(espera) if espera and espera.isdigit() else 2 ** (i + 1))
                continue
            raise
    raise RuntimeError("sin respuesta")


# ------------------------------------------------------------------ licencias
def licencia_permitida(codigo, version=""):
    """Devuelve el texto de la licencia si es CC0, dominio público o CC BY (sin NC, ND ni SA); si no, None."""
    c = (codigo or "").strip().lower()
    if c == "cc0":
        return "CC0 1.0"
    if c in ("pdm", "publicdomain"):
        return "Dominio público"
    if c == "by":
        return f"CC BY {version}".strip()
    return None


def licencia_commons(corta):
    s = re.sub(r"\s+", " ", (corta or "").strip())
    if re.fullmatch(r"CC0( 1\.0)?|CC Zero", s, re.I):
        return "CC0 1.0"
    if re.fullmatch(r"Public domain|PD[- ].*|Dominio público", s, re.I):
        return "Dominio público"
    m = re.fullmatch(r"CC BY( (\d\.\d))?", s, re.I)
    if m:
        return f"CC BY {m.group(2)}" if m.group(2) else "CC BY"
    return None


# ------------------------------------------------------------------ fuentes
def buscar_openverse(consulta, http=http_json):
    d = http(OPENVERSE, {"q": consulta, "license": "cc0,pdm,by", "page_size": 20})
    out = []
    for r in d.get("results", []):
        lic = licencia_permitida(r.get("license"), r.get("license_version") or "")
        if not lic or (r.get("width") or MIN_ANCHO) < MIN_ANCHO:
            continue
        out.append({"fuente": "openverse", "id": str(r["id"]), "titulo": r.get("title") or "", "autor": r.get("creator") or "Autor desconocido",
                    "licencia": lic, "pagina": r.get("foreign_landing_url") or r.get("url"),
                    "url_imagen": r["url"], "url_miniatura": r.get("thumbnail") or r["url"]})
    return out


def _limpio(txt):
    return html.unescape(re.sub(r"<[^>]+>", "", txt or "")).strip()


def buscar_commons(consulta, http=http_json):
    d = http(COMMONS, {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{consulta} filetype:bitmap",
                       "gsrnamespace": 6, "gsrlimit": 20, "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime",
                       "iiurlwidth": 600})
    out = []
    for p in (d.get("query", {}).get("pages") or {}).values():
        info = (p.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata") or {}
        lic = licencia_commons((meta.get("LicenseShortName") or {}).get("value"))
        if not lic or info.get("mime") not in ("image/jpeg", "image/png", "image/webp") or (info.get("width") or 0) < MIN_ANCHO:
            continue
        out.append({"fuente": "commons", "id": p["title"], "titulo": _limpio(p["title"].removeprefix("File:")),
                    "autor": _limpio((meta.get("Artist") or {}).get("value")) or "Autor desconocido", "licencia": lic,
                    "pagina": info.get("descriptionurl"), "url_imagen": info["url"], "url_miniatura": info.get("thumburl") or info["url"]})
    return out


# ------------------------------------------------------------------ pool por tipo de tejido, con caché
def pool_del_tipo(tipo, consulta, refrescar=False, http=http_json, cache=None, dormir=time.sleep):
    cache = cache or rutas.CACHE / "candidatas"
    f = cache / f"{re.sub(r'[^a-z0-9]+', '-', tipo)}.json"
    if f.is_file() and not refrescar:
        return json.loads(f.read_text(encoding="utf-8"))
    pool = []
    for fuente in (buscar_openverse, buscar_commons):
        try:
            pool += fuente(consulta, http)
            dormir(PAUSA)
        except (urllib.error.URLError, RuntimeError, ValueError) as e:
            print(f"aviso: falló {fuente.__name__} para «{consulta}»: {e}")
    vistos, unicos = set(), []
    for c in pool:
        if c["url_imagen"] not in vistos:
            vistos.add(c["url_imagen"])
            unicos.append(c)
    if unicos:  # un resultado vacío (falla o límite de la API) no se guarda: se vuelve a pedir la próxima vez
        cache.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(unicos, ensure_ascii=False, indent=2), encoding="utf-8")
    return unicos


def candidatas_por_tela(tipos=None, telas=None, refrescar=False, http=http_json, cache=None, dormir=time.sleep, solo=None):
    """{codigo: [3 a 5 candidatas]}. Una tela con `imagen_consulta` busca con su propia consulta; las demás comparten
    la del tipo de tejido y reciben tajadas distintas del pool para variar. `solo` limita a una lista de códigos."""
    tipos, telas = tipos or D.cargar_tipos(), telas or D.cargar_telas()
    pools, usadas, out = {}, {}, {}
    for t in telas:
        tipo = t["tipo"]
        if solo and t["codigo"] not in solo:
            if "imagen_consulta" not in t:
                usadas[tipo] = usadas.get(tipo, 0) + 1  # conserva la tajada que le tocaría
            continue
        if t.get("imagen_consulta"):
            pool = pool_del_tipo(t["codigo"].lower(), t["imagen_consulta"], refrescar, http, cache, dormir)
            out[t["codigo"]] = pool[:POR_TELA]
            continue
        consulta = tipos["tipos"][tipo]["consulta"]
        if tipo not in pools:
            pools[tipo] = pool_del_tipo(tipo, consulta, refrescar, http, cache, dormir)
            usadas.setdefault(tipo, 0)
        pool, i = pools[tipo], usadas[tipo]
        usadas[tipo] += 1
        if not pool:
            out[t["codigo"]] = []
            continue
        ini = (i * POR_TELA) % len(pool)
        out[t["codigo"]] = (pool + pool)[ini:ini + min(POR_TELA, len(pool))]
    return out
