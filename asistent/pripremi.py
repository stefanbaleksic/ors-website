#!/usr/bin/env python3
"""ORS asistent: priprema sajta posle build.py.

Pokretanje (iz foldera ors-sajt/):
    python3 izvor/build.py
    python3 asistent/pripremi.py

Šta radi (ne menja build.py ni izvorne fajlove sajta, samo izlaz u dist/):
  1. Iz gotovih stranica u dist/lat/ (latinica) pravi indeks znanja
     asistent/worker/src/indeks.json. On se ugrađuje u server, pa posle
     izmena sadržaja treba ponovo objaviti server (npm run deploy).
  2. Kopira widget (asistent/widget/*) u dist/asistent/.
  3. U svaku HTML stranicu (ćirilica u korenu, lat/, en/) ubacuje jedan <script> tag
     sa adresom servera. Ako je tag već tu, samo ga osvežava.

Opcije:
    --dist PUTANJA     folder sa gotovim sajtom (podrazumevano izvor/dist)
    --server ADRESA    adresa Cloudflare Worker-a, npr. https://ors-asistent.ors.workers.dev
                       (podrazumevano se čita iz asistent/podesavanja.json)
    --indeks PUTANJA   gde se upisuje indeks (podrazumevano asistent/worker/src/indeks.json)
    --bez-widgeta      napravi samo indeks, ne diraj HTML
    --demo             simulacija za prototip: widget radi bez servera i bez AI,
                       pretražuje dist/asistent/demo-indeks.json u pregledaču
    --kompaktno        uz --demo, za sajt napravljen sa build.py --kompaktno
                       (članci su na arhiva-GODINA.html#vID umesto vest-ID.html)
"""
import html
import json
import os
import re
import shutil
import sys
from html.parser import HTMLParser

OVDE = os.path.dirname(os.path.abspath(__file__))

# Stranice koje su samo spiskovi drugih stranica: ne ulaze u indeks,
# jer bi dupli tekst gurao prave članke iz rezultata.
PRESKOCI = re.compile(r"^(arhiva(-\d{4})?|tema-.*|vesti|404)\.html$")

BLOK = {"p", "li", "h1", "h2", "h3", "h4", "h5", "dt", "dd", "tr", "div",
        "section", "article", "aside", "blockquote", "br", "figcaption", "td", "th"}
NASLOV = {"h1", "h2", "h3", "h4"}
IZBACI_KLASE = {"mrvice", "clanak-nav", "kopiraj", "vidljivo-samo-citacu", "deljenje", "prototip-traka"}
IZBACI_TAGOVE = {"script", "style", "button", "svg", "noscript", "form", "template", "aside"}
# Bočne kolone (kontakt helpera, "Još iz teme") se ponavljaju na stotinama stranica,
# pa bi zagušile pretragu. Kontakt podaci su ionako na kontakt.html i podrska.html.

MAX_ZNAKOVA = 1100   # približna veličina jednog odlomka


class Citac(HTMLParser):
    """Izvlači naslov stranice, datum i tekst iz <main>, podeljen po naslovima."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.naslov = ""
        self.opis = ""
        self.datum = ""
        self.u_title = False
        self.u_main = 0
        self.preskoci = 0          # dubina elementa koji se ne čita
        self.stek = []             # (tag, preskacem)
        self.delovi = []           # [(odeljak, tekst)]
        self.odeljak = ""
        self.red = []
        self.u_naslovu = False
        self.naslov_buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self.u_title = True
        if tag == "meta" and a.get("name") == "description":
            self.opis = a.get("content") or ""
        if tag == "main":
            self.u_main += 1
        if not self.u_main:
            return
        if tag == "time" and not self.datum and a.get("datetime"):
            self.datum = a["datetime"][:10]
        if tag in ("img", "input", "meta", "link", "hr", "br", "wbr", "source"):
            if tag == "br":
                self._prelom()
            return
        klase = set((a.get("class") or "").split())
        skip = tag in IZBACI_TAGOVE or bool(klase & IZBACI_KLASE) or a.get("aria-hidden") == "true"
        self.stek.append((tag, skip))
        if skip:
            self.preskoci += 1
            return
        if self.preskoci:
            return
        if tag in BLOK:
            self._prelom()
        if tag in NASLOV:
            self.u_naslovu = True
            self.naslov_buf = []

    def handle_endtag(self, tag):
        if tag == "title":
            self.u_title = False
        if not self.u_main:
            return
        if tag == "main":
            self._prelom()
            self.u_main -= 1
            return
        # zatvori do odgovarajućeg taga (tolerantno na loš HTML)
        while self.stek:
            t, skip = self.stek.pop()
            if skip:
                self.preskoci -= 1
            if t == tag:
                break
        if self.preskoci:
            return
        if tag in NASLOV and self.u_naslovu:
            self.u_naslovu = False
            n = " ".join("".join(self.naslov_buf).split())
            self._prelom()
            if n:
                self.odeljak = n
                self.delovi.append(("#", n))
        elif tag in BLOK:
            self._prelom()

    def handle_data(self, d):
        if self.u_title:
            self.naslov += d
            return
        if not self.u_main or self.preskoci:
            return
        if self.u_naslovu:
            self.naslov_buf.append(d)
        else:
            self.red.append(d)

    def _prelom(self):
        t = " ".join("".join(self.red).split())
        self.red = []
        if t:
            self.delovi.append((self.odeljak, t))


def odlomci(stranica, put, c):
    """Deli tekst stranice na odlomke od ~MAX_ZNAKOVA, po odeljcima."""
    naslov = re.sub(r"\s*\|\s*ORS\s*$", "", " ".join(c.naslov.split()))
    rez, buf, odeljak = [], [], ""
    pocetni = [""]   # odeljak u kome odlomak počinje

    def zatvori():
        tekst = "\n".join(buf).strip()
        odeljak = pocetni[0]
        if len(tekst) > 40:
            rez.append({
                "url": put,
                "naslov": naslov,
                "odeljak": odeljak if odeljak and odeljak != naslov else "",
                "datum": c.datum,
                "tekst": tekst,
            })

    for odel, tekst in c.delovi:
        if odel == "#":
            if sum(len(x) for x in buf) > 250:
                zatvori()
                buf = []
            odeljak = tekst
            if not buf:
                pocetni[0] = odeljak
            buf.append("## " + tekst)
            continue
        if sum(len(x) for x in buf) + len(tekst) > MAX_ZNAKOVA and buf:
            zatvori()
            buf = []
            pocetni[0] = odeljak
        while len(tekst) > MAX_ZNAKOVA * 1.5:   # vrlo dug pasus: seci po rečenici
            rez_mesto = tekst.rfind(". ", 0, MAX_ZNAKOVA)
            rez_mesto = rez_mesto + 1 if rez_mesto > 200 else MAX_ZNAKOVA
            buf.append(tekst[:rez_mesto])
            zatvori()
            buf = []
            pocetni[0] = odeljak
            tekst = tekst[rez_mesto:].strip()
        if not buf:
            pocetni[0] = odeljak
        buf.append(tekst)
    zatvori()
    return rez


def napravi_indeks(dist):
    stavke = []
    # indeks se pravi iz latinice (dist/lat/; ćirilica je u korenu). Stariji izlaz bez lat/ ima latinicu u korenu.
    izvor = os.path.join(dist, "lat") if os.path.isdir(os.path.join(dist, "lat")) else dist
    for ime in sorted(os.listdir(izvor)):
        if not ime.endswith(".html") or PRESKOCI.match(ime):
            continue
        with open(os.path.join(izvor, ime), encoding="utf-8") as f:
            c = Citac()
            c.feed(f.read())
        stavke.extend(odlomci(ime, ime, c))
    for i, s in enumerate(stavke):
        s["id"] = i
    return stavke


def ugradi_tag(dist, server, verzija):
    """Ubacuje <script> widgeta u sve stranice. Putanja do dist/asistent/ zavisi od dubine."""
    oznaka_poc, oznaka_kraj = "<!-- ors-asistent -->", "<!-- /ors-asistent -->"
    obrazac = re.compile(re.escape(oznaka_poc) + ".*?" + re.escape(oznaka_kraj), re.S)
    broj = 0
    for koren, _, fajlovi in os.walk(dist):
        rel = os.path.relpath(koren, dist)
        if rel.split(os.sep)[0] in ("asistent", "static"):
            continue
        dubina = 0 if rel == "." else len(rel.split(os.sep))
        pre = "../" * dubina
        for ime in fajlovi:
            if not ime.endswith(".html"):
                continue
            p = os.path.join(koren, ime)
            with open(p, encoding="utf-8") as f:
                s = f.read()
            tag = (f'{oznaka_poc}<link rel="stylesheet" href="{pre}asistent/ors-asistent.css?v={verzija}">'
                   f'<script src="{pre}asistent/ors-asistent.js?v={verzija}" defer '
                   f'data-server="{html.escape(server)}"></script>{oznaka_kraj}')
            if obrazac.search(s):
                novo = obrazac.sub(tag, s)
            elif "</body>" in s:
                novo = s.replace("</body>", tag + "\n</body>", 1)
            else:
                continue
            if novo != s:
                with open(p, "w", encoding="utf-8") as f:
                    f.write(novo)
            broj += 1
    return broj


def main():
    args = sys.argv[1:]

    def opcija(ime, podr=None):
        if ime in args:
            i = args.index(ime)
            return args[i + 1]
        return podr

    dist = opcija("--dist", os.path.join(OVDE, "..", "izvor", "dist"))
    dist = os.path.abspath(dist)
    podes = {}
    p_podes = os.path.join(OVDE, "podesavanja.json")
    if os.path.exists(p_podes):
        with open(p_podes, encoding="utf-8") as f:
            podes = json.load(f)
    server = "demo" if "--demo" in args else opcija("--server", podes.get("server", ""))

    if not os.path.isdir(dist):
        sys.exit(f"Nema foldera {dist}. Prvo pokrenite build.py.")

    stavke = napravi_indeks(dist)
    p_indeks = opcija("--indeks", os.path.join(OVDE, "worker", "src", "indeks.json"))
    os.makedirs(os.path.dirname(os.path.abspath(p_indeks)), exist_ok=True)
    with open(p_indeks, "w", encoding="utf-8") as f:
        json.dump({"verzija": 1, "odlomci": stavke}, f, ensure_ascii=False, separators=(",", ":"))
    vel = os.path.getsize(p_indeks) / 1024 / 1024
    stranica = len({s["url"] for s in stavke})
    print(f"Indeks: {len(stavke)} odlomaka sa {stranica} stranica ({vel:.1f} MB) -> {p_indeks}")

    if "--bez-widgeta" in args:
        return
    cilj = os.path.join(dist, "asistent")
    os.makedirs(cilj, exist_ok=True)
    if not server:
        print("UPOZORENJE: adresa servera nije podešena (asistent/podesavanja.json, polje \"server\").\n"
              "Widget se ugrađuje, ali će posetiocima pisati da asistent trenutno nije dostupan.")
    w = os.path.join(OVDE, "widget")
    for ime in os.listdir(w):
        shutil.copy2(os.path.join(w, ime), os.path.join(cilj, ime))
    if server == "demo":
        demo = []
        for st in stavke:
            d = {k: st[k] for k in ("url", "naslov", "odeljak", "tekst") if st.get(k)}
            m = re.match(r"vest-(\d+)\.html$", st["url"])
            if "--kompaktno" in args and m and st.get("datum"):
                d["url"] = f"arhiva-{st['datum'][:4]}.html#v{m.group(1)}"
            demo.append(d)
        with open(os.path.join(cilj, "demo-indeks.json"), "w", encoding="utf-8") as f:
            json.dump({"odlomci": demo}, f, ensure_ascii=False, separators=(",", ":"))
        print("Demo režim: widget radi bez servera (simulacija), indeks u dist/asistent/demo-indeks.json")
    import hashlib
    h = hashlib.sha1()
    for ime in sorted(os.listdir(w)):
        with open(os.path.join(w, ime), "rb") as f:
            h.update(f.read())
    n = ugradi_tag(dist, server, h.hexdigest()[:8])
    print(f"Widget ugrađen u {n} stranica.")


if __name__ == "__main__":
    main()
