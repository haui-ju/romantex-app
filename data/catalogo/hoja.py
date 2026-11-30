"""Hoja de contacto: candidatas por tela con vista previa recoloreada y botones de elección."""
import base64
import hashlib
import html
import io
import json
import urllib.request

import numpy as np
from PIL import Image

from . import candidatas as C
from . import definiciones as D
from . import recolor, rutas

COLOR_PRUEBA = "#9B1B30"
LADO_VISTA = 240


def descargar(url, carpeta=None, abrir=urllib.request.urlopen):
    """Descarga una imagen a la caché (una vez) y devuelve sus bytes."""
    carpeta = carpeta or rutas.CACHE / "miniaturas"
    carpeta.mkdir(parents=True, exist_ok=True)
    f = carpeta / (hashlib.sha1(url.encode()).hexdigest() + ".bin")
    if f.is_file():
        return f.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": C.AGENTE})
    with abrir(req, timeout=60) as r:
        datos = r.read()
    f.write_bytes(datos)
    return datos


def _jpeg_b64(img, lado=LADO_VISTA):
    img = img.convert("RGB")
    img.thumbnail((lado, lado))
    b = io.BytesIO()
    img.save(b, "JPEG", quality=78)
    return base64.b64encode(b.getvalue()).decode()


def vistas(datos):
    """(original, recoloreada) en base64, o None si la imagen no se puede leer."""
    try:
        img = Image.open(io.BytesIO(datos)).convert("RGB")
    except Exception:
        return None
    img.thumbnail((LADO_VISTA, LADO_VISTA))
    sal = Image.fromarray(recolor.recolorear(np.asarray(img), COLOR_PRUEBA))
    return _jpeg_b64(img), _jpeg_b64(sal)


def escribir_hoja(por_tela, telas=None, destino=None, bajar=descargar, previas=None):
    telas = telas or D.cargar_telas()
    destino = destino or rutas.CACHE / "hoja-contacto.html"
    filas = []
    previas = previas or {}
    telas = [t for t in telas if t["codigo"] in por_tela]  # solo las telas buscadas
    for t in telas:
        tarjetas = []
        for c in por_tela.get(t["codigo"], []):
            v = None
            for url in dict.fromkeys((c["url_miniatura"], c["url_imagen"])):  # si falla la miniatura, prueba la original
                try:
                    v = vistas(bajar(url))
                    break
                except Exception as e:  # inaccesible: se prueba la siguiente URL; si ninguna sirve, se omite la tarjeta
                    print(f"aviso: no se pudo bajar {url}: {e}")
            if v is None:
                continue
            tarjetas.append(
                f'<div class="tarjeta" data-codigo="{t["codigo"]}" data-fuente="{c["fuente"]}" data-id="{html.escape(c["id"], True)}">'
                f'<div class="pares"><img alt="foto base" src="data:image/jpeg;base64,{v[0]}">'
                f'<img alt="vista previa recoloreada" src="data:image/jpeg;base64,{v[1]}"></div>'
                f'<p class="autor">{html.escape(c["autor"])}</p><p class="lic">{html.escape(c["licencia"])} · {c["fuente"]}</p>'
                f'<a href="{html.escape(c["pagina"] or "#", True)}" target="_blank" rel="noopener">Ver página original</a>'
                f'<button type="button" class="elegir">Elegir esta foto</button></div>')
        vacio = "" if tarjetas else '<p class="sin">Sin candidatas con licencia permitida.</p>'
        filas.append(f'<section data-tela="{t["codigo"]}"><h2>{t["codigo"]} · {html.escape(t["nombre"])} '
                     f'<small>{html.escape(t["tipo"])}</small></h2><div class="fila">{"".join(tarjetas)}{vacio}</div></section>')
    pagina = (PLANTILLA.replace("{{FILAS}}", "\n".join(filas)).replace("{{TOTAL}}", str(len(telas) + len(previas)))
              .replace("{{PREVIAS}}", json.dumps(previas, ensure_ascii=False)))
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(pagina, encoding="utf-8")
    return destino


PLANTILLA = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Hoja de contacto · catálogo ROMANTEX</title>
<style>
body{margin:0;background:#0E0E0F;color:#F2F2F2;font-family:Inter,system-ui,sans-serif}
header{position:sticky;top:0;background:#1A1A1C;border-bottom:1px solid #2A2A2D;padding:12px 20px;display:flex;gap:16px;align-items:center;z-index:2}
header b{color:#F59E0B} button{font:inherit;cursor:pointer}
#descargar{background:#F59E0B;color:#0E0E0F;border:0;border-radius:999px;padding:8px 16px;font-weight:600}
section{padding:12px 20px;border-bottom:1px solid #2A2A2D} h2{font-size:16px;margin:4px 0 10px} h2 small{color:#8A8A8F;font-weight:400}
.fila{display:flex;gap:12px;flex-wrap:wrap}
.tarjeta{width:260px;background:#1A1A1C;border:1px solid #2A2A2D;border-radius:14px;padding:8px;font-size:12px}
.tarjeta.elegida{border-color:#F59E0B;box-shadow:0 0 0 1px #F59E0B}
.pares{display:flex;gap:4px}.pares img{width:50%;border-radius:8px;display:block}
.autor{margin:6px 0 0;font-weight:600}.lic{margin:2px 0 6px;color:#8A8A8F}
a{color:#F59E0B;font-size:12px}.elegir{display:block;width:100%;margin-top:8px;background:#232326;color:#F2F2F2;border:1px solid #2A2A2D;border-radius:999px;padding:6px}
.tarjeta.elegida .elegir{background:#F59E0B;color:#0E0E0F;border-color:#F59E0B}.sin{color:#F87171}
</style></head><body>
<header><b>Hoja de contacto</b><span id="cuenta"></span>
<button id="descargar" type="button">Descargar elecciones.json</button></header>
{{FILAS}}
<script>
const elecciones = {{PREVIAS}};  // elecciones que se conservan de antes; las telas de esta hoja se vuelven a elegir
function actualizar(){document.getElementById('cuenta').textContent = Object.keys(elecciones).length + ' de {{TOTAL}} telas elegidas';}
actualizar();
document.addEventListener('click', e => {
  const b = e.target.closest('.elegir'); if(!b) return;
  const t = b.closest('.tarjeta'), cod = t.dataset.codigo;
  document.querySelectorAll('.tarjeta[data-codigo="'+cod+'"]').forEach(x => x.classList.remove('elegida'));
  t.classList.add('elegida'); elecciones[cod] = {fuente: t.dataset.fuente, id: t.dataset.id}; actualizar();
});
window.__elecciones = () => JSON.parse(JSON.stringify(elecciones));
document.getElementById('descargar').addEventListener('click', () => {
  const ordenado = Object.fromEntries(Object.keys(elecciones).sort().map(k => [k, elecciones[k]]));
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(ordenado, null, 2)+'\\n'], {type:'application/json'}));
  a.download = 'elecciones.json'; a.click();
});
</script></body></html>
"""
