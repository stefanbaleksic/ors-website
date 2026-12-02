"""Naslovne fotografije za niz „Događaji“ u Galeriji.

Za svaki događaj iz src/podaci/galerija.json uzima fotografiju iz polja "naslovna" (ili prvu),
iseca je na isti odnos stranica (3:2, kod ovih fotografija se tako najmanje gubi: odseca se plafon i pod)
oko tačke fokusa "fokus": [x, y] (0–1) i pravi ujednačenu obradu kao sa istog fotoaparata:
- ravnoteža belog i nivoi (blago), kontrast S-krivom, boje (vibrance), lokalni kontrast i oštrina,
- blago zamućenje van zone fokusa (plitka dubinska oštrina) i blaga vinjeta.
Samo globalna tonska i optička obrada: lica, tela i sadržaj se ne menjaju. Originali ostaju netaknuti.
Rezultat: static/img/galerija/<slug>.webp (960x640).
Pokretanje: python3 alati/naslovne-galerije.py          (sve naslovne ponovo)
            python3 alati/naslovne-galerije.py --nove   (samo događaji koji je još nemaju; ovo radi
            automatska objava, pa događaj dodat u CMS-u dobija naslovnu sam od sebe)
"""
import json, os, sys
from urllib.parse import unquote
import numpy as np
from PIL import Image, ImageFilter

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOREN)
import build  # noqa: E402

ODNOS = 3 / 2
SIR, VIS = 960, 640
CILJ = os.path.join(KOREN, "static", "img", "galerija")


def izvor(put):
    put = build._cms_put(put)
    for p in (build._bez_sudara(os.path.splitext(put)[0] + ".webp"), build._bez_sudara(put)):
        f = os.path.join(build.STATIC, "ors-slike", unquote(p))
        if os.path.exists(f):
            return f
    raise FileNotFoundError(put)


def iseci(im, fx, fy):
    w, h = im.size
    if w / h > ODNOS:
        nw, nh = round(h * ODNOS), h
    else:
        nw, nh = w, round(w / ODNOS)
    x = min(max(round(fx * w - nw / 2), 0), w - nw)
    y = min(max(round(fy * h - nh / 2), 0), h - nh)
    return im.crop((x, y, x + nw, y + nh))


def obrada(im, fx, fy, dubina=1.0):
    a = np.asarray(im).astype(np.float32) / 255.0
    # ravnoteža belog (siva planeta, pola jačine) i nivoi po svetlini (0,4 % / 99,6 %)
    sr = a.reshape(-1, 3).mean(0)
    a = a * (1 + 0.5 * (sr.mean() / np.maximum(sr, 1e-3) - 1))
    L = a.mean(2)
    lo, hi = np.percentile(L, 0.8), np.percentile(L, 99.8)
    a = 0.5 * a + 0.5 * (a - lo) / max(hi - lo, 0.2)
    a = np.clip(a, 0, 1)
    # S-kriva (kontrast) uz blago podizanje senki
    a = 0.8 * a + 0.2 * a * a * (3 - 2 * a)
    a = a ** 0.97
    # vibrance: više zasićenja tamo gde ga je malo
    g = a.mean(2, keepdims=True)
    sat = a.max(2, keepdims=True) - a.min(2, keepdims=True)
    a = g + (a - g) * (1 + 0.14 * (1 - sat))
    # topao, ujednačen ton „istog aparata“
    a = a * np.array([1.015, 1.0, 0.975], dtype=np.float32)
    a = np.clip(a, 0, 1)
    im = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
    # lokalni kontrast (clarity) i oštrina
    im = im.filter(ImageFilter.UnsharpMask(radius=30, percent=8, threshold=3))
    im = im.filter(ImageFilter.UnsharpMask(radius=0.9, percent=40, threshold=3))
    # plitka dubinska oštrina: zamućenje raste sa udaljenošću od tačke fokusa
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx / w - fx) / 0.62) ** 2 + ((yy / h - fy) / 0.48) ** 2)
    m = np.clip((d - 0.55) / 0.6, 0, 1) ** 1.4 * dubina
    blur = np.asarray(im.filter(ImageFilter.GaussianBlur(w / 260)), dtype=np.float32)
    b = np.asarray(im, dtype=np.float32)
    o = b * (1 - m[..., None]) + blur * m[..., None]
    # blaga vinjeta
    v = 1 - 0.16 * np.clip(np.sqrt(((xx / w - .5) / .7) ** 2 + ((yy / h - .5) / .7) ** 2) - 0.35, 0, 1) ** 1.6
    o = o * v[..., None]
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


def main():
    os.makedirs(CILJ, exist_ok=True)
    G = json.load(open(os.path.join(KOREN, "src", "podaci", "galerija.json")))
    samo_nove = "--nove" in sys.argv
    for d in G:
        if samo_nove and os.path.exists(os.path.join(CILJ, d["slug"] + ".webp")):
            continue
        put = d.get("naslovna") or d["slike"][0]
        fx, fy = d.get("fokus", [0.5, 0.5])
        im = Image.open(izvor(put)).convert("RGB")
        z = d.get("zum", 1.0)
        if z != 1.0:
            w, h = im.size
            nw, nh = round(w * z), round(h * z)
            x, y = round((w - nw) * fx), round((h - nh) * fy)
            im = im.crop((x, y, x + nw, y + nh))
        im = iseci(im, fx, fy)
        # fokus unutar isečka
        im = im.resize((SIR, VIS), Image.LANCZOS)
        cx, cy = d.get("fokus-kadra", [0.5, 0.5])
        if not d.get("obradjena"):   # već obrađena fotografija (npr. od Stefana) se samo iseca i umanjuje
            im = obrada(im, cx, cy, d.get("dubina", 1.0))
        cilj = os.path.join(CILJ, d["slug"] + ".webp")
        im.save(cilj, "WEBP", quality=82, method=6)
        print(d["slug"], "<-", put)


if __name__ == "__main__":
    main()
