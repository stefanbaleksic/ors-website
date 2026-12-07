"""Jednokratno: od woff2 delova sa sajta (latin, latin-ext, ćirilica) pravi statične TTF fontove za slike za mreže.
Pillow ne ume da spaja delove fonta, pa build.py koristi ove TTF-ove (alati/fontovi/). Treba: pip install fonttools brotli.
Pokretanje: python3 alati/fontovi-za-slike.py"""
import os
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.merge import Merger

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTOVI = os.path.join(KOREN, "static", "fonts")
CILJ = os.path.join(KOREN, "alati", "fontovi")
DELOVI = ("latin", "latin-ext", "cyrillic", "cyrillic-ext")
ZADACI = [("manrope", 800, "Manrope-ExtraBold.ttf"), ("golos-text", 400, "GolosText-Regular.ttf"), ("golos-text", 600, "GolosText-SemiBold.ttf")]

os.makedirs(CILJ, exist_ok=True)
for porodica, tezina, ime in ZADACI:
    privremeni = []
    for d in DELOVI:
        f = TTFont(os.path.join(FONTOVI, "%s-%s.woff2" % (porodica, d)))
        s = instancer.instantiateVariableFont(f, {"wght": tezina})
        s.flavor = None
        p = os.path.join(CILJ, "_%s-%s.ttf" % (porodica, d))
        s.save(p)
        privremeni.append(p)
    spojen = Merger().merge(privremeni)
    spojen.save(os.path.join(CILJ, ime))
    for p in privremeni:
        os.remove(p)
    print(ime, len(spojen.getBestCmap()), "znakova")
