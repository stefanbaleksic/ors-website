#!/usr/bin/env python3
"""Jednokratni uvoz sadržaja sa starog sajta ors.rs.

Ulaz:  alati/ors-izvoz-2026-11-25.json (sirovi izvoz: članci, stranice, fajlovi)
Izlaz: src/podaci/arhiva.json  (svi članci, očišćen HTML)
       src/podaci/fajlovi.json (svi dokumenti sa stranice "Brošure i fajlovi")

Posle uvoza, nove vesti se dodaju ručno na vrh src/podaci/arhiva.json.
Ovu skriptu više ne treba pokretati, osim ako ponovo uvozite sa starog sajta
(tada bi pregazila ručne izmene u arhiva.json).
"""
import json, os, re, html
from datetime import date

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ULAZ = os.path.join(KOREN, "alati", "ors-izvoz-2026-11-25.json")

TEME = {  # naziv kategorije na starom sajtu -> slug teme na novom
    "Vesti": "vesti", "Kongres UReS/ORS": "kongres", "Stinova nagrada": "stinova-nagrada", "Obaveštenja": "obavestenja",
    "Eular": "eular", "Saveti": "saveti", "Izveštaji": "izvestaji", "Psihološki kutak": "psiholoski-kutak",
    "Projekti": "projekti", "Sistemska skleroza": "sistemska-skleroza", "Aktivnosti ORS": "aktivnosti",
    "EULAR PARE": "eular-pare", "AGORA": "agora", "Podružnica Niš": "podruznica-nis", "ENFA": "enfa",
    "Savetovalište": "savetovaliste", "Brosure": "brosure", "Podružnica Novi Sad": "podruznica-novi-sad",
    "Time2Research - Vreme je za istraživanja": "time2research", "EPIS": "epis",
}
MESECI = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
STRANICE = {  # stare /stranica/... adrese -> nove stranice
    "o-nama": "o-nama.html", "clanstvo": "clanstvo.html", "predsednica": "o-nama.html#ljudi", "upravni-odbor": "o-nama.html#ljudi",
    "nadzorni-odbor": "o-nama.html#ljudi", "osnivaci": "o-nama.html#osnivaci", "podruznice": "kontakt.html#podruznice",
    "donatori": "o-nama.html#partneri", "partneri": "o-nama.html#partneri", "kontakt": "kontakt.html",
    "kurs-samopomoci": "podrska.html#vezbe", "vezbe": "podrska.html#vezbe",
}
ORS = r"(?:https?://(?:www\.)?ors\.(?:rs|website)/*)"


def datum(s):
    m = re.match(r"(\w{3}) (\d+), (\d{4})", s)
    return date(int(m.group(3)), MESECI[m.group(1)], int(m.group(2))).isoformat()


def storage(put):
    """'/storage/posts/x.jpg' -> 'posts/x.jpg' (putanja u odnosu na storage)."""
    return re.sub(r"^" + ORS + r"?/*storage/+", "", put)


HOMOGLIFI = str.maketrans("аеорсхуАЕОРСХКМТВНіј", "aeorcxyAEOPCXKMTBHij")


def popravi_mesana_slova(t):
    """Reči u kojima su pomešana latinična i ćirilična slova (npr. ćirilično 'е' u latiničnoj reči)."""
    def rec(m):
        w = m.group(0)
        lat = len(re.findall(r"[A-Za-zčćžšđČĆŽŠĐ]", w))
        cir = len(re.findall(r"[\u0400-\u04FF]", w))
        return w.translate(HOMOGLIFI) if lat and cir and lat >= cir else w
    return re.sub(r"[\w\u0400-\u04FF]+", rec, t)


def ocisti(h):
    h = popravi_mesana_slova(h)
    # ostaci WordPress kratkih kodova
    galerija = bool(re.search(r"\[gallery[^\]]*\]", h))
    h = re.sub(r"\[gallery[^\]]*\]", "", h)
    h = re.sub(r"\[embed\]\s*(\S+?)\s*\[/embed\]", r'<p class="video-link"><a href="\1">Pogledajte video</a></p>', h)
    h = re.sub(r"\[caption[^\]]*\](.*?)\[/caption\]", r"\1", h, flags=re.S)
    izgubljene = galerija or 'src="DATA-SLIKA"' in h
    # dugmad za deljenje
    h = re.sub(r'\s*<a href="(?:https?:)?//(?:www\.)?(?:facebook\.com/sharer|twitter\.com/intent)[^>]*>.*?</a>', "", h, flags=re.S)
    h = re.sub(r'<img src="DATA-SLIKA"[^>]*>', "", h)
    h = h.replace("​", "").replace("\t", " ")

    def src(m):
        s = m.group(1)
        if re.match(ORS + r"?/*storage/", s) or s.startswith("/storage/"):
            return '<img src="{{ORS-SLIKA:%s}}"' % storage(s)
        return '<img src="%s"' % s
    h = re.sub(r'<img src="([^"]*)"', src, h)

    def href(m):
        s = m.group(1)
        if re.match(ORS + r"?/*storage/", s) or s.startswith("/storage/"):
            return 'href="{{ORS-FAJL:%s}}"' % storage(s)
        v = re.match(ORS + r"?/vesti/(\d+)", s)
        if v:
            return 'href="{{VEST:%s}}"' % v.group(1)
        st = re.match(ORS + r"?/stranica/([^\"?#]+)", s)
        if st and st.group(1).lower() in STRANICE:
            return 'href="{{ROOT}}%s"' % STRANICE[st.group(1).lower()]
        if re.match(ORS, s) or re.match(r"https?://ivart\.org", s):
            return 'href="#stari-link"'  # stari WordPress linkovi više ne postoje
        return 'href="%s"' % s
    h = re.sub(r'href="([^"]*)"', href, h)
    # mrtve linkove pretvori u običan tekst
    h = re.sub(r'<a href="#stari-link">(.*?)</a>', r"\1", h, flags=re.S)
    h = re.sub(r'<a href="">(.*?)</a>', r"\1", h, flags=re.S)

    # video umesto ugrađenog plejera: link (bez kolačića trećih strana)
    def video(m):
        s = m.group(1)
        y = re.search(r"youtube(?:-nocookie)?\.com/embed/([\w-]+)", s)
        url = ("https://www.youtube.com/watch?v=" + y.group(1)) if y else s
        return '<p class="video-link"><a href="%s">Pogledajte video</a></p>' % url
    h = re.sub(r'<iframe src="([^"]*)"></iframe>', video, h)

    # naslovi: h3 -> h2, h4 -> h3 (naslov članka je h1)
    h = re.sub(r"<(/?)h3>", r"<\1h2>", h)
    h = re.sub(r"<(/?)h4>", r"<\1h3>", h)
    # golim tekstom između blokova napravi pasuse
    blok = r"(</?(?:p|ul|ol|li|h2|h3|table|tbody|thead|tr|td|th|blockquote)\b[^>]*>)"
    delovi = re.split(blok, h)
    out, dubina = [], 0
    for d in delovi:
        if re.match(blok, d):
            tag = re.match(r"</?(\w+)", d).group(1)
            if tag in ("ul", "ol", "table", "blockquote", "li", "td", "th", "p", "h2", "h3", "tr", "tbody", "thead"):
                dubina += -1 if d.startswith("</") else 1
            out.append(d)
        else:
            if dubina == 0 and re.sub(r"<br>|\s", "", d):
                d = re.sub(r"^(\s*<br>)+|(<br>\s*)+$", "", d.strip())
                for par in re.split(r"(?:\s*<br>\s*){2,}", d):
                    if par.strip():
                        out.append("<p>%s</p>" % par.strip())
            else:
                out.append(d)
    h = "".join(out)
    h = re.sub(r'<p>\s*(<p class="video-link">.*?</p>)\s*</p>', r"\1", h)
    h = re.sub(r"<(ol|ul)>\s*<\1>(.*?)</\1>\s*</\1>", r"<\1>\2</\1>", h, flags=re.S)
    h = re.sub(r"(?:<br>\s*){3,}", "<br><br>", h)
    h = re.sub(r"<p>\s*(?:<br>\s*)*\s*</p>", "", h)
    h = re.sub(r"<(strong|em)>\s*</\1>", "", h)
    h = re.sub(r"<p>\s*(<br>\s*)+", "<p>", h)
    h = re.sub(r"(\s*<br>)+\s*</p>", "</p>", h)
    h = re.sub(r"[  ]{2,}", " ", h)
    h = re.sub(r"\n\s*", "\n", h).strip()
    return h, izgubljene


def izvod(h, n=190):
    t = re.sub(r"<[^>]+>", " ", h)
    t = html.unescape(re.sub(r"\{\{[^}]+\}\}", "", t))
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0].rstrip(",.;:–-") + "…"


def main():
    sirovo = json.load(open(ULAZ, encoding="utf-8"))
    arhiva = []
    for o in sirovo:
        if o["tip"] != "vest":
            continue
        telo, izgubljene = ocisti(o["html"])
        slika = storage(o["th"] or o["img"])
        if slika and (not re.search(r"\.(jpe?g|png|gif|webp)$", slika, re.I) or "ors-logo" in slika):
            slika = ""
        # ako je ista slika i u tekstu kao prva, ne prikazuj je dvaput
        arhiva.append({
            "id": o["id"], "naslov": popravi_mesana_slova(html.unescape(o["naslov"])).strip(), "datum": datum(o["datum"]),
            "teme": [TEME[k] for k in o["kat"].split(";") if k in TEME],
            "slika": slika, "izvod": izvod(telo), "html": telo,
            **({"slike_na_starom_sajtu": True} if izgubljene else {}),
        })
    arhiva.sort(key=lambda a: (a["datum"], a["id"]), reverse=True)
    fajlovi = []
    for o in sirovo:
        if o["tip"] == "fajl":
            fajlovi.append({"naziv": o["t"], "put": storage(o["h"])})
    with open(os.path.join(KOREN, "src", "podaci", "arhiva.json"), "w", encoding="utf-8") as f:
        json.dump(arhiva, f, ensure_ascii=False, indent=1)
    with open(os.path.join(KOREN, "src", "podaci", "fajlovi.json"), "w", encoding="utf-8") as f:
        json.dump(fajlovi, f, ensure_ascii=False, indent=1)
    print("Uvezeno: %d članaka, %d fajlova" % (len(arhiva), len(fajlovi)))


if __name__ == "__main__":
    main()
