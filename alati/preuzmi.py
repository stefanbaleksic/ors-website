#!/usr/bin/env python3
"""Preuzima slike (i po želji dokumente) sa starog sajta ors.rs, da novi sajt ne zavisi od njega.

  python3 alati/preuzmi.py            slike  -> static/ors-slike/   (WebP ako je instaliran cwebp)
  python3 alati/preuzmi.py --fajlovi  slike + svi PDF/Word dokumenti -> static/ors-fajlovi/

Već preuzeti fajlovi se preskaču, pa skriptu možete pokretati više puta.
Posle toga pokrenite: python3 build.py
"""
import glob, json, os, re, shutil, subprocess, sys, urllib.request
from urllib.parse import unquote, quote

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORAGE = "https://www.ors.rs/storage/"


def putanje():
    slike, fajlovi = set(), set()
    for f in glob.glob(os.path.join(KOREN, "src", "**", "*.*"), recursive=True):
        s = open(f, encoding="utf-8").read()
        slike.update(re.findall(r"\{\{(?:ORS-)?SLIKA:([^}]+)\}\}", s))
        fajlovi.update(re.findall(r"\{\{ORS-FAJL:([^}]+)\}\}", s))
    clanci = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(KOREN, "src", "podaci", "clanci", "*.json"))]
    for a in clanci + json.load(open(os.path.join(KOREN, "src", "podaci", "vesti.json"), encoding="utf-8")):
        if a.get("slika") and not a["slika"].startswith("http"):
            slike.add(re.sub(r"^/?static/ors-slike/", "", a["slika"]))
    for a in json.load(open(os.path.join(KOREN, "src", "podaci", "fajlovi.json"), encoding="utf-8")):
        fajlovi.add(a["put"])
    return sorted(slike), sorted(fajlovi)


def preuzmi(put, cilj_dir):
    lokalno = os.path.join(cilj_dir, unquote(put).lstrip("/"))
    webp = os.path.splitext(lokalno)[0] + ".webp"
    if os.path.exists(lokalno) or os.path.exists(webp):
        return None
    os.makedirs(os.path.dirname(lokalno), exist_ok=True)
    url = STORAGE + quote(unquote(put).lstrip("/"), safe="/")
    try:
        with urllib.request.urlopen(url, timeout=60) as r, open(lokalno, "wb") as f:
            shutil.copyfileobj(r, f)
    except Exception as e:
        print("  NIJE PREUZETO:", put, "-", e)
        return False
    return lokalno


def u_webp(lok, imam_cwebp):
    """Pretvori JPG/PNG u WebP (najviše 1600 px širine). Koristi cwebp ili Pillow, šta je dostupno."""
    webp = os.path.splitext(lok)[0] + ".webp"
    if imam_cwebp:
        ok = subprocess.run(["cwebp", "-quiet", "-q", "80", "-resize", "1600", "0", lok, "-o", webp]).returncode == 0
    else:
        try:
            from PIL import Image, ImageOps
            im = ImageOps.exif_transpose(Image.open(lok))
            im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
            if im.width > 1600:
                im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
            im.save(webp, "WEBP", quality=80, method=6)
            ok = True
        except Exception as e:
            print("  WebP nije napravljen:", lok, "-", e)
            ok = False
    if ok:
        os.remove(lok)


def main():
    slike, fajlovi = putanje()
    imam_cwebp = shutil.which("cwebp") is not None
    print("Slike: %d" % len(slike))
    for p in slike:
        lok = preuzmi(p, os.path.join(KOREN, "static", "ors-slike"))
        if lok and re.search(r"\.(jpe?g|png)$", lok, re.I):
            u_webp(lok, imam_cwebp)
    if "--fajlovi" in sys.argv:
        print("Dokumenti: %d" % len(fajlovi))
        for p in fajlovi:
            preuzmi(p, os.path.join(KOREN, "static", "ors-fajlovi"))
    print("Gotovo. Sada pokrenite: python3 build.py")


if __name__ == "__main__":
    main()
