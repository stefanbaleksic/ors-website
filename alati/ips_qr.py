"""IPS QR kodovi (standard NBS) za uplatu članarine i donacija.

Pokretanje (samo kad se promeni račun, iznos ili svrha):  pip install segno && python3 alati/ips_qr.py
Pravi static/img/ips/*.svg. Build ne zavisi od segno, jer su SVG fajlovi već u static/.
"""
import os, segno

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RACUN = "265162031000347231"          # 265-1620310003472-31, 18 cifara bez crtica
PRIMALAC = "Udruženje obolelih od reumatskih bolesti Srbije\r\nResavska 69, Beograd"
KODOVI = {
    "clanarina": (1000, "Članarina za tekuću godinu"),
    "donacija-500": (500, "Donacija"),
    "donacija-1000": (1000, "Donacija"),
    "donacija-2000": (2000, "Donacija"),
    "donacija-5000": (5000, "Donacija"),
}


def ips(iznos, svrha):
    assert len(RACUN) == 18 and len(PRIMALAC) <= 70 and len(svrha) <= 35
    return "|".join(["K:PR", "V:01", "C:1", "R:" + RACUN, "N:" + PRIMALAC, "I:RSD%d,00" % iznos, "SF:289", "S:" + svrha])


if __name__ == "__main__":
    for ime, (iznos, svrha) in KODOVI.items():
        q = segno.make(ips(iznos, svrha), error="m", micro=False, encoding="utf-8")
        q.save(os.path.join(KOREN, "static", "img", "ips", ime + ".svg"), scale=1, border=4, dark="#000", light="#fff",
               svgclass=None, lineclass=None, omitsize=True, xmldecl=False, title="IPS QR")
        f = os.path.join(KOREN, "static", "img", "ips", ime + ".svg")
        svg = open(f).read().replace("<svg ", '<svg shape-rendering="crispEdges" ', 1)
        open(f, "w").write(svg)
        print(ime, q.version, q.error)
