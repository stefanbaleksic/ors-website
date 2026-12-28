"""Stranice sastavljene od blokova (src/podaci/stranice/*.json), koje se uređuju u CMS-u.

Svaka stranica je JSON sa naslovom, opisom i uvodom, listom blokova za glavni deo („blokovi“)
i listom okvira za bočnu kolonu („bocno“). Blokovi se u CMS-u dodaju, brišu i pomeraju;
ovde se od njih pravi isti HTML kakav je ranije bio ručno pisan u src/stranice/*.html.
Polje „_block“ kaže koja je vrsta bloka (tako ga upisuje Pages CMS).
"""
import html as _html
import re

esc = lambda s: _html.escape(s or "", quote=True)


def _klase(*k):
    return " ".join(x for x in k if x)


def _atr(ime, v):
    return ' %s="%s"' % (ime, v) if v else ""


def tel_link(broj):
    """„060 33 44 692“ -> „tel:+381603344692“."""
    cifre = re.sub(r"\D", "", broj or "")
    if cifre.startswith("0"):
        cifre = "381" + cifre[1:]
    return "tel:+" + cifre


def slika_src(p):
    """Slike izabrane u CMS-u imaju adresu /static/...; na sajtu idu relativno (latinica, ćirilica, engleski)."""
    return "{{ROOT}}" + p[1:] if (p or "").startswith("/static/") else (p or "")


def naslov(b):
    nivo = str(b.get("nivo") or "2")
    klasa = "mt" if b.get("razmak") else ""
    return "<h%s%s%s>%s</h%s>" % (nivo, _atr("class", klasa), _atr("id", b.get("id")), b["tekst"], nivo)


def tekst(b):
    return (b.get("sadrzaj") or "").strip()


def ukratko(b):
    return ('<section class="ukratko" aria-labelledby="ukratko-naslov"><h2 id="ukratko-naslov">Ukratko</h2>'
            '<p>%s</p></section>' % b["tekst"])


def napomena(b):
    return '<p class="napomena">%s</p>' % b["tekst"]


def citat(b):
    return '<blockquote class="citat-kratak"><p>%s</p></blockquote>' % b["tekst"]


def koraci(b):
    klasa = b.get("stil") or "koraci"
    stavke = "".join("<li><h3>%s</h3>%s</li>" % (s["naslov"], (s.get("tekst") or "").strip()) for s in b.get("stavke", []))
    return '<ol class="%s">%s</ol>' % (klasa, stavke)


def kartice(b):
    stavke = "".join('<div class="okvir"><h3>%s</h3>%s</div>' % (s["naslov"], (s.get("tekst") or "").strip()) for s in b.get("stavke", []))
    return '<div class="mreza mreza-2">%s</div>' % stavke


def kartice_sa_slikom(b):
    out = []
    for s in b.get("stavke", []):
        oznaka = ('<span class="%s">%s</span>' % (_klase("oznaka", "oznaka-roze" if s.get("oznaka_roze") else ""), s["oznaka"])) if s.get("oznaka") else ""
        out.append('<article class="kartica"><img src="%s" alt="%s" loading="lazy" width="%s" height="%s"><div class="kartica-telo">%s<h3>%s</h3>%s</div></article>'
                   % (s["slika"], esc(s.get("alt")), s.get("sirina") or 640, s.get("visina") or 400, oznaka, s["naslov"], (s.get("tekst") or "").strip()))
    return '<div class="mreza mreza-2">%s</div>' % "".join(out)


def brojke(b):
    return '<div class="brojke">%s</div>' % "".join(
        '<div class="brojka"><b>%s</b><span>%s</span></div>' % (s["broj"], s["opis"]) for s in b.get("stavke", []))


def ljudi(b):
    out = []
    for s in b.get("stavke", []):
        ime = s["ime"]
        if s.get("link"):
            ime = '<a href="%s"%s>%s</a>' % (s["link"], " data-notr" if s.get("bez_prevoda") else "", ime)
        telo = "<b>%s</b><span>%s</span>" % (ime, s.get("opis") or "")
        if s.get("foto"):
            out.append('<li class="sa-foto"><img class="ljudi-foto" src="%s" alt="" width="240" height="240" loading="lazy"><div>%s</div></li>' % (slika_src(s["foto"]), telo))
        else:
            out.append("<li>%s</li>" % telo)
    return '<ul class="ljudi">%s</ul>' % "".join(out)


def fajlovi(b):
    return '<ul class="fajlovi">%s</ul>' % "".join(
        '<li><a href="%s"><span class="tip">%s</span>%s</a></li>' % (s["link"], s.get("tip") or "PDF", s["naslov"]) for s in b.get("stavke", []))


def portret(b):
    return '<figure class="predsednica-foto portret"><img src="%s" alt="%s" width="%s" height="%s"></figure>' % (
        slika_src(b["slika"]), esc(b.get("alt")), b.get("sirina") or 458, b.get("visina") or 458)


def partneri(b):
    out = []
    for s in b.get("stavke", []):
        naziv = '<a href="%s">%s</a>' % (s["link"], s["naziv"]) if s.get("link") else s["naziv"]
        izvor = '<small class="foto-izvor">%s</small>' % s["izvor"] if s.get("izvor") else ""
        out.append('<li><img class="%s" src="%s" alt="%s" width="%s" height="%s" loading="lazy"><div class="partner-telo"><b>%s</b><span>%s</span>%s</div></li>'
                   % (_klase("partner-slika", "partner-logo" if s.get("logo") else ""), slika_src(s["slika"]), esc(s.get("alt")),
                      s.get("sirina") or 800, s.get("visina") or 450, naziv, s.get("opis") or "", izvor))
    return '<ul class="ljudi partneri">%s</ul>' % "".join(out)


def donatori(b):
    out = []
    for s in b.get("stavke", []):
        u = s["logo"]
        out.append('<li><span class="donator-logo" aria-hidden="true"  style="-webkit-mask-image:url(%s);mask-image:url(%s);aspect-ratio:%s"></span></li>'
                   % (u, u, s.get("odnos") or "4/1"))
    return '<ul class="donatori donatori-logotipi">%s</ul>' % "".join(out)


def _iznos_lepo(iznos):
    """„1000“ -> „1.000,00“ (kako piše na uplatnici)."""
    try:
        return "{:,.2f}".format(float(str(iznos).replace(".", "").replace(",", "."))).replace(",", " ").replace(".", ",").replace(" ", ".")
    except ValueError:
        return iznos or ""


def ips_podaci(b, iznos="{IZNOS}"):
    """Tekst IPS QR koda (standard NBS) kao u alati/ips_qr.py; {IZNOS} zamenjuje site.js kada posetilac izabere iznos."""
    racun = re.sub(r"\D", "", b.get("racun") or "")
    primalac = (b.get("primalac") or "") + ("\r\n" + b["adresa"] if b.get("adresa") else "")
    return "|".join(["K:PR", "V:01", "C:1", "R:" + racun, "N:" + primalac[:70], "I:RSD" + iznos,
                     "SF:" + (b.get("sifra") or "289"), "S:" + (b.get("svrha") or "")[:35]])


def nalog(b, iznos, qr_slika=""):
    """Popunjena uplatnica (nalog za uplatu, obrazac 1) za štampu; uplatilac je prazan, upisuje se rukom."""
    def polje(oznaka, vrednost="", klasa="", atr=""):
        return ('<div class="nalog-polje %s"><span class="nalog-oznaka">%s</span><span class="nalog-vrednost"%s>%s</span></div>'
                % (klasa, oznaka, atr, vrednost))
    primalac = esc(b.get("primalac")) + ("<br>" + esc(b["adresa"]) if b.get("adresa") else "")
    levo = (polje("uplatilac", "", "nalog-visoko") + polje("svrha uplate", esc(b.get("svrha")), "nalog-srednje")
            + polje("primalac", primalac, "nalog-srednje"))
    red1 = (polje("šifra plaćanja", '<span data-notr>%s</span>' % esc(b.get("sifra")), "nalog-usko")
            + polje("valuta", '<span data-notr>RSD</span>', "nalog-usko")
            + polje("iznos", '=<span data-notr data-uplata-iznos>%s</span>' % iznos))
    desno = ('<div class="nalog-red">%s</div>' % red1
             + polje("račun primaoca", '<span data-notr>%s</span>' % esc(b.get("racun")))
             + '<div class="nalog-red">%s%s</div>' % (polje("broj modela", "", "nalog-usko"), polje("poziv na broj (odobrenje)")))
    dno = "".join('<div class="nalog-potpis"><span></span>%s</div>' % t
                  for t in ("pečat i potpis uplatioca", "mesto i datum prijema", "datum valute"))
    return ('<div class="nalog" data-nalog><p class="nalog-naslov">Nalog za uplatu</p>'
            '<div class="nalog-telo"><div class="nalog-levo">%s</div><div class="nalog-desno">%s</div>'
            '<div class="nalog-qr" data-nalog-qr>%s</div></div>'
            '<div class="nalog-dno">%s</div></div>' % (levo, desno, qr_slika, dno))


def uplata(b):
    """Podaci za uplatu, IPS QR kod i (za donacije) popunjena uplatnica za izabrani iznos.
    „qr_po_iznosu“: izbor iznosa ([data-iznosi]) menja QR kod; za „drugi iznos“ site.js pravi kod u pregledaču."""
    po_iznosu = b.get("qr_po_iznosu")
    pocetni = next((q.get("iznos") for q in b.get("qr", []) if not q.get("skriven")), None) or b.get("iznos") or ""
    iznos = '<span data-notr data-uplata-iznos>%s</span> RSD' % _iznos_lepo(pocetni) if po_iznosu else b.get("iznos")
    redovi = [("Primalac", esc(b.get("primalac")) + ("<br><span class=\"uplata-adresa\">%s</span>" % esc(b["adresa"]) if b.get("adresa") else "")),
              ("Račun", '<span data-notr>%s</span> <button type="button" class="kopiraj" data-kopiraj="%s" data-gotovo="Kopirano">Kopiraj</button>'
               % (b["racun"], b["racun"]) if b.get("racun") else ""),
              ("Iznos", iznos), ("Šifra plaćanja", b.get("sifra")), ("Svrha uplate", b.get("svrha"))]
    dl = "".join("<dt>%s</dt><dd>%s</dd>" % (k, v) for k, v in redovi if v)
    slike = "".join('<img src="%s" width="200" height="200" alt="%s" loading="lazy"%s%s>'
                    % (q["slika"], esc(q.get("alt")), _atr("data-iznos", q.get("iznos")), " hidden" if q.get("skriven") else "")
                    for q in b.get("qr", []))
    sacuvaj = ""
    if po_iznosu and pocetni:
        prva = next(q["slika"] for q in b["qr"] if q.get("iznos") == pocetni)
        sacuvaj = ('<a class="dugme dugme-mali dugme-obrub ips-sacuvaj" data-qr-sacuvaj href="%s" download="ors-donacija-%s.svg">Sačuvajte QR kod</a>'
                   % (prva, pocetni))
    qr = ('<figure class="ips-qr"%s>%s<div class="ips-qr-dinamicki" data-qr-dinamicki hidden></div><figcaption>%s</figcaption>%s</figure>'
          % (' data-qr-donacija data-ips="%s"' % esc(ips_podaci(b)).replace("\r\n", "&#10;") if po_iznosu else "",
             slike, b.get("qr_opis") or "", sacuvaj)) if slike else ""
    out = '<div class="%s"%s><dl>%s</dl>%s</div>' % (_klase("uplatnica", "uplata-sa-qr" if qr else ""),
                                                   " data-uplata" if po_iznosu else "", dl, qr)
    if po_iznosu:
        out += '<p class="vidljivo-samo-citacu" role="status" aria-live="polite" data-uplata-najava></p>'
    if b.get("nalog"):
        q0 = next((q for q in b.get("qr", []) if not q.get("skriven")), None)
        qr_nalog = '<img src="%s" width="120" height="120" alt="%s">' % (q0["slika"], esc(q0.get("alt"))) if q0 else ""
        out += ('<details class="pitanje nalog-omot"><summary>Popunjena uplatnica za štampu</summary>'
                '<p class="tekst-prigusen">Uplatnicu odštampajte ili sačuvajte kao PDF i ponesite u banku ili poštu. '
                'Ako tamo ne primaju odštampanu uplatnicu, prepišite podatke na njihov obrazac. Polje „uplatilac“ popunite sami.</p>%s'
                '<p><button type="button" class="dugme dugme-mali dugme-rezeda" data-stampaj-nalog>Odštampajte uplatnicu</button></p></details>'
                % nalog(b, _iznos_lepo(pocetni if po_iznosu else b.get("iznos")), qr_nalog))
    return out


def tekstovi_teme(b):
    return "{{TEMA:%s:%s}}" % (b["tema"], b.get("broj") or 5)


def osobe(b):
    """Kartice helpera i kontakt osoba (stranica Podrška)."""
    out = []
    for o in b.get("stavke", []):
        delovi = ['<span class="osoba-grad">%s</span>' % o.get("grad", ""), "<h3>%s</h3>" % o["ime"]]
        if o.get("mesto"):
            delovi.append('<p class="osoba-mesto">%s</p>' % o["mesto"])
        if o.get("termin"):
            delovi.append('<span class="termin">%s</span>' % o["termin"])
        if o.get("napomena"):
            delovi.append('<p class="osoba-napomena">%s</p>' % o["napomena"])
        kontakt = []
        if o.get("telefon"):
            kontakt.append('<a class="dugme dugme-mali dugme-rezeda" href="%s"><span>Pozovite</span> <span data-notr>%s</span></a>' % (tel_link(o["telefon"]), o["telefon"]))
        if o.get("mejl"):
            kontakt.append('<a class="dugme dugme-mali dugme-obrub" href="mailto:%s">Pišite</a>' % o["mejl"])
        if o.get("link"):
            kontakt.append('<a class="osoba-link" href="%s">%s</a>' % (o["link"], o.get("link_tekst") or o["link"]))
        delovi.append('<div class="osoba-kontakt">%s</div>' % "".join(kontakt))
        out.append('<article class="osoba"><div class="osoba-foto %s" role="img" aria-label="Mesto za fotografiju"><span class="inicijali" aria-hidden="true">%s</span>'
                   '<span class="foto-napomena">Fotografija uskoro</span></div><div class="osoba-telo">%s</div></article>'
                   % (o.get("boja") or "roze", o.get("inicijali") or "".join(w[0] for w in o["ime"].split()[:2]), "".join(delovi)))
    return '<div class="osobe">%s</div>' % "".join(out)


def kontakti(b):
    """Kartice kontakata i podružnica (stranica Kontakt); „grad“ povezuje karticu sa izborom grada i mapom."""
    out = []
    for k in b.get("stavke", []):
        delovi = ["<h3>%s</h3>" % k["naslov"]]
        if k.get("opis"):
            delovi.append('<p class="uloga">%s</p>' % k["opis"])
        if k.get("termin"):
            delovi.append('<span class="termin">%s</span>' % k["termin"])
        if k.get("napomena"):
            delovi.append('<p class="uloga">%s</p>' % k["napomena"])
        if k.get("telefon"):
            delovi.append('<a class="tel" href="%s" data-notr>%s</a>' % (tel_link(k["telefon"]), k["telefon"]))
        if k.get("mejl"):
            delovi.append('<a class="mejl" href="mailto:%s">%s</a>' % (k["mejl"], k["mejl"]))
        if k.get("dodatno"):
            delovi.append('<p class="uloga">%s</p>' % k["dodatno"])
        grad = ' id="grad-%s" data-grad="%s"' % (k["grad"], k["grad"]) if k.get("grad") else ""
        out.append('<div class="kontakt-kartica"%s>%s</div>' % (grad, "".join(delovi)))
    return '<div class="mreza mreza-3">%s</div>' % "".join(out)


def prica(b, obrnuto=False):
    """Jedna sekcija priče: slika levo ili desno, kratak tekst i providno dugme „Saznajte više →“ ka podstranici.
    Sekcije se same smenjuju levo/desno (raspored „prica“); u svakoj je jedna ideja."""
    sid = b.get("id") or ""
    if b.get("slika_kod"):
        slika = b["slika_kod"].strip()
    elif b.get("slika"):
        srcset = _atr("srcset", b.get("srcset"))
        slika = '<img src="%s"%s sizes="(min-width: 1280px) 600px, (min-width: 768px) 50vw, 100vw" alt="%s" width="%s" height="%s" loading="lazy" decoding="async">' % (
            slika_src(b["slika"]), srcset, esc(b.get("alt")), b.get("sirina") or 1200, b.get("visina") or 800)
    else:
        slika = ""
    izvor = '<p class="prica-izvor">%s</p>' % b["izvor"] if b.get("izvor") else ""
    korak = '<p class="prica-korak">%s</p>' % b["korak"] if b.get("korak") else ""
    vise = ""
    if b.get("link"):
        vise = ('<p class="prica-vise"><a class="dugme dugme-providno" href="%s">%s<span class="vidljivo-samo-citacu">: %s</span> <span aria-hidden="true">→</span></a></p>'
                % (b["link"], b.get("link_tekst") or "Saznajte više", re.sub(r"<[^>]+>", "", b["naslov"])))
    return ('<section class="%s"%s>\n  <div class="%s">%s%s</div>\n  <div class="prica-tekst tekst">%s<h2%s>%s</h2>%s%s</div>\n</section>'
            % (_klase("prica-red", "prica-red-obrnuto" if obrnuto else "", "prica-red-bez-slike" if not slika else ""),
               _atr("aria-labelledby", sid), _klase("prica-slika", "prica-slika-cela" if b.get("slika_cela") else ""), slika, izvor, korak, _atr("id", sid), b["naslov"], (b.get("tekst") or "").strip(), vise))


def veze(b):
    """Kartice-veze (cela kartica je link): „I još“ na kraju priče ili „Ostale teme“ na podstranici."""
    stavke = "".join('<li><a class="%s" href="%s"><span class="kartica-veza-naslov">%s</span>%s</a></li>'
                     % (_klase("kartica-veza", "kartica-veza-rezeda" if s.get("rezeda") else ""), s["link"], s["naslov"],
                        '<span class="kartica-veza-opis">%s</span>' % s["opis"] if s.get("opis") else "") for s in b.get("stavke", []))
    sid = b.get("id") or ""
    naslov = "<h2%s>%s</h2>" % (_atr("id", sid), b["naslov"]) if b.get("naslov") else ""
    return '<section class="prica-veze"%s>%s<ul class="kartice-veza">%s</ul></section>' % (_atr("aria-labelledby", sid if naslov else ""), naslov, stavke)


def _broj(v):
    """„1.250.000“, „42,5“, „40 %“ -> broj; prazno ili tekst -> None."""
    t = re.sub(r"[^\d,.-]", "", str(v or "")).replace(".", "").replace(",", ".")
    try:
        return float(t) if t else None
    except ValueError:
        return None


def video(b):
    """YouTube video: plejer se učitava tek na klik (fasada iz yt_plejeri u build.py), a natpis je ispod snimka."""
    m = re.search(r"(?:v=|youtu\.be/|embed/|shorts/|live/|^)([\w-]{11})(?![\w-])", (b.get("youtube") or "").strip())
    if not m:
        return ""
    v = m.group(1)
    return ('<figure class="video-blok"><div class="yt-plejer"><a class="yt-fasada" data-yt="%s" href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener">'
            '<span class="yt-dugme" aria-hidden="true"></span><span class="yt-tekst">Pustite video</span><span class="vidljivo-samo-citacu">–</span><span class="vidljivo-samo-citacu">%s</span>'
            '<span class="yt-izvor" aria-hidden="true" data-notr>YouTube</span></a></div><figcaption>%s</figcaption></figure>' % (v, v, b["naslov"], b["naslov"]))


def raspodela(b):
    """Odakle dolazi novac / na šta se troši (stranica „Kako se troši novac“).
    Iznose upisuje udruženje u CMS-u; dok su prazni, stavke stoje bez brojeva uz napomenu da se podaci pripremaju.
    Trake su samo ukras (aria-hidden): broj i naziv su u tekstu, pa ih čitač ekrana pročita."""
    stavke = b.get("stavke", [])
    brojevi = [_broj(s.get("vrednost")) for s in stavke]
    ima = any(x for x in brojevi)
    ukupno = sum(x for x in brojevi if x) or 1
    jedinica = b.get("jedinica") or "%"
    redovi = []
    for s, x in zip(stavke, brojevi):
        if x:
            udeo = x if jedinica == "%" else 100 * x / ukupno
            vrednost = '<span class="raspodela-vrednost" data-notr>%s</span>' % esc(s["vrednost"] + ("" if jedinica == "%" and "%" in s["vrednost"] else " " + jedinica)).strip()
            traka = '<span class="raspodela-traka" aria-hidden="true"><span style="width:%.1f%%"></span></span>' % max(1, min(100, udeo))
        else:
            vrednost = '<span class="raspodela-vrednost raspodela-uskoro">%s</span>' % ("uskoro" if not ima else "—")
            traka = ""
        opis = '<p class="raspodela-opis">%s</p>' % s["opis"] if s.get("opis") else ""
        redovi.append('<li class="raspodela-stavka"><div class="raspodela-red"><span class="raspodela-naziv">%s</span>%s</div>%s%s</li>'
                      % (s["naziv"], vrednost, traka, opis))
    vrh = ""
    if b.get("godina") or b.get("izvor"):
        vrh = '<p class="raspodela-izvor tekst-mali tekst-prigusen">%s</p>' % " · ".join(
            x for x in ((("Podaci za %s. godinu" % esc(b["godina"])) if b.get("godina") else ""), b.get("izvor") or "") if x)
    prazno = ""
    if not ima:
        prazno = ('<div class="prazno prazno-okvir raspodela-prazno"><p class="prazno-naslov">%s</p><p>%s</p></div>'
                  % (b.get("prazno_naslov") or "Brojke se pripremaju",
                     b.get("prazno_tekst") or "Udruženje će ovde objaviti iznose čim usvoji finansijski izveštaj."))
    return '<div class="%s">%s<ul class="raspodela-lista">%s</ul>%s</div>' % (
        _klase("raspodela", "raspodela-bez-brojeva" if not ima else ""), vrh, "".join(redovi), prazno)


def paketi(b):
    """Paketi saradnje (stranica Za kompanije i partnere): kartice sa nazivom, kome je namenjen paket,
    šta partner podržava i šta dobija. Dugme vodi na upit ispod i (uz JavaScript) bira paket u obrascu: N-ti paket je N-ta mogućnost
    prvog padajućeg spiska u obrascu (redosled paketa i mogućnosti mora biti isti; tekst se prevodi, pa ne poredimo tekst)."""
    out = []
    for n, s in enumerate(b.get("stavke", []), 1):
        dobija = [x.strip() for x in (s.get("dobijate") or "").split("\n") if x.strip()]
        lista = ('<p class="paket-podnaslov">%s</p><ul class="paket-lista">%s</ul>' % (b.get("dobijate_naslov") or "Šta dobijate",
                 "".join("<li>%s</li>" % x for x in dobija))) if dobija else ""
        za = '<p class="paket-za">%s</p>' % s["za_koga"] if s.get("za_koga") else ""
        dugme = ('<p class="paket-dugme"><a class="dugme dugme-%s dugme-mali" href="%s" data-izaberi="%d">%s<span class="vidljivo-samo-citacu">: %s</span></a></p>'
                 % ("roze" if s.get("istaknut") else "obrub", b.get("link") or "#upit", n,
                    b.get("dugme_tekst") or "Pitajte za ovaj paket", re.sub(r"<[^>]+>", "", s["naziv"])))
        out.append('<li class="%s"><h3>%s</h3>%s%s%s%s</li>' % (_klase("paket", "paket-istaknut" if s.get("istaknut") else ""),
                   s["naziv"], za, (s.get("tekst") or "").strip(), lista, dugme))
    return '<ul class="paketi">%s</ul>' % "".join(out)


# Obrazac iz CMS-a (prijava za volontere, upit kompanije, prijava na događaj…). Polja se biraju u CMS-u;
# site.js proverava polja i šalje ih u CMS udruženja (ors-obrasci/prijava, „Prijave sa sajta“). Svi tekstovi
# poruka su ovde u HTML-u (skriveni dok ne zatrebaju), pa ih build prevodi na ćirilicu i engleski.
TIPOVI_POLJA = {"tekst": "text", "eposta": "email", "telefon": "tel", "broj": "number"}
AUTOMATSKO = {"eposta": "email", "telefon": "tel"}
# WebMCP (vidi build.py): obrazac je za AI agenta u pregledaču alat sa imenom i opisom; bez toolautosubmit, osoba šalje sama
WEBMCP_OBRASCI = {
    "dogadjaj": ("register_for_event", "Register for an ORS event (lecture, exercise, meeting). The person must review and submit."),
    "volonter": ("apply_as_volunteer", "Apply to volunteer with ORS. The person must review and submit."),
    "partner": ("partner_inquiry", "Send a partnership or sponsorship inquiry to ORS on behalf of a company. The person must review and submit."),
}


def _opcije(t):
    return [x.strip() for x in re.split(r"\n|;", t or "") if x.strip()]


def obrazac(b):
    p = re.sub(r"[^a-z0-9-]", "", (b.get("id") or "obrazac").lower()) or "obrazac"
    vrsta = b.get("vrsta") or "kontakt"
    mejl = b.get("mejl") or "udruzenje@ors.rs"
    naslov_mejla = re.sub(r"<[^>]+>", "", b.get("naslov") or "Poruka sa sajta")
    redovi, greske_kontakt = [], ""
    for i, f in enumerate(b.get("polja", [])):
        tip = f.get("tip") or "tekst"
        fid = "%s-%d" % (p, i + 1)
        oznaka = f["oznaka"]
        obavezno = bool(f.get("obavezno"))
        zvezda = ' <span aria-hidden="true">*</span>' if obavezno else ""
        pomoc = '<p class="pomoc" id="%s-p">%s</p>' % (fid, f["pomoc"]) if f.get("pomoc") else ""
        gr_tekst = f.get("greska") or ("Izaberite bar jednu mogućnost." if tip == "vise" else
                                       "Izaberite događaj." if tip == "dogadjaj" else
                                       "Adresa e-pošte nije ispravna." if tip == "eposta" and not obavezno else
                                       "Popunite polje „%s“." % re.sub(r"<[^>]+>", "", oznaka))
        ima_gresku = obavezno or tip == "eposta"   # neobavezno polje ne može biti pogrešno (osim adrese e-pošte)
        greska = '<p class="greska" id="%s-g" hidden>%s</p>' % (fid, gr_tekst) if ima_gresku else ""
        opis = " ".join(x for x in ((fid + "-p") if pomoc else "", (fid + "-g") if ima_gresku else "") if x)
        if tip in ("eposta", "telefon") and b.get("eposta_ili_telefon"):
            opis += " %s-kontakt-g" % p
        zajedno = ' data-polje-ime="%s"%s' % (esc(re.sub(r"<[^>]+>", "", oznaka)), " data-obavezno" if obavezno else "")
        if tip == "vise":
            kucice = "".join('<li><input type="checkbox" id="%s-%d" name="%s" value="%s"><label for="%s-%d">%s</label></li>'
                             % (fid, j, fid, esc(o), fid, j, o) for j, o in enumerate(_opcije(f.get("opcije")), 1))
            # toolparamdescription na fieldset-u: WebMCP opis cele grupe kućica (Chrome ga čita odatle, ne sa legend)
            redovi.append('<fieldset class="polje-red polje-grupa" data-polje="vise" toolparamdescription="%s"%s%s><legend>%s%s</legend>%s<ul class="polje-izbori">%s</ul>%s</fieldset>'
                          % (esc(re.sub(r"<[^>]+>", "", oznaka)), zajedno, _atr("aria-describedby", opis.strip()), oznaka, zvezda, pomoc, kucice, greska))
            continue
        atr = ' id="%s" name="%s"%s%s' % (fid, fid, _atr("aria-describedby", opis.strip()), " required" if obavezno else "")
        if f.get("autocomplete") or tip in AUTOMATSKO:
            atr += ' autocomplete="%s"' % (f.get("autocomplete") or AUTOMATSKO[tip])
        if tip == "tekst-dugi":
            polje = '<textarea class="polje"%s rows="4" maxlength="3000"></textarea>' % atr
        elif tip == "izbor":
            polje = '<select class="polje"%s><option value="">Izaberite</option>%s</select>' % (
                atr, "".join('<option>%s</option>' % o for o in _opcije(f.get("opcije"))))
        elif tip == "dogadjaj":
            polje = '<select class="polje"%s data-dogadjaj-izbor><option value="">Izaberite događaj</option>{{DOGADJAJI:IZBOR}}</select>' % atr
        else:
            dodatno = ' inputmode="tel"' if tip == "telefon" else ' min="1" max="20" inputmode="numeric"' if tip == "broj" else ' maxlength="300"'
            polje = '<input class="polje" type="%s"%s%s>' % (TIPOVI_POLJA.get(tip, "text"), atr, dodatno)
        mesta = ('<p class="obrazac-mesta pomoc" data-mesta hidden>Slobodnih mesta: <strong data-mesta-broj>0</strong></p>'
                 '<p class="greska" data-popunjeno hidden>Mesta za ovaj događaj su popunjena.</p>'
                 '<p class="pomoc" data-nema-dogadjaja hidden>Trenutno nijedan događaj ne prima prijave preko sajta. Pogledajte <a href="dogadjaji.html">kalendar događaja</a>.</p>') if tip == "dogadjaj" else ""
        redovi.append('<div class="polje-red" data-polje="%s"%s><label for="%s">%s%s</label>%s%s%s%s</div>'
                      % (tip, zajedno, fid, oznaka, zvezda, pomoc, polje, mesta, greska))
    if b.get("eposta_ili_telefon"):
        greske_kontakt = '<p class="greska" id="%s-kontakt-g" data-kontakt-greska hidden>Upišite e-poštu ili telefon, da bismo mogli da vam se javimo.</p>' % p
    saglasnost = ""
    if b.get("saglasnost"):
        saglasnost = ('<div class="polje-red polje-potvrda" data-polje="saglasnost" data-polje-ime="Saglasnost" data-obavezno><input type="checkbox" id="%s-saglasnost" name="saglasnost" value="da" required aria-describedby="%s-saglasnost-g">'
                      '<label for="%s-saglasnost">%s <span aria-hidden="true">*</span></label>'
                      '<p class="greska" id="%s-saglasnost-g" hidden>Za slanje je potrebna vaša saglasnost.</p></div>' % (p, p, p, b["saglasnost"].strip(), p))
    naslov_html = '<h2 id="%s">%s</h2>' % (p, b["naslov"]) if b.get("naslov") else ""
    alat_ime, alat_opis = WEBMCP_OBRASCI.get(vrsta, ("contact_ors", "Send a message to ORS through the form \u201e%s\u201c. The person must review and submit." % naslov_mejla))
    alat = ' toolname="%s" tooldescription="%s"' % (alat_ime, esc(alat_opis))
    uvod = (b.get("uvod") or "").strip()
    uspeh = (b.get("uspeh") or "<p><strong>Poslato.</strong> Hvala! Javićemo vam se uskoro.</p>").strip()
    return ('<div class="obrazac-blok" data-obrazac-blok>%s%s'
            '<form class="obrazac" id="%s-forma" action="mailto:%s?subject=%s" method="post" enctype="text/plain" novalidate data-obrazac="%s" data-mejl="%s" data-naslov-mejla="%s"%s>'
            '<div class="greske-sazetak" tabindex="-1" data-greske hidden><h3>Obrazac još nije spreman</h3><p>Ispravite sledeća polja:</p><ul></ul></div>'
            '%s%s%s<div class="obrazac-zamka" aria-hidden="true"><label for="%s-web">Ne popunjavajte</label><input id="%s-web" name="_web" tabindex="-1" autocomplete="off" toolparamdescription="Spam trap. Always leave empty."></div>'
            '<div class="turnstile-mesto" data-turnstile-mesto></div>'
            '<p class="greska" data-zatvoreno hidden>Prijave za ovaj događaj su zatvorene.</p>'
            '<p><button type="submit" class="dugme dugme-roze">%s</button></p>'
            '<div class="obrazac-status" role="status" data-mejl-status hidden><p><strong>Poruka je pripremljena.</strong> Ako se program za e-poštu nije otvorio, kopirajte tekst ispod i pošaljite ga na <a href="mailto:%s">%s</a>.</p>'
            '<textarea class="polje" readonly aria-label="Tekst poruke" data-prijava-tekst rows="8"></textarea>'
            '<p><button type="button" class="dugme dugme-obrub dugme-mali" data-prijava-kopiraj data-gotovo="Kopirano">Kopiraj tekst</button></p></div>'
            '</form><div class="obrazac-status obrazac-uspeh" role="status" tabindex="-1" data-uspeh hidden>%s</div></div>'
            % (naslov_html, uvod, p, mejl, esc(naslov_mejla).replace(" ", "%20"), esc(vrsta), esc(mejl), esc(naslov_mejla),
               (' aria-labelledby="%s"' % p if naslov_html else "") + alat, "".join(redovi), greske_kontakt, saglasnost, p, p,
               b.get("dugme") or "Pošaljite", mejl, mejl, uspeh))


def html_blok(b):
    return (b.get("kod") or "").strip()


BLOKOVI = {"naslov": naslov, "tekst": tekst, "ukratko": ukratko, "napomena": napomena, "citat": citat,
           "koraci": koraci, "kartice": kartice, "kartice_sa_slikom": kartice_sa_slikom, "brojke": brojke,
           "ljudi": ljudi, "fajlovi": fajlovi, "portret": portret, "partneri": partneri, "donatori": donatori,
           "uplata": uplata, "tekstovi_teme": tekstovi_teme, "osobe": osobe, "kontakti": kontakti, "html": html_blok,
           "prica": prica, "veze": veze, "video": video, "raspodela": raspodela,
           "paketi": paketi, "obrazac": obrazac}


def sadrzaj_stranice(b, blokovi):
    stavke = ['<li><a href="#%s">%s</a></li>' % (x["id"], x["u_sadrzaju"])
              for x in blokovi if x.get("_block") == "naslov" and x.get("id") and x.get("u_sadrzaju")]
    stavke += ['<li><a href="%s">%s</a></li>' % (s["link"], s["tekst"]) for s in b.get("dodatno", [])]
    return ('<div class="okvir">\n      <h2>%s</h2>\n      <ul class="sadrzaj-stranice">\n        %s\n      </ul>\n    </div>'
            % (b.get("naslov") or "Na ovoj stranici", "\n        ".join(stavke)))


def okvir(b):
    delovi = ["<h2>%s</h2>" % b["naslov"]]
    if b.get("tekst"):
        delovi.append(b["tekst"].strip())
    if b.get("telefon"):
        delovi.append('<a class="tel" href="%s" data-notr>%s</a>' % (tel_link(b["telefon"]), b["telefon"]))
    if b.get("mejl"):
        delovi.append('<a class="mejl" href="mailto:%s">%s</a>' % (b["mejl"], b["mejl"]))
    if b.get("dugme_tekst"):
        delovi.append('<a class="dugme dugme-%s dugme-mali" href="%s">%s</a>' % (b.get("dugme_boja") or "roze", b.get("dugme_link") or "", b["dugme_tekst"]))
    boja = b.get("boja") or ""
    # bez razmaka između delova: build.py prepoznaje okvir „… u PDF-u“ i dodaje mu naslovnu stranu
    return '<div class="%s">%s</div>' % (_klase("okvir", "okvir-" + boja if boja and boja != "obican" else ""), "".join(delovi))


def poziv(b):
    """Okvir iz „bocno“ na stranici-priči: traka preko cele širine, tekst levo, dugme/kontakt desno (components/cta-banner.css)."""
    tekst = ["<h2>%s</h2>" % b["naslov"]]
    if b.get("tekst"):
        tekst.append(b["tekst"].strip())
    akcije = []
    if b.get("telefon"):
        akcije.append('<a class="tel" href="%s" data-notr>%s</a>' % (tel_link(b["telefon"]), b["telefon"]))
    if b.get("mejl"):
        akcije.append('<a class="mejl" href="mailto:%s">%s</a>' % (b["mejl"], b["mejl"]))
    if b.get("dugme_tekst"):
        akcije.append('<a class="dugme dugme-%s" href="%s">%s</a>' % (b.get("dugme_boja") or "roze", b.get("dugme_link") or "", b["dugme_tekst"]))
    boja = b.get("boja") or ""
    return '<div class="%s"><div class="poziv-tekst">%s</div>%s</div>' % (
        _klase("poziv", "poziv-" + boja if boja and boja != "obican" else ""), "".join(tekst),
        '<div class="poziv-akcije">%s</div>' % "".join(akcije) if akcije else "")


def telo_stranice(d):
    blokovi = d.get("blokovi", [])
    glavno = "\n    ".join(x for x in (BLOKOVI[b["_block"]](b) for b in blokovi) if x)
    if d.get("raspored") == "sekcije":   # početna: sekcije jedna ispod druge, bez okvira stranice
        return "\n".join(glavno.split("\n    "))
    if d.get("raspored") == "prica":
        return telo_price(d, blokovi)
    if d.get("raspored") == "ceo":
        return '<div class="wrap" style="padding-top:36px;padding-bottom:64px">\n  %s\n</div>' % glavno.replace("\n    ", "\n  ")
    bocno = []
    for b in d.get("bocno", []):
        vrsta = b.get("_block")
        bocno.append(sadrzaj_stranice(b, blokovi) if vrsta == "sadrzaj" else html_blok(b) if vrsta == "html" else okvir(b))
    article = '<article class="tekst%s"%s>' % (" " + d["klasa"] if d.get("klasa") else "", ' style="max-width:none"' if d.get("siroko") else "")
    aside = ('\n  <aside class="bocno%s">\n    %s\n  </aside>' % (" sidebar" if d.get("bocno_sidebar") else "", "\n    ".join(bocno))) if bocno else ""
    return ('<div class="wrap sadrzaj-raspored">\n  %s\n    %s\n  </article>%s\n</div>' % (article, glavno, aside))


def telo_price(d, blokovi):
    """Pregledna stranica kao priča (Podrška, Članstvo, Donacije): sekcije sa slikom idu preko cele širine
    i smenjuju strane, a ostali blokovi (koraci, uplata, obrazac) idu u kolonu za čitanje između njih."""
    delovi, obicni, n = [], [], 0

    def isprazni():
        if obicni:
            delovi.append('<div class="tekst prica-sadrzaj">\n    %s\n  </div>' % "\n    ".join(obicni))
            obicni.clear()
    for b in blokovi:
        vrsta = b["_block"]
        if vrsta == "prica":
            isprazni()
            delovi.append(prica(b, n % 2 == 1))
            n += 1
        elif vrsta == "veze":
            isprazni()
            delovi.append(veze(b))
        else:
            x = BLOKOVI[vrsta](b)
            if x:
                obicni.append(x)
    isprazni()
    okviri = [html_blok(b) if b.get("_block") == "html" else poziv(b) for b in d.get("bocno", []) if b.get("_block") != "sadrzaj"]
    if okviri:
        delovi.append('<div class="prica-okviri">%s</div>' % "".join(okviri))
    return '<div class="wrap prica-strana">\n  %s\n</div>' % "\n  ".join(delovi)


META_POLJA = ("naslov", "tip", "meni", "mrvice", "opis", "uvod", "noindex")


def stranica_iz_blokova(d):
    meta = {k: d[k] for k in META_POLJA if k in d}
    meta.setdefault("meni", "")
    if "mrvice" in meta:
        meta["mrvice"] = [[m["tekst"], m["link"]] for m in meta["mrvice"]]
    return meta, telo_stranice(d)
