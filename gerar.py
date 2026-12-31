#!/usr/bin/env python3
"""Gera o jogo a partir de perfumes.json, img/ e template.html.

- index.html      página publicada (as fotos vão embutidas nela)
- sw.js           service worker, com versão calculada pelo conteúdo
- tier-list.html  a mesma página como arquivo avulso

Uso:  pip install pillow
      python3 gerar.py
"""
import base64
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

PASTA = Path(__file__).resolve().parent
ALTURA = 300
MARCADOR = "/*__PERFUMES__*/[]"


def embutir(caminho):
    with Image.open(caminho) as im:
        im = im.convert("RGB")
        if im.height > ALTURA:
            im = im.resize((round(im.width * ALTURA / im.height), ALTURA), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


perfumes = json.loads((PASTA / "perfumes.json").read_text(encoding="utf-8"))
dados = [{**p, "img": embutir(PASTA / p["img"])} for p in perfumes]
# "<" escapado para nenhum nome conseguir fechar a tag <script>
lista = json.dumps(dados, ensure_ascii=False).replace("<", "\\u003c")

modelo = (PASTA / "template.html").read_text(encoding="utf-8")
assert modelo.count(MARCADOR) == 1, "marcador de perfumes não encontrado no template.html"
pagina = modelo.replace(MARCADOR, lista)
for nome in ("index.html", "tier-list.html"):
    (PASTA / nome).write_text(pagina, encoding="utf-8")

# a versão do cache muda sempre que algum arquivo publicado muda
sw = (PASTA / "sw.template.js").read_text(encoding="utf-8")
h = hashlib.sha256((pagina + sw).encode())
for arq in [PASTA / "manifest.json", *sorted((PASTA / "icons").glob("*.png"))]:
    h.update(arq.read_bytes())
(PASTA / "sw.js").write_text(sw.replace("__VERSAO__", h.hexdigest()[:10]), encoding="utf-8")
print(f"index.html: {len(dados)} perfumes, {len(pagina.encode()) / 1024:.0f} KB")
