"""Jednokratno: pretvara ručno pisanu stranicu src/stranice/IME.html u blokove src/podaci/stranice/IME.json.

Upotreba:  python3 alati/u-blokove.py o-nama clanstvo ...
Prepoznati delovi postaju blokovi sa poljima (naslov, tekst, koraci, kartice, ljudi, fajlovi...),
a sve ostalo ide u blok „HTML“, isto kao pre. Posle pretvaranja build.py proverava da je
napravljena stranica ista kao stara (vidi alati/provera-blokova.py).
"""
import json, os, re, sys

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOREN)
from blokovi import tel_link  # noqa: E402

PRAZNI = {"img", "br", "hr", "input", "meta", "link", "source", "wbr"}
TAG = re.compile(r"<!--.*?-->|<(/?)([a-zA-Z][\w-]*)([^>]*?)(/?)>", re.S)


def deca(s):
    """Deli HTML na elemente najvišeg nivoa (sirovi tekst svakog), uz komentare zasebno."""
    out, dubina, poc, kraj = [], 0, None, 0
    for m in TAG.finditer(s):
        if dubina == 0 and s[kraj:m.start()].strip():
            out.append(s[kraj:m.start()].strip())
        kraj = m.end()
        if m.group(0).startswith("<!--"):
            if dubina == 0:
                out.append(m.group(0))
            continue
        zatv, ime = m.group(1), m.group(2).lower()
        if ime in PRAZNI or m.group(4):
            if dubina == 0:
                out.append(m.group(0))
            continue
        if not zatv:
            if dubina == 0:
                poc = m.start()
            dubina += 1
        else:
            dubina -= 1
            if dubina == 0:
                out.append(s[poc:m.end()])
    if s[kraj:].strip():
        out.append(s[kraj:].strip())
    return out


def cms_slika(p):
    return "/" + p[len("{{ROOT}}"):] if p.startswith("{{ROOT}}static/ors-slike/") else p


def unutra(el):
    return re.match(r"<[^>]+>(.*)</[a-zA-Z0-9]+>\s*$", el, re.S).group(1)


def proza(el):
    """Delovi koje uređujemo kao običan tekst (pasusi i liste bez posebnih klasa)."""
    return re.match(r'<(p|ul|ol)(\s+class="mt")?>', el) is not None


def blok(el):
    m = re.fullmatch(r"\{\{TEMA:([\w-]+):(\d+)\}\}", el)
    if m:
        return {"_block": "tekstovi_teme", "tema": m.group(1), "broj": int(m.group(2))}
    m = re.fullmatch(r'<h([23])(?: class="(mt)")?(?: id="([^"]+)")?>(.*?)</h\1>', el, re.S)
    if m and "<" not in m.group(4):
        b = {"_block": "naslov", "tekst": m.group(4), "nivo": m.group(1)}
        if m.group(2):
            b["razmak"] = True
        if m.group(3):
            b["id"] = m.group(3)
        return b
    m = re.fullmatch(r'<section class="ukratko" aria-labelledby="ukratko-naslov"><h2 id="ukratko-naslov">Ukratko</h2><p>(.*?)</p></section>', el, re.S)
    if m:
        return {"_block": "ukratko", "tekst": m.group(1)}
    m = re.fullmatch(r'<p class="napomena">(.*?)</p>', el, re.S)
    if m:
        return {"_block": "napomena", "tekst": m.group(1)}
    m = re.fullmatch(r'<blockquote class="citat-kratak"><p>(.*?)</p></blockquote>', el, re.S)
    if m:
        return {"_block": "citat", "tekst": m.group(1)}
    m = re.fullmatch(r'<ol class="(koraci|tacke-lista)">(.*)</ol>', el, re.S)
    if m:
        stavke = []
        for li in deca(m.group(2)):
            x = re.fullmatch(r"<li><h3>(.*?)</h3>(.*)</li>", li, re.S)
            if not x:
                return None
            stavke.append({"naslov": x.group(1), "tekst": x.group(2)})
        return {"_block": "koraci", "stil": m.group(1), "stavke": stavke}
    m = re.fullmatch(r'<div class="mreza mreza-2">(.*)</div>', el, re.S)
    if m:
        d = deca(m.group(1))
        if all(x.startswith('<div class="okvir">') for x in d):
            stavke = []
            for x in d:
                y = re.fullmatch(r'<div class="okvir"><h3>(.*?)</h3>(.*)</div>', x, re.S)
                if not y:
                    return None
                stavke.append({"naslov": y.group(1), "tekst": y.group(2)})
            return {"_block": "kartice", "stavke": stavke}
        if all(x.startswith('<article class="kartica">') for x in d):
            stavke = []
            for x in d:
                y = re.fullmatch(r'<article class="kartica"><img src="([^"]*)" alt="([^"]*)" loading="lazy" width="(\d+)" height="(\d+)"><div class="kartica-telo">'
                                 r'(?:<span class="oznaka( oznaka-roze)?">(.*?)</span>)?<h3>(.*?)</h3>(.*)</div></article>', x, re.S)
                if not y:
                    return None
                s = {"slika": y.group(1), "alt": y.group(2), "sirina": int(y.group(3)), "visina": int(y.group(4)), "naslov": y.group(7), "tekst": y.group(8)}
                if y.group(6) is not None:
                    s["oznaka"] = y.group(6)
                    if y.group(5):
                        s["oznaka_roze"] = True
                stavke.append(s)
            return {"_block": "kartice_sa_slikom", "stavke": stavke}
        return None
    m = re.fullmatch(r'<div class="brojke">(.*)</div>', el, re.S)
    if m:
        stavke = []
        for x in deca(m.group(1)):
            y = re.fullmatch(r'<div class="brojka"><b>(.*?)</b><span>(.*?)</span></div>', x, re.S)
            if not y:
                return None
            stavke.append({"broj": y.group(1), "opis": y.group(2)})
        return {"_block": "brojke", "stavke": stavke}
    m = re.fullmatch(r'<ul class="ljudi">(.*)</ul>', el, re.S)
    if m:
        stavke = []
        for x in deca(m.group(1)):
            y = re.fullmatch(r'<li(?: class="sa-foto"><img class="ljudi-foto" src="([^"]*)" alt="" width="240" height="240" loading="lazy"><div)?>'
                             r'<b>(.*?)</b><span>(.*?)</span>(?:</div>)?</li>', x, re.S)
            if not y:
                return None
            s = {"ime": y.group(2), "opis": y.group(3)}
            z = re.fullmatch(r'<a href="([^"]*)"( data-notr)?>([^<]*)</a>', s["ime"])
            if z:
                s["ime"], s["link"] = z.group(3), z.group(1)
                if z.group(2):
                    s["bez_prevoda"] = True
            if y.group(1):
                s["foto"] = cms_slika(y.group(1))
            stavke.append(s)
        return {"_block": "ljudi", "stavke": stavke}
    m = re.fullmatch(r'<ul class="fajlovi">(.*)</ul>', el, re.S)
    if m:
        stavke = []
        for x in deca(m.group(1)):
            y = re.fullmatch(r'<li><a href="([^"]*)"><span class="tip">(.*?)</span>(.*?)</a></li>', x, re.S)
            if not y:
                return None
            stavke.append({"naslov": y.group(3), "link": y.group(1), "tip": y.group(2)})
        return {"_block": "fajlovi", "stavke": stavke}
    m = re.fullmatch(r'<figure class="predsednica-foto portret"><img src="([^"]*)" alt="([^"]*)" width="(\d+)" height="(\d+)"></figure>', el)
    if m:
        return {"_block": "portret", "slika": cms_slika(m.group(1)), "alt": m.group(2), "sirina": int(m.group(3)), "visina": int(m.group(4))}
    m = re.fullmatch(r'<ul class="ljudi partneri">(.*)</ul>', el, re.S)
    if m:
        stavke = []
        for x in deca(m.group(1)):
            y = re.fullmatch(r'<li><img class="partner-slika( partner-logo)?" src="([^"]*)" alt="([^"]*)" width="(\d+)" height="(\d+)" loading="lazy">'
                             r'<div class="partner-telo"><b>(.*?)</b><span>(.*?)</span>(?:<small class="foto-izvor">(.*?)</small>)?</div></li>', x, re.S)
            if not y:
                return None
            s = {"naziv": y.group(6), "opis": y.group(7), "slika": cms_slika(y.group(2)), "alt": y.group(3), "sirina": int(y.group(4)), "visina": int(y.group(5))}
            z = re.fullmatch(r'<a href="([^"]*)">([^<]*)</a>', s["naziv"])
            if z:
                s["naziv"], s["link"] = z.group(2), z.group(1)
            if y.group(1):
                s["logo"] = True
            if y.group(8):
                s["izvor"] = y.group(8)
            stavke.append(s)
        return {"_block": "partneri", "stavke": stavke}
    m = re.fullmatch(r'<ul class="donatori donatori-logotipi">(.*)</ul>', el, re.S)
    if m:
        stavke = []
        for x in deca(m.group(1)):
            y = re.fullmatch(r'<li><span class="donator-logo" aria-hidden="true"  style="-webkit-mask-image:url\(([^)]*)\);mask-image:url\(\1\);aspect-ratio:([\d/]+)"></span></li>', x)
            if not y:
                return None
            stavke.append({"logo": y.group(1), "odnos": y.group(2)})
        return {"_block": "donatori", "stavke": stavke}
    m = re.fullmatch(r'<div class="uplatnica uplata-sa-qr">\s*<dl>(.*?)</dl>\s*<figure class="ips-qr"( data-qr-donacija)?>(.*?)<figcaption>(.*?)</figcaption>\s*</figure>\s*</div>', el, re.S)
    if m:
        b = {"_block": "uplata"}
        polja = {"Primalac": "primalac", "Iznos": "iznos", "Šifra plaćanja": "sifra", "Svrha uplate": "svrha"}
        for k, v in re.findall(r"<dt>(.*?)</dt><dd>(.*?)</dd>", m.group(1), re.S):
            if k == "Račun":
                b["racun"] = re.search(r'data-kopiraj="([^"]*)"', v).group(1)
            else:
                b[polja[k]] = v
        b["qr"] = []
        for img in re.findall(r"<img[^>]*>", m.group(3)):
            q = {"slika": re.search(r'src="([^"]*)"', img).group(1), "alt": re.search(r'alt="([^"]*)"', img).group(1)}
            iz = re.search(r'data-iznos="([^"]*)"', img)
            if iz:
                q["iznos"] = iz.group(1)
            if " hidden" in img:
                q["skriven"] = True
            b["qr"].append(q)
        if m.group(2):
            b["qr_po_iznosu"] = True
        b["qr_opis"] = m.group(4)
        return b
    m = re.fullmatch(r'<div class="osobe">(.*)</div>', el, re.S)
    if m:
        stavke = []
        for x in deca(m.group(1)):
            y = re.fullmatch(r'<article class="osoba">\s*<div class="osoba-foto (roze|rezeda)" role="img" aria-label="Mesto za fotografiju"><span class="inicijali" aria-hidden="true">(.*?)</span><span class="foto-napomena">Fotografija uskoro</span></div>\s*'
                             r'<div class="osoba-telo">\s*<span class="osoba-grad">(.*?)</span>\s*<h3>(.*?)</h3>\s*(?:<p class="osoba-mesto">(.*?)</p>\s*)?(?:<span class="termin">(.*?)</span>\s*)?(?:<p class="osoba-napomena">(.*?)</p>\s*)?'
                             r'<div class="osoba-kontakt">\s*(?:<a class="dugme dugme-mali dugme-rezeda" href="tel:[^"]*"><span>Pozovite</span> <span data-notr>(.*?)</span></a>\s*)?'
                             r'(?:<a class="dugme dugme-mali dugme-obrub" href="mailto:([^"]*)">Pišite</a>\s*)?(?:<a class="osoba-link" href="([^"]*)">(.*?)</a>\s*)?</div>\s*</div>\s*</article>', x, re.S)
            if not y:
                return None
            o = {"ime": y.group(4), "grad": y.group(3), "boja": y.group(1), "inicijali": y.group(2)}
            for k, g in (("mesto", 5), ("termin", 6), ("napomena", 7), ("telefon", 8), ("mejl", 9), ("link", 10), ("link_tekst", 11)):
                if y.group(g):
                    o[k] = y.group(g)
            stavke.append(o)
        return {"_block": "osobe", "stavke": stavke}
    m = re.fullmatch(r'<div class="mreza mreza-3">(.*)</div>', el, re.S)
    if m:
        stavke = []
        for x in deca(m.group(1)):
            y = re.fullmatch(r'<div class="kontakt-kartica"(?: id="grad-([\w-]+)" data-grad="\1")?>\s*<h3>(.*?)</h3>\s*(?:<p class="uloga">(.*?)</p>\s*)?(?:<span class="termin">(.*?)</span>\s*)?(?:<p class="uloga">(.*?)</p>\s*)?'
                             r'(?:<a class="tel" href="tel:[^"]*" data-notr>(.*?)</a>\s*)?(?:<a class="mejl" href="mailto:([^"]*)">\7</a>\s*)?(?:<p class="uloga">(.*?)</p>\s*)?</div>', x, re.S)
            if not y:
                return None
            k = {"naslov": y.group(2)}
            for ime, g in (("grad", 1), ("opis", 3), ("termin", 4), ("napomena", 5), ("telefon", 6), ("mejl", 7), ("dodatno", 8)):
                if y.group(g):
                    k[ime] = y.group(g)
            stavke.append(k)
        return {"_block": "kontakti", "stavke": stavke}
    return None


def okvir(el):
    m = re.fullmatch(r'<div class="okvir(?: okvir-(roze|rezeda))?">(.*)</div>', el, re.S)
    if not m:
        return None
    d = deca(m.group(2))
    h = re.fullmatch(r"<h2>(.*?)</h2>", d[0]) if d else None
    if not h:
        return None
    if len(d) == 2 and d[1].startswith('<ul class="sadrzaj-stranice">'):
        return {"_block": "sadrzaj", "naslov": h.group(1),
                "stavke": re.findall(r'<li><a href="([^"]*)">(.*?)</a></li>', d[1])}
    b = {"_block": "okvir", "boja": m.group(1) or "obican", "naslov": h.group(1)}
    tekst = []
    for x in d[1:]:
        t = re.fullmatch(r'<a class="tel" href="([^"]*)" data-notr>(.*?)</a>', x)
        e = re.fullmatch(r'<a class="mejl" href="mailto:([^"]*)">\1</a>', x)
        g = re.fullmatch(r'<a class="dugme dugme-(roze|rezeda|obrub) dugme-mali" href="([^"]*)">(.*?)</a>', x)
        if t and tel_link(t.group(2)) == t.group(1):
            b["telefon"] = t.group(2)
        elif e:
            b["mejl"] = e.group(1)
        elif g:
            b["dugme_boja"], b["dugme_link"], b["dugme_tekst"] = g.groups()
        elif x.startswith("<p") and "telefon" not in b and "mejl" not in b and "dugme_tekst" not in b:
            tekst.append(x)
        else:
            return None
    if tekst:
        b["tekst"] = "\n".join(tekst)
    return b


def pretvori(ime):
    izvor = open(os.path.join(KOREN, "src", "stranice", ime + ".html"), encoding="utf-8").read()
    m = re.match(r"^\s*<!--meta\s*(\{.*?\})\s*-->\s*", izvor, re.S)
    meta = json.loads(m.group(1))
    telo = izvor[m.end():]
    beleske = []
    while True:  # komentari na početku (npr. „NACRT … čeka proveru“) idu u belešku za urednike
        k = re.match(r"\s*<!--(.*?)-->\s*", telo, re.S)
        if not k:
            break
        beleske.append(k.group(1).strip())
        telo = telo[k.end():]
    d = {k: meta[k] for k in ("naslov", "meni", "opis", "uvod") if k in meta}
    if "mrvice" in meta:
        d["mrvice"] = [{"tekst": t, "link": l} for t, l in meta["mrvice"]]
    for k in meta:
        if k not in ("naslov", "meni", "opis", "uvod", "mrvice"):
            d[k] = meta[k]
    r = re.fullmatch(r'<div class="wrap sadrzaj-raspored">\s*<article class="tekst( [\w -]+)?"( style="max-width:none")?>(.*)</article>\s*(?:<aside class="bocno( sidebar)?">(.*)</aside>\s*)?</div>\s*', telo, re.S)
    if r:
        if r.group(1):
            d["klasa"] = r.group(1).strip()   # izgled posebne stranice (npr. lista-za-stampu)
        if r.group(2):
            d["siroko"] = True
        if r.group(4):
            d["bocno_sidebar"] = True
        glavno, bocno = r.group(3), r.group(5) or ""
    else:
        r = re.fullmatch(r'<div class="wrap" style="padding-top:36px;padding-bottom:64px">(.*)</div>\s*', telo, re.S)
        if r:
            d["raspored"] = "ceo"
            glavno, bocno = r.group(1), ""
        elif "--sekcije" in sys.argv:
            # stranica od celih sekcija (npr. početna): svaka sekcija je HTML blok koji se pomera ili briše
            d["raspored"] = "sekcije"
            glavno, bocno = telo, ""
        else:
            raise SystemExit("%s: raspored stranice nije prepoznat, ostaje HTML (za stranicu od sekcija: --sekcije)" % ime)
    blokovi = []
    for el in deca(glavno):
        if el.startswith("<!--"):
            beleske.append(el[4:-3].strip())
            continue
        if d.get("raspored") == "sekcije":
            blokovi.append({"_block": "html", "kod": el})
            continue
        b = blok(el)
        if b is None and proza(el):
            if blokovi and blokovi[-1]["_block"] == "tekst":
                blokovi[-1]["sadrzaj"] += "\n" + el
            else:
                blokovi.append({"_block": "tekst", "sadrzaj": el})
            continue
        if b is None:
            if blokovi and blokovi[-1]["_block"] == "html":
                blokovi[-1]["kod"] += "\n" + el
            else:
                blokovi.append({"_block": "html", "kod": el})
            continue
        blokovi.append(b)
    if beleske:
        d["beleska"] = "\n".join(beleske)
    d["blokovi"] = blokovi
    d["bocno"] = []
    for el in deca(bocno):
        b = okvir(el) or {"_block": "html", "kod": el}
        if b["_block"] == "sadrzaj":
            # stavke koje vode na naslove ove stranice upisujemo u te naslove (polje „U sadržaju“)
            dodatno = []
            for link, tekst in b.pop("stavke"):
                cilj = next((x for x in blokovi if x["_block"] == "naslov" and link == "#" + x.get("id", "")), None)
                if cilj is not None and not dodatno:
                    cilj["u_sadrzaju"] = tekst
                else:
                    dodatno.append({"tekst": tekst, "link": link})
            if dodatno:
                b["dodatno"] = dodatno
        d["bocno"].append(b)
    if d.get("raspored") in ("ceo", "sekcije") or not d["bocno"]:
        del d["bocno"]
    put = os.path.join(KOREN, "src", "podaci", "stranice", ime + ".json")
    os.makedirs(os.path.dirname(put), exist_ok=True)
    with open(put, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")
    vrste = [b["_block"] for b in blokovi]
    print("%s: %d blokova (%s), od toga HTML: %d" % (ime, len(vrste), ", ".join(sorted(set(vrste))), vrste.count("html")))


if __name__ == "__main__":
    for ime in sys.argv[1:]:
        if not ime.startswith("--"):
            pretvori(ime)
