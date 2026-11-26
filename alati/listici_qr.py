"""QR kodovi za listiće za čekaonice (stranica listici.html).

Pokretanje (samo kad se doda bolest ili promeni adresa sajta):  pip install segno && python3 alati/listici_qr.py
Pravi static/img/qr/bolest-*.svg. Build ne zavisi od segno.
"""
import json, os, segno
KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAJT_URL = "https://www.ors.rs"
os.makedirs(os.path.join(KOREN, "static", "img", "qr"), exist_ok=True)
for b in json.load(open(os.path.join(KOREN, "src", "podaci", "bolesti.json"), encoding="utf-8")):
    put = os.path.join(KOREN, "static", "img", "qr", "bolest-%s.svg" % b["slug"])
    segno.make("%s/bolest-%s.html" % (SAJT_URL, b["slug"]), error="m").save(
        put, scale=1, border=4, dark="#000", light="#fff", svgclass=None, lineclass=None, omitsize=True, xmldecl=False)
    s = open(put).read().replace("<svg ", '<svg shape-rendering="crispEdges" ', 1)
    open(put, "w").write(s)
print("QR kodovi napravljeni")
