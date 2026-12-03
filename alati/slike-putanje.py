#!/usr/bin/env python3
"""Ispravlja putanje fotografija u podacima sajta da pokazuju na fajl koji zaista postoji.

Fotografije su u repozitorijumu kao .webp, a stare vesti su i dalje upisivale originalnu putanju (.jpg, .png).
Zbog toga CMS nije mogao da prikaže sličicu, a „Provera pre čuvanja“ nije nalazila opis fotografije.
Skripta menja samo vrednost koja je cela putanja u static/ors-slike/ i čiji fajl ne postoji, a postoji .webp.
Ispisuje broj izmenjenih vrednosti po fajlu. Bezbedno za ponavljanje."""
import glob, json, os, re

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUTANJA = re.compile(r"(/?)(static/ors-slike/[^\s\"<>]+?)\.(?:jpe?g|png|gif)", re.I)


def dvosmisleni():
    """Imena koja se u podacima javljaju sa više nastavaka (npr. lapcevic.jpg i lapcevic.jpeg): to su različite slike,
    pa se ne diraju (sajt ih razlikuje po originalnom nastavku)."""
    nastavci = {}
    for f in glob.glob(os.path.join(KOREN, "src", "podaci", "**", "*.json"), recursive=True):
        for m in re.finditer(r"(?:static/ors-slike/|ORS-SLIKA:)([^\s\"<>]+?)\.(jpe?g|png|gif|webp)", open(f, encoding="utf-8").read(), re.I):
            nastavci.setdefault(m.group(1).lower(), set()).add(m.group(2).lower())
    return {k for k, v in nastavci.items() if len(v - {"webp"}) > 1}


DVOSMISLENI = dvosmisleni()


def ispravi(v, izmene):
    if isinstance(v, dict):
        return {k: ispravi(x, izmene) for k, x in v.items()}
    if isinstance(v, list):
        return [ispravi(x, izmene) for x in v]
    if isinstance(v, str):
        m = PUTANJA.fullmatch(v)
        if m:
            pun = m.group(2) + v[len(m.group(1)) + len(m.group(2)):]
            webp = m.group(2) + ".webp"
            if m.group(2)[len("static/ors-slike/"):].lower() in DVOSMISLENI:
                return v
            if not os.path.exists(os.path.join(KOREN, pun)) and os.path.exists(os.path.join(KOREN, webp)):
                izmene.append(1)
                return m.group(1) + webp
    return v


def main():
    for f in sorted(glob.glob(os.path.join(KOREN, "src", "podaci", "**", "*.json"), recursive=True)):
        izvor = open(f, encoding="utf-8").read()
        izmene = []
        novo = ispravi(json.loads(izvor), izmene)
        if izmene:
            rb = len(izvor) - len(izvor.rstrip("\n"))
            ind = 1 if re.search(r'^\s{1}"|^\s{1}\{', izvor, re.M) else 2
            open(f, "w", encoding="utf-8").write(json.dumps(novo, ensure_ascii=False, indent=ind) + "\n" * rb)
            print(len(izmene), os.path.relpath(f, KOREN))


main()
