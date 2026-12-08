"""CSS po stranici (Lighthouse 8.12.2026): umesto jednog style.css od ~240 KB, od kojeg svaka stranica koristi
oko četvrtine, svaka stranica dobija dva fajla:

  static/css/osnova.css      tokeni, base i layout (isti za sve stranice, keš se deli)
  static/css/s-<heš>.css     ostatak style.css, ali samo pravila koja na toj stranici mogu nešto da pogode

Redosled pravila ostaje isti kao u style.css (osnova je tačno njegov početak, a s-<heš>.css je ostatak u istom
redosledu, samo bez pravila koja se izbacuju), pa se kaskada ne menja. Stranice sa istim skupom pravila dele
isti fajl (ime je heš sadržaja).

Pravilo se izbacuje samo ako NIJEDAN njegov selektor ne može da pogodi: selektor traži sve svoje klase, a klasa
„postoji“ ako je u nekom class="…" na stranici ili u bezbednom spisku (sve reči iz stringova u site.js i
cms-pregled.js, skripta teme u <head>, klase iz JSON fajlova koje skripte učitavaju). Klase unutar :not(), :is(),
:where() i :has() se ne traže. Selektor bez klasa (element, id, atribut) uvek ostaje. @keyframes, @font-face,
@property i ostala @ pravila bez selektora uvek ostaju.

Stranice koje sadržaj dobijaju tek u pregledaču (CMS pregled pre čuvanja) i dalje koriste ceo style.css.

Pazi: klasa koju u stranicu ubacuje skripta mora negde u site.js da postoji kao string (npr. 'toast' ili
'<div class="toast">'), inače se njena pravila izbace na stranicama koje je nemaju u HTML-u. Ako nešto izgleda
neoblikovano samo na sajtu, a ne u ORS_CEO_CSS=1 buildu, uzrok je ovde.
"""
import hashlib
import os
import re

PODELA = "#ors-podela-css{order:0}"    # oznaka između osnove i ostatka (preživi umanjivanje i čišćenje tokena)

_CLASS_ATTR = re.compile(r'\bclass\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', re.I)
_KLASA = re.compile(r"\.(-?[_a-zA-Z][\w-]*)")
_REC = re.compile(r"-?[_a-zA-Z][\w-]*")


def _parsiraj(css, i=0):
    """Rastavi umanjen CSS na čvorove: ("r", selektor, telo) | ("@", uvod, [čvorovi]) | ("x", ceo_tekst)."""
    cvorovi = []
    n = len(css)
    while i < n:
        if css[i] == "}":
            return cvorovi, i + 1
        if css[i] in " ;":
            i += 1
            continue
        j = i
        while j < n and css[j] not in "{;}":
            if css[j] in "\"'":
                j = css.index(css[j], j + 1)
            j += 1
        uvod = css[i:j].strip()
        if j >= n or css[j] != "{":       # @import/@charset … ;
            cvorovi.append(("x", uvod + ";"))
            i = j + 1
            continue
        if uvod.startswith(("@media", "@supports", "@layer", "@container")):
            deca, i = _parsiraj(css, j + 1)
            cvorovi.append(("@", uvod, deca))
            continue
        # telo do odgovarajuće zatvorene zagrade (keyframes i slično imaju ugnežđene zagrade)
        dubina, k = 1, j + 1
        while dubina:
            c = css[k]
            if c in "\"'":
                k = css.index(c, k + 1)
            elif c == "{":
                dubina += 1
            elif c == "}":
                dubina -= 1
            k += 1
        if uvod.startswith("@"):
            cvorovi.append(("x", css[i:k]))
        else:
            cvorovi.append(("r", uvod, css[j + 1:k - 1]))
        i = k
    return cvorovi, i


def _podeli_selektore(sel):
    delovi, dubina, poc = [], 0, 0
    for k, c in enumerate(sel):
        if c == "(":
            dubina += 1
        elif c == ")":
            dubina -= 1
        elif c == "," and dubina == 0:
            delovi.append(sel[poc:k])
            poc = k + 1
    delovi.append(sel[poc:])
    return delovi


def _bez_zagrada(sel):
    """Ukloni sadržaj :not() :is() :where() :has() (i ostalih pseudo-klasa sa zagradama)."""
    while True:
        m = re.search(r":[\w-]+\(", sel)
        if not m:
            return sel
        dubina, k = 1, m.end()
        while k < len(sel) and dubina:
            dubina += {"(": 1, ")": -1}.get(sel[k], 0)
            k += 1
        sel = sel[:m.start()] + sel[k:]


class _Pravilo:
    __slots__ = ("trazi",)

    def __init__(self, sel):
        # za svaki selektor u listi: skup klasa koje mora da nađe (prazan skup = uvek ostaje)
        self.trazi = [frozenset(_KLASA.findall(_bez_zagrada(re.sub(r'\[[^\]]*\]', "", s)))) for s in _podeli_selektore(sel)]

    def ostaje(self, klase):
        return any(t <= klase for t in self.trazi)


class CssPoStranici:
    def __init__(self, ostatak_css, bezbedne_klase):
        self.cvorovi, _ = _parsiraj(ostatak_css)
        self.bezbedne = frozenset(bezbedne_klase)
        self.pravila = {}
        self.fajlovi = {}          # heš -> css

    def _pravilo(self, sel):
        p = self.pravila.get(sel)
        if p is None:
            p = self.pravila[sel] = _Pravilo(sel)
        return p

    def _sastavi(self, cvorovi, klase):
        out = []
        for c in cvorovi:
            if c[0] == "r":
                if self._pravilo(c[1]).ostaje(klase):
                    out.append("%s{%s}" % (c[1], c[2]))
            elif c[0] == "@":
                unutra = self._sastavi(c[2], klase)
                if unutra:
                    out.append("%s{%s}" % (c[1], unutra))
            else:
                out.append(c[1])
        return "".join(out)

    def za_stranicu(self, html_tekst):
        """Vrati ime fajla (s-<heš>.css) sa pravilima za ovu stranicu."""
        klase = set(self.bezbedne)
        for m in _CLASS_ATTR.finditer(html_tekst):
            klase.update((m.group(1) or m.group(2) or "").split())
        klase |= klase_iz_teksta(html_tekst)   # i HTML u JSON-u/šablonima (class=\"…\")
        css = self._sastavi(self.cvorovi, klase)
        h = hashlib.sha1(css.encode()).hexdigest()[:10]
        self.fajlovi.setdefault(h, css)
        return "s-%s.css" % h

    def zapisi(self, css_dir):
        for h, css in self.fajlovi.items():
            with open(os.path.join(css_dir, "s-%s.css" % h), "w", encoding="utf-8") as f:
                f.write(css)


def reci_iz_skripte(js):
    """Sve reči iz string literala u JS-u (klase koje skripta dodaje ili ubacuje kroz HTML u stringu)."""
    js = re.sub(r"/\*[\s\S]*?\*/", "", js)
    reci = set()
    for m in re.finditer(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"|`((?:[^`\\]|\\.)*)`", js):
        reci.update(_REC.findall(m.group(1) or m.group(2) or m.group(3) or ""))
    return reci


def klase_iz_teksta(t):
    """Klase iz class="…" u bilo kom tekstu (npr. HTML ugrađen u JSON, sa \\" navodnicima)."""
    reci = set()
    for m in re.finditer(r'class=\\?["\']([^"\'\\]*)', t):
        reci.update(m.group(1).split())
    return reci
