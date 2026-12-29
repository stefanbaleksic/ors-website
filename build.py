#!/usr/bin/env python3
"""
ORS — generator statičkog sajta.

Pokretanje:  python3 build.py
Rezultat:    folder dist/  (ćirilica u korenu, latinica u dist/lat/, engleski u dist/en/)

Sadržaj se uređuje u:
  src/stranice/*.html      tekst stranica (latinicom; ćirilica se pravi automatski)
  src/podaci/stranice/*.json stranice iz menija, sastavljene od blokova (CMS; vidi blokovi.py)
  src/podaci/vesti.json    istaknute vesti na početnoj (najviše 9)
  src/podaci/clanci/*.json SVE vesti i članci, jedan fajl po članku (<id>.json; CMS: Članci)
  src/podaci/fajlovi.json  dokumenti za preuzimanje
  src/podaci/dogadjaji.json događaji
  src/podaci/bolesti.json  stranice o bolestima
Nije potreban nijedan dodatni paket, samo Python 3.8+.

  python3 build.py --kompaktno   članci arhive grupisani po godinama (za pregled
                                 prototipa, gde je broj fajlova ograničen)
"""
import json
import difflib, glob, shutil, os, re, shutil, html, sys
from urllib.parse import unquote
from html.parser import HTMLParser
from datetime import date, timedelta
from ilustracije import ILUSTRACIJE
from octicons import OCTICONS
from prevod_en import PrevodilacEn, kljuc
from blokovi import stranica_iz_blokova, prica as blok_prica
from cms_podaci import iz_cms
from css_po_stranici import CssPoStranici, PODELA, reci_iz_skripte, klase_iz_teksta

KOREN = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(KOREN, "src")
DIST = os.path.join(KOREN, "dist")
STATIC = os.path.join(KOREN, "static")

# Adresa na kojoj će sajt biti objavljen (za kanonske linkove i sitemap).
SAJT_URL = "https://www.ors.rs"
# Indeksiranje u pretraživačima (Google, Bing…). Dok sajt nije na adresi SAJT_URL (sada je na probnoj adresi
# workers.dev), mora ostati False: svaka stranica dobija <meta name="robots" content="noindex"> i zaglavlje
# X-Robots-Tag, pa Google ne pamti probnu adresu. Kad sajt pređe na ors.rs, promenite na True (vidi SEO.md).
INDEKSIRANJE = False
# Javna adresa novog sajta: linkovi i slike u biltenu (mejl članovima) moraju biti pune adrese.
# Kad sajt pređe na ors.rs, promenite na "https://www.ors.rs/".
BILTEN_ADRESA = "https://ors-sajt.stefan-b-aleksi.workers.dev/"
# Cloudflare Web Analytics (bez kolačića): token iz Cloudflare kontrolne table > Web Analytics. Prazno = bez merenja.
# Token za sajt ors-sajt.stefan-b-aleksi.workers.dev (napravljen 8.12.2026). Na novom nalogu ga daje
# cloudflare/postavi.mjs; tada ga upisati ovde ili u promenljivu CF_ANALITIKA_TOKEN (vidi cloudflare/SELIDBA.md).
CF_ANALITIKA_TOKEN = "" if os.environ.get("ORS_NACRT") else (os.environ.get("CF_ANALITIKA_TOKEN") or "ebd98936d34f4f02a662b7bdcf03b933")  # probna adresa nacrta se ne meri
# Google Analytics 4 (npr. "G-XXXXXXXXXX"). Učitava se TEK posle pristanka posetioca (Consent Mode v2, podrazumevano "denied").
GA_ID = ""
# Prijava za članstvo stiže u CMS (Prijave sa sajta) umesto da se priprema mejl. Pre uključivanja ispraviti
# pasus o prijavi u Privatnosti (predlog teksta: CMS.md, „Prijave sa sajta“). Prazno = kao do sada (mejl).
OBRASCI_URL = "https://ors-cms.stefanbaleksic.com/api/plugins/ors-obrasci/prijava"   # prijave stižu u CMS (Prijave sa sajta); ako slanje ne uspe, obrazac pripremi mejl
# Cloudflare Turnstile (zaštita obrazaca od robota, bez kolačića i bez slagalica). Site key (javni) iz
# Cloudflare › Turnstile › Add widget; tajni ključ ide SAMO u Worker ors-cms: npx wrangler secret put TURNSTILE_SECRET.
# Prazno = bez Turnstile-a (ostaju skriveno polje i provera vremena).
TURNSTILE_SITEKEY = ""
# Izveštaji o prekršajima bezbednosne politike (CSP) stižu u CMS (Prijave sa sajta › Bezbednost). Prazno = bez izveštaja.
CSP_IZVESTAJI_URL = OBRASCI_URL.split("/api/")[0] + "/api/ors-csp" if OBRASCI_URL else ""
# Traka za pristanak se prikazuje kad postoji GA_ID; True je prikazuje i bez njega (za probni sajt).
PRIKAZI_KOLACICE = True

# Slike: ako postoji static/ors-slike/ (vidi preuzmi-slike.sh), koriste se lokalne kopije.
# U suprotnom slike se učitavaju sa postojećeg sajta ors.rs.
LOKALNE_SLIKE = os.path.isdir(os.path.join(STATIC, "ors-slike"))
# Dokumenti (PDF, Word…): ako postoji static/ors-fajlovi/, koriste se lokalne kopije,
# inače se otvaraju sa adrese SAJT_URL/storage/ (stari sajt).
LOKALNI_FAJLOVI = os.path.isdir(os.path.join(STATIC, "ors-fajlovi"))
KOMPAKTNO = "--kompaktno" in sys.argv

# ---------------------------------------------------------------- transliteracija
DIGRAFI = [("Lj", "Љ"), ("LJ", "Љ"), ("lj", "љ"), ("Nj", "Њ"), ("NJ", "Њ"), ("nj", "њ"),
           ("Dž", "Џ"), ("DŽ", "Џ"), ("dž", "џ")]
SLOVA = dict(zip("abcčćdđefghijklmnoprsštuvzž", "абцчћдђефгхијклмнопрсштувзж"))
SLOVA.update({k.upper(): v.upper() for k, v in SLOVA.items()})
# Reči koje ostaju latinicom (strani nazivi i skraćenice)
ZADRZI = set("""TNF Apple Outlook WorldArthritisDay Arthritis Rheumatism International NAPSer IL JAK ALIMS EULAR PARE AGORA ENFA EPIS Time2Research Google Analytics GA4 Sandoz MSD WCAG AA DXA MTX T2T
Tai Chi Europe Colnatur Aqualab Sani optik doo Beo Lab Konzilijum PDF PPT DOC PPTX JPG Making access happen
Facebook Instagram YouTube Threads Unsplash Stine Enbrel Humira Remicade Simponi Cimzia RoActemra Orencia MabThera Cosentyx Taltz Stelara Benlysta Xeljanz Olumiant Rinvoq Arava Plaquenil Salazopyrin EN Methotrexat Ebewe Metoject Benepali Erelzi Nepexto Amgevita Hyrimoz Imraldi Hulio Idacio Yuflyma Inflectra Remsima Flixabi Zessly Truxima Rixathon Wezenla Pyzchiva Uzpruvo PEG CD20 BLyS BAFF HOBP COPD PML MMR CRP IL-6 IL-17A Stine's PNG Voyager Nunito Lab AbbVie Hemofarm Medicalinea Pharm AstraZeneca EL Pharma Amicus Janssen Novartis""".split())
# Izuzeci gde lj/nj/dž ne čine jedno slovo
IZUZECI = {"nadživ": "наджив", "Nadživ": "Наджив", "injekc": "инјекц", "Injekc": "Инјекц", "konjunkt": "конјункт",
           "podjednak": "подједнак", "Podjednak": "Подједнак", "odžal": "оджал", "nadžnj": "наджњ"}
TOKEN = re.compile(r"(https?://\S+|www\.\S+|[\w.+-]+@[\w-]+\.[\w.]+|[A-Za-zČčĆćŽžŠšĐđ0-9]+)")


def u_cirilicu_rec(w):
    if w in ZADRZI or re.fullmatch(r"[0-9]+", w):
        return w
    if w == "h":  # skraćenica za sat: 8–12 h -> 8–12 ч
        return "ч"
    out, i = "", 0
    while i < len(w):
        hit = False
        for k, v in IZUZECI.items():
            if w.startswith(k, i):
                out += v; i += len(k); hit = True; break
        if hit:
            continue
        two = w[i:i + 2]
        d = next((c for l, c in DIGRAFI if l == two), None)
        if d:
            out += d; i += 2; continue
        out += SLOVA.get(w[i], w[i]); i += 1
    return out


_ENG = None   # reči koje se javljaju samo u engleskim prevodima (iz src/prevodi/en.json), za strane nazive u tekstu


def _engleske_reci():
    global _ENG
    if _ENG is None:
        import collections
        en, sr = collections.Counter(), collections.Counter()
        try:
            with open(os.path.join(SRC, "prevodi", "en.json"), encoding="utf-8") as f:
                parovi = json.load(f)
        except (OSError, ValueError):
            parovi = {}
        rec = re.compile(r"[A-Za-z]+")
        for k, v in parovi.items():
            kw = {w.lower() for w in rec.findall(re.sub(r"<[^>]+>|⟦\d+⟧", " ", k))}
            vw = {w.lower() for w in rec.findall(re.sub(r"<[^>]+>|⟦\d+⟧", " ", v))}
            en.update(vw)
            sr.update(kw - vw)
        _ENG = {w for w, n in en.items() if n >= 3 * max(sr[w], 1) and sr[w] < 3}
    return _ENG


# Strani nazivi od više reči koji ostaju latinicom u celini (ustanove, časopisi, nazivi projekata…).
# Dodajte ovde naziv ako se na ćirilici pojavi iskvaren (npr. „Соутхмеад Хоспитал“).
ZADRZI_FRAZE = """
Southmead Hospital
North Bristol NHS
Lupus Europe
LUPUS EUROPE
Edgar Stene Prize
Stene Prize
EULAR Congress Dinner
EULAR Family Dinner
Opening Plenary
EULAR Patient Research Partners
Patient Research Partner
European Patient Innovation Summit
European League Against Rheumatism
American College of Rheumatology
American College
Arthritis Foundation
Arthritis New South Wales
British Society for Rheumatology
British Society
Juvenile Arthritis Month
Juvenile Arthritis Research
Juvenile Idiopathic Arthritis
Rheumatoid Arthritis
Psoriatic Arthritis
Rheumatic Diseases
Musculoskeletal Diseases
Global Remission Coalition
Stronger Together
Don't Delay, Connect Today
Don’t Delay, Connect Today
Don’t Delay Connect Today
Association Remisija
Swedish Reumatism Association
Paediatric Rheumatology European Society
Spondyloarthritis Research Consortium
National Psoriasis Foundation
Patient Focused Medicines Development
Karen Van Rassel Leadership Award
Innovation Cluster Bulgaria
Pan American Network
Simplified Disease Activity Index
Dougados Functional Index
Visual Analogue Scale
Body Mass Index
Low Back Pain
Ann Rheum Dis
Arthritis Care Res
Arthritis Res Ther
Best Pract Res Clin Rheumatol
Clin Rheumatol
Curr Opin Rheumatol
Curr Rheumatol Rep
Curr Rheumatol Rev
Rheum Dis Clin North Am
Rheumatol Int
Semin Arthritis Rheum
Semin Arth Rheum
Lupus Sci Med
Joint Bone Spine
Expert Rev Clin Immunol
Evid Based Complement Altern Med
Res Nurs Health
NICE Clin Guidel
Clin Med
Bone Res
Neurol Clin
Pain Res
Nursing Standard
StatPearls Publishing
Published Online First
Karen Schreiber
Elena Nikiphorou
Simon Stones
Osman Shabir
Sophie Staniszewska
Lauren Scholl
Michael Putman
Michael Galea
Diederik De Cock
Christina Opava
Bastian Hauck
Raquel Peck
Hilde Koning
Stephan Maier
Joseph Weizenbaum
Jennifer Logan
Prof Dirk Elewaut
Marco Matucci-Cerinic
Merck Sharp & Dohme
Microsoft Teams
MS Teams
Google Calendar
Google Fit
Samsung Health
Apple Health
Cloudflare Turnstile
GitHub Primer
SharePoint
Meeting ID
Media Report
Social Media
Public Relations
Chief Executive Officer
Treasure Island
The Psoriatic Arthritis Club
The Future In Your Hands
Remission Is More Than
The Introduction of Biosimilars
""".strip().splitlines()
_FRAZE = re.compile("|".join(r"(?<![\w])" + re.escape(f) + r"(?![\w])" for f in sorted(set(ZADRZI_FRAZE), key=len, reverse=True)))
# Rečenica na engleskom (npr. preneto pismo ili poziv) ostaje cela latinicom: prepoznaje se po engleskim
# službenim rečima kojih u srpskom nema.
ENG_SLUZBENE = set("""the and of is are was were we you your our with for that this from which have has had will would
been be it its these those their they there here an at by not can could should about into than who what""".split())
SRP_SLUZBENE = set("""je i u na za od sa se da su koji koja koje kao ili iz do po će kako ali bio bila bilo biti nije ovo
ove ovaj tome sve više gde kada kod ga mu ih smo ste sam pa te ni već još samo""".split())
ENG_SKUP = re.compile(r"th|ph|ck|ee|oo|[wxyq]", re.I)   # slovni sklopovi kojih u srpskoj latinici nema
RECENICA = re.compile(r"[^.!?;:\n]+[.!?;:]*")
STRANO_SLOVO = re.compile(r"[wxyqWXYQ]")
SAMO_ASCII = re.compile(r"[A-Za-z0-9]+")


def u_cirilicu(t):
    """Latinica -> ćirilica. Strane reči ostaju latinicom: rečenice na engleskom, nazivi iz ZADRZI_FRAZE, reč sa slovima w, x, y, q
    (npr. Webinar, AxSpA) i engleske reči koje stoje uz njih (npr. „Pregnancy and Family Planning“)."""
    delovi = list(TOKEN.finditer(t))
    zadrzi = set()
    eng = _engleske_reci()
    for r in RECENICA.finditer(t):
        reci = re.findall(r"[A-Za-zČčĆćŽžŠšĐđ]+", r.group(0))
        sluz = sum(w.lower() in ENG_SLUZBENE for w in reci)
        nase = sum(bool(re.search("[ČčĆćŽžŠšĐđ]", w)) for w in reci)
        # srpski tragovi: službene reči i reči sa srpskim nastavkom koje nisu poznate engleske reči
        srp = sum(w.lower() in SRP_SLUZBENE or (len(w) > 3 and w[-1] in "aeiou" and w.lower() not in eng
                                              and w.lower() not in ENG_SLUZBENE and not ENG_SKUP.search(w)) for w in reci)
        if sluz >= 2 and sluz >= 0.15 * len(reci) and sluz > srp and nase <= 0.1 * len(reci):
            zadrzi.update(i for i, m in enumerate(delovi) if m.start() >= r.start() and m.end() <= r.end())
    for f in _FRAZE.finditer(t):
        zadrzi.update(i for i, m in enumerate(delovi) if m.start() >= f.start() and m.end() <= f.end())
    for i, m in enumerate(delovi):
        s = m.group(0)
        if SAMO_ASCII.fullmatch(s) and STRANO_SLOVO.search(s):
            zadrzi.add(i)
    if zadrzi:
        eng = _engleske_reci()
        def susedni(i, j):   # dve reči odvojene samo razmakom, crticom, dvotačkom ili &
            return re.fullmatch(r"[  ]*[-–:&,]?[  ]*", t[delovi[i].end():delovi[j].start()]) is not None
        promena = True
        while promena:
            promena = False
            for i, m in enumerate(delovi):
                s = m.group(0)
                if i in zadrzi or not SAMO_ASCII.fullmatch(s) or s.isdigit() or s.lower() not in eng:
                    continue
                if (i - 1 in zadrzi and susedni(i - 1, i)) or (i + 1 in zadrzi and susedni(i, i + 1)):
                    zadrzi.add(i); promena = True
    for i, m in enumerate(delovi):   # engleski nastavak posle apostrofa: Schreiber's, can't
        if i - 1 in zadrzi and m.group(0) in ("s", "t", "ll", "re", "ve", "d") and t[delovi[i - 1].end():m.start()] in ("'", "’"):
            zadrzi.add(i)
    out, poz = [], 0
    for i, m in enumerate(delovi):
        out.append(t[poz:m.start()])
        s = m.group(0)
        out.append(s if (i in zadrzi or s.startswith(("http", "www.")) or "@" in s) else u_cirilicu_rec(s))
        poz = m.end()
    out.append(t[poz:])
    return "".join(out)


class Prevodilac(HTMLParser):
    """Prevodi tekst HTML dokumenta u ćirilicu, ne dirajući kod, linkove i elemente sa data-notr."""
    ATR = {"alt", "title", "aria-label", "placeholder", "data-gotovo", "data-label"}
    PRAZNI = {"img", "br", "hr", "meta", "link", "input", "source", "area", "base", "col", "wbr", "path", "circle", "rect"}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.out, self.stop_tag, self.stop_dub, self.u_kodu = [], None, 0, 0

    def _tag(self, tag, attrs, zatvoren=False):
        notr = self.stop_tag is not None or any(a == "data-notr" for a, _ in attrs)
        delovi = []
        meta_opis = tag == "meta" and any(a in ("name", "property") and v in ("description", "og:description", "og:title") for a, v in attrs)
        for a, v in attrs:
            if v is None:
                delovi.append(a); continue
            if not notr and (a in self.ATR or (meta_opis and a == "content")):
                v = u_cirilicu(html.unescape(v))
            delovi.append('%s="%s"' % (a, html.escape(v, quote=True)))
        return "<%s%s%s>" % (tag, (" " + " ".join(delovi)) if delovi else "", " /" if zatvoren else "")

    def handle_starttag(self, tag, attrs):
        self.out.append(self._tag(tag, attrs))
        if tag in ("script", "style"):
            self.u_kodu += 1
        if self.stop_tag is not None:
            if tag == self.stop_tag:
                self.stop_dub += 1
        elif any(a == "data-notr" for a, _ in attrs) and tag not in self.PRAZNI:
            self.stop_tag, self.stop_dub = tag, 1

    def handle_startendtag(self, tag, attrs):
        self.out.append(self._tag(tag, attrs, True))

    def handle_endtag(self, tag):
        self.out.append("</%s>" % tag)
        if tag in ("script", "style"):
            self.u_kodu -= 1
        if self.stop_tag == tag:
            self.stop_dub -= 1
            if self.stop_dub == 0:
                self.stop_tag = None

    def handle_data(self, d):
        self.out.append(d if (self.u_kodu or self.stop_tag) else u_cirilicu(d))

    def handle_entityref(self, n): self.out.append("&%s;" % n)
    def handle_charref(self, n): self.out.append("&#%s;" % n)
    def handle_comment(self, d): self.out.append("<!--%s-->" % d)
    def handle_decl(self, d): self.out.append("<!%s>" % d)


def prevedi_html(s):
    p = Prevodilac(); p.feed(s); p.close()
    return "".join(p.out)

# ---------------------------------------------------------------- delovi izgleda
# WebMCP (Chrome, probna faza): obrasci dobijaju toolname/tooldescription, pa ih AI agent u pregledaču vidi kao alate
# („pretraži sajt“, „prijavi se na bilten“…). Pregledač koji to ne zna atribute zanemaruje. Opisi su na engleskom jer
# ih čita model, ne čovek. Obrasci sa ličnim podacima nemaju toolautosubmit: osoba sama pregleda i klikne Pošaljite.
# WEBMCP_OT: token za Chrome origin trial (developer.chrome.com/origintrials, „WebMCP“), važi za jedan domen (ors.rs);
# prazno = nema <meta>, atributi i dalje stoje i rade čim Chrome uključi WebMCP za sve.
WEBMCP_OT = ""
WEBMCP_PRETRAGA = (' toolname="search_site" tooldescription="Search the ORS website (Serbian patient association for rheumatic '
                   'diseases): diseases, medicines, guides, helpers, events and news. Opens the results page." toolautosubmit')
WEBMCP_BILTEN = (' toolname="subscribe_newsletter" tooldescription="Subscribe an e-mail address to the monthly ORS newsletter. '
                 'A confirmation e-mail is sent first; the person must review and submit."')

ZNAK = """<svg viewBox="0 0 128 78" aria-hidden="true" focusable="false"><circle cx="86" cy="32" r="28" fill="#B8188A"/><circle cx="34" cy="32" r="33" style="fill:var(--bg-color-default)"/><circle cx="34" cy="32" r="29" fill="#3AB89A"/><path d="M8 60 L13 74 Q60 56 126 58" fill="none" stroke="#B8188A" stroke-width="3" stroke-linecap="round"/></svg>"""

MENI = [("bolesti", "Bolesti", "bolesti.html", [
            ("Sve bolesti A–Ž", "bolesti.html"), ("Reumatoidni artritis", "bolest-reumatoidni-artritis.html"), ("Lupus", "bolest-lupus.html"),
            ("Psorijazni artritis", "bolest-psorijazni-artritis.html"), ("Aksijalni spondiloartritis", "bolest-aksijalni-spondiloartritis.html"),
            ("Osteoporoza", "bolest-osteoporoza.html"), ("Fibromijalgija", "bolest-fibromijalgija.html"),
            ("Lekovi i terapije", "lekovi.html"), ("Rečnik pojmova", "recnik.html"), ("Tek ste dobili dijagnozu?", "nova-dijagnoza.html"), ("Brošure i materijali", "materijali.html"), ("Mobilna aplikacija", "mobilna-aplikacija.html")]),
        ("podrska", "Podrška", "podrska.html", [
            ("Razgovarajte sa helperom", "podrska.html#helperi"), ("Grupe po bolestima", "podrska.html#grupe"),
            ("Psihološki kutak", "podrska.html#psiholoski-kutak"), ("Kurs samopomoći", "podrska.html#kurs-samopomoci"),
            ("Vežbe za članove", "podrska.html#vezbe"), ("Priče članova", "price-clanova.html"), ("Prava pacijenata", "prava-pacijenata.html"), ("Najčešća pitanja", "cesta-pitanja.html"), ("Svakodnevni život", "svakodnevni-zivot.html"), ("Za porodicu i prijatelje", "porodica.html"), ("Lako za čitanje", "lako-za-citanje.html")]),
        ("dogadjaji", "Vesti", "dogadjaji.html", [
            ("Kalendar događaja", "dogadjaji.html"), ("Najnovije vesti", "vesti.html"), ("Mesečni bilten", "bilten.html"), ("Novo na sajtu", "novo-na-sajtu.html"), ("Arhiva od 2015.", "arhiva.html"),
            ("Galerija", "galerija.html"), ("Svetski dan artritisa", "svetski-dan-artritisa.html"), ("Kongres UReS/ORS", "tema-kongres.html"), ("EULAR i Evropa", "tema-eular.html")]),
        ("projekti", "Projekti", "projekti.html", []),
        ("o-nama", "O nama", "o-nama.html", [
            ("Ko smo mi", "o-nama.html#ko-smo-mi"), ("Misija, vizija i ciljevi", "o-nama.html#misija"), ("Naš tim", "o-nama.html#ljudi"), ("Partneri i donatori", "o-nama.html#partneri"), ("Za kompanije i partnere", "za-partnere.html"),
            ("Izveštaji o radu", "o-nama.html#izvestaji"), ("Članstvo", "clanstvo.html"), ("Postanite volonter", "volontiranje.html"), ("Kontakt i podružnice", "kontakt.html"), ("Za medije", "za-medije.html")])]

# Profili ORS-a na društvenim mrežama. Dodajte red kad udruženje otvori novi profil (npr. X, Threads, TikTok).
MREZE = [
    ("Facebook", "https://www.facebook.com/udruzenjeORS/",
     '<path d="M14 21v-7.2h2.4l.4-2.9H14V9.1c0-.8.3-1.4 1.4-1.4h1.5V5.2c-.3 0-1.1-.1-2.2-.1-2.1 0-3.6 1.3-3.6 3.7v2.1H8.8v2.9h2.4V21" fill="currentColor"/>'),
    ("Instagram", "https://www.instagram.com/udruzenjeors_srbija/",
     '<rect x="4" y="4" width="16" height="16" rx="4.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="3.6" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="16.9" cy="7.1" r="1.2" fill="currentColor"/>'),
    ("YouTube", "https://www.youtube.com/@udruzenjeors9790",
     '<rect x="2.5" y="5.5" width="19" height="13" rx="4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M10 9.2v5.6l4.8-2.8z" fill="currentColor"/>'),
]


def mreze_html(klasa="mreze"):
    for ime, u, ik in MREZE:
        x = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">%s</svg><span>%s</span>' % (ik, ime)
        _par(x, x)
    return '<ul class="%s">%s</ul>' % (klasa, "".join(
        '<li><a href="%s" rel="noopener me"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">%s</svg><span>%s</span></a></li>' % (u, ik, ime)
        for ime, u, ik in MREZE))


MENI_EN = {"Bolesti": "Diseases", "Podrška": "Support", "Vesti": "News", "O nama": "About us"}
STRELICA = OCTICONS["strelica"]


def meni_html(aktivan):
    out = []
    for i, (k, t, h, pod) in enumerate(MENI):
        cur = ' aria-current="page"' if k == aktivan else ""
        if not pod:
            out.append('<li><a class="meni-link" href="%s"%s>%s</a></li>' % (h, cur, t))
            continue
        # Jedno dugme (natpis + strelica) otvara podmeni; stranica odeljka je prva stavka podmenija.
        pid = "podmeni-%d" % i
        f = '<span>%s</span>%s'
        _par(f % (t, STRELICA), f % (MENI_EN.get(t, t), STRELICA))
        stavke = "".join('<li><a href="%s">%s</a></li>' % (ph, pt) for pt, ph in pod)
        akt = " aktivan" if k == aktivan else ""
        out.append('<li class="ima-pod%s"><button type="button" class="meni-link pod-dugme" aria-expanded="false" aria-controls="%s">'
                   '<span>%s</span>%s</button><ul class="podmeni" id="%s">%s</ul></li>' % (akt, pid, t, STRELICA, pid, stavke))
    return "".join(out)


IKONE = {k: OCTICONS[k] for k in ("knjiga", "razgovor", "kalendar", "porodica", "srce", "kvacica", "upozorenje")}   # Primer Octicons


KOL_TRAKA = """<div class="kolacici" id="kolacici" role="region" aria-labelledby="kol-naslov" hidden>
  <h2 id="kol-naslov">Kolačići</h2>
  <p>Uz vaš pristanak koristimo kolačiće za merenje poseta (Google Analytics) i za marketing. <a href="privatnost.html#kolacici">Više o kolačićima</a></p>
  <form class="kol-podesavanja" id="kol-podesavanja" hidden>
    <fieldset><legend class="vidljivo-samo-citacu">Vrste kolačića</legend>
      <label class="kol-izbor"><input type="checkbox" checked disabled> <span><strong>Neophodni</strong> Podešavanja prikaza i vaš izbor o kolačićima. Uvek uključeni.</span></label>
      <label class="kol-izbor"><input type="checkbox" name="analitika"> <span><strong>Analitika</strong> Google Analytics: koliko ljudi poseti sajt i koje stranice čitaju, bez vašeg imena.</span></label>
      <label class="kol-izbor"><input type="checkbox" name="marketing"> <span><strong>Marketing</strong> Merenje uspeha kampanja i oglasa na drugim sajtovima.</span></label>
    </fieldset>
  </form>
  <div class="dugmad"><button type="button" class="dugme dugme-obrub" data-kol="sve">Prihvati sve</button><button type="button" class="dugme dugme-obrub" data-kol="nista">Odbij sve</button><button type="button" class="dugme dugme-obrub kol-podesi" data-kol="podesi" aria-expanded="false" aria-controls="kol-podesavanja">Podešavanja</button><button type="button" class="dugme dugme-roze" data-kol="sacuvaj" hidden>Sačuvaj izbor</button></div>
</div>
"""


def logo(root):
    # ime linka je vidljiv tekst (WCAG 2.5.3 „Label in Name“), a „početna strana“ čuje samo čitač ekrana
    return ('<a class="logo" href="%sindex.html">%s'
            '<span class="ime" data-notr>OR<span class="s">S</span></span> '
            '<span class="pun">Udruženje obolelih od reumatskih bolesti Srbije</span><span class="vidljivo-samo-citacu">, početna strana</span></a>') % (root, ZNAK)


# Podrazumevano pismo (od 8.12.2026 ćirilica) stoji u korenu sajta; ostala pisma/jezici su u podfolderima.
# Stare adrese /cir/... trajno vode na koren (preusmerenja_cloudflare, preusmerenja).
GLAVNO = "cir"
PREFIKS = {"cir": "", "lat": "lat/", "en": "en/"}


def koren_za(pismo):
    """Relativna putanja od stranice datog pisma do korena sajta (static/, manifest…)."""
    return "" if PREFIKS[pismo] == "" else "../"
OG_ALT = {"lat": "ORS: Niste sami sa reumatskom bolešću", "cir": "ОРС: Нисте сами са реуматском болешћу", "en": "ORS: You are not alone with a rheumatic disease"}
VERZIJA = {"css": "1", "js": "1"}   # popunjava napravi() (heš sadržaja, da keš odmah vidi izmene)

# Ikonica pristupačnosti (figura u krugu) za dugme „Prikaz“ u gornjoj traci
IKONA_PRISTUPACNOST = ('<svg class="ikona-pristupacnost" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="20" height="20" fill="none" '
                       'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
                       '<circle cx="12" cy="12" r="10.1"/><circle cx="12" cy="6.9" r="1.35" fill="currentColor" stroke="none"/>'
                       '<path d="M7 9.6 12 10.6 17 9.6M12 10.6v3.6M12 14.2l-2.6 4.3M12 14.2l2.6 4.3"/></svg>')
IKONA_ZATVORI = ('<svg aria-hidden="true" focusable="false" viewBox="0 0 16 16" width="16" height="16" fill="currentColor"><path d="M3.72 3.72a.75.75 0 0 1 1.06 0L8 6.94'
                 'l3.22-3.22a.749.749 0 0 1 1.275.326.749.749 0 0 1-.215.734L9.06 8l3.22 3.22a.749.749 0 0 1-.326 1.275.749.749 0 0 1-.734-.215L8 9.06l-3.22 3.22'
                 'a.751.751 0 0 1-1.042-.018.751.751 0 0 1-.018-1.042L6.94 8 3.72 4.78a.75.75 0 0 1 0-1.06Z"/></svg>')


def _prekidac(opcija, ime, opis):
    return (f'<button type="button" class="pr-prekidac" data-opcija="{opcija}" aria-pressed="false">'
            f'<span class="pr-ime">{ime}</span><span class="pr-opis">{opis}</span></button>')


def _profil(ime, naslov, opis, poruka):
    """Brzi izbor u panelu Prikaz: jedno dugme uključuje grupu opcija (spisak je u site.js, PROFILI)."""
    return (f'<button type="button" class="pr-prekidac pr-profil" data-profil="{ime}" data-label="{poruka}" aria-pressed="false">'
            f'<span class="pr-ime">{naslov}</span><span class="pr-opis">{opis}</span></button>')


# Panel „Prikaz i pristupačnost“: otvara se sa desne strane (dialog), stranica ostaje vidljiva pa se efekat vidi odmah.
# Opcije su klase na <html>; izbor se pamti u localStorage (vidi site.js i TEMA_SKRIPTA).
PRIKAZ_PROZOR = f"""<dialog class="prikaz-prozor" id="prikaz-prozor" aria-labelledby="pr-naslov">
  <div class="pr-okvir">
    <div class="pr-zaglavlje">
      <h2 id="pr-naslov">Prikaz i pristupačnost</h2>
      <button type="button" class="pr-zatvori" data-zatvori aria-label="Zatvori podešavanja prikaza">{IKONA_ZATVORI}</button>
    </div>
    <div class="pr-telo">
      <section class="pr-grupa" aria-labelledby="pr-g-profili">
        <h3 id="pr-g-profili">Brzi izbor</h3>
        <p class="pr-oznaka pr-oznaka-tiho">Jedan klik uključi više opcija odjednom. Svaku možete posle promeniti i sami.</p>
        {_profil("vid", "Slabiji vid", "Najveći tekst, visok kontrast, istaknuti linkovi, veći kursor", "Uključen je brzi izbor Slabiji vid.")}
        {_profil("disleksija", "Disleksija", "Font za disleksiju, veći razmak, poravnanje levo, lenjir", "Uključen je brzi izbor Disleksija.")}
        {_profil("migrena", "Migrena i vrtoglavica", "Bez pokreta, prigušene boje, bez slika", "Uključen je brzi izbor Migrena i vrtoglavica.")}
        <p class="pr-poruka-profil" hidden>Brzi izbor je isključen.</p>
      </section>
      <section class="pr-grupa" aria-labelledby="pr-g-tekst">
        <h3 id="pr-g-tekst">Tekst</h3>
        <p class="pr-oznaka" id="pr-velicina">Veličina teksta</p>
        <div class="pr-segment" role="group" aria-labelledby="pr-velicina">
          <button type="button" data-velicina="0" aria-pressed="true"><span class="pr-a" aria-hidden="true" data-notr>A</span><span class="pr-a-ime">Obična</span></button>
          <button type="button" data-velicina="1" aria-pressed="false"><span class="pr-a pr-a1" aria-hidden="true" data-notr>A+</span><span class="pr-a-ime">Veća</span></button>
          <button type="button" data-velicina="2" aria-pressed="false"><span class="pr-a pr-a2" aria-hidden="true" data-notr>A++</span><span class="pr-a-ime">Najveća</span></button>
        </div>
        {_prekidac("disleksija", "Font za disleksiju", '<span class="disleksija-primer" data-notr>OpenDyslexic</span>')}
        {_prekidac("razmak", "Veći razmak", "Više prostora između redova, reči i slova")}
        {_prekidac("levo", "Poravnanje levo", "Sav tekst poravnat uz levu ivicu")}
      </section>
      <section class="pr-grupa" aria-labelledby="pr-g-boje">
        <h3 id="pr-g-boje">Boje</h3>
        {_prekidac("tema", "Tamni režim", "Svetla slova na tamnoj pozadini")}
        {_prekidac("kontrast", "Visok kontrast", "Jače boje teksta i ivica")}
        {_prekidac("linkovi", "Istaknuti linkovi", "Svi linkovi podvučeni i podebljani")}
      </section>
      <section class="pr-grupa" aria-labelledby="pr-g-vid">
        <h3 id="pr-g-vid">Režimi vida</h3>
        <p class="pr-oznaka" id="pr-vid-opis">Filter boja za celu stranicu, za različite probleme sa vidom</p>
        <div class="pr-vid" role="group" aria-labelledby="pr-g-vid" aria-describedby="pr-vid-opis">
          <button type="button" data-vid="" aria-pressed="true"><span class="pr-vid-uzorak" aria-hidden="true"></span><span class="pr-ime">Obične boje</span></button>
          <button type="button" data-vid="sivo" aria-pressed="false"><span class="pr-vid-uzorak" aria-hidden="true"></span><span class="pr-ime">Crno-belo</span><span class="pr-opis">Bez boja, za slabije razlikovanje boja</span></button>
          <button type="button" data-vid="prigusene" aria-pressed="false"><span class="pr-vid-uzorak" aria-hidden="true"></span><span class="pr-ime">Prigušene boje</span><span class="pr-opis">Za osetljivost na svetlo i migrenu</span></button>
          <button type="button" data-vid="tople" aria-pressed="false"><span class="pr-vid-uzorak" aria-hidden="true"></span><span class="pr-ime">Toplije boje</span><span class="pr-opis">Manje plavog svetla, lakše za umorne oči</span></button>
          <button type="button" data-vid="jace" aria-pressed="false"><span class="pr-vid-uzorak" aria-hidden="true"></span><span class="pr-ime">Jače boje</span><span class="pr-opis">Za slabiji vid i bledu sliku</span></button>
          <button type="button" data-vid="crveno-zelena" aria-pressed="false"><span class="pr-vid-uzorak" aria-hidden="true"></span><span class="pr-ime">Crvena i zelena</span><span class="pr-opis">Za daltonizam: lakše razlikovanje crvene i zelene</span></button>
          <button type="button" data-vid="plavo-zuta" aria-pressed="false"><span class="pr-vid-uzorak" aria-hidden="true"></span><span class="pr-ime">Plava i žuta</span><span class="pr-opis">Za daltonizam: lakše razlikovanje plave i žute</span></button>
        </div>
      </section>
      <section class="pr-grupa" aria-labelledby="pr-g-kretanje">
        <h3 id="pr-g-kretanje">Kretanje i fokus</h3>
        {_prekidac("mirno", "Smanji pokrete", "Bez animacija i klizanja, pomaže kod vrtoglavice i migrene")}
        {_prekidac("kursor", "Veći kursor i jači fokus", "Krupniji pokazivač miša i deblji okvir oko izabranog elementa")}
      </section>
      <section class="pr-grupa" aria-labelledby="pr-g-citanje">
        <h3 id="pr-g-citanje">Čitanje</h3>
        {_prekidac("citanje", "Režim čitanja", "Sakriva meni, banere i bočnu kolonu, pa ostaje samo tekst")}
        {_prekidac("lenjir", "Lenjir za čitanje", "Svetla traka prati miš ili prst i ističe red koji čitate")}
        {_prekidac("slike", "Sakrij slike", "Mirnija stranica i manje podataka na telefonu")}
        <p class="pr-napomena">Kraći tekstovi jednostavnim rečima: <a href="lako-za-citanje.html">Lako za čitanje</a></p>
      </section>
    </div>
    <div class="pr-podnozje">
      <button type="button" class="dugme pr-vrati">Vrati podrazumevano</button>
      <a class="pr-prijava" data-prijava-problem href="mailto:udruzenje@ors.rs?subject=Problem%20sa%20pristupa%C4%8Dno%C5%A1%C4%87u%20sajta">Nešto ne mogu da pročitam ili koristim</a>
      <p class="pr-status vidljivo-samo-citacu" role="status"></p>
      <p class="pr-poruka" hidden>Prikaz je vraćen na podrazumevani.</p>
    </div>
  </div>
</dialog>"""


def json_ld():
    d = {"@context": "https://schema.org", "@type": "NGO", "name": "Udruženje obolelih od reumatskih bolesti Srbije", "alternateName": "ORS",
         "url": SAJT_URL + "/", "logo": SAJT_URL + "/static/img/icon-512.png", "email": "udruzenje@ors.rs", "telephone": "+381603344692",
         "foundingDate": "2007", "taxID": "105291292",
         "address": {"@type": "PostalAddress", "streetAddress": "Resavska 69", "postalCode": "11000", "addressLocality": "Beograd", "addressCountry": "RS"},
         "memberOf": {"@type": "Organization", "name": "EULAR", "url": "https://www.eular.org/"},
         "sameAs": [u for _, u, _ in MREZE]}
    sajt = {"@type": "WebSite", "name": "ORS", "alternateName": "Udruženje obolelih od reumatskih bolesti Srbije", "url": SAJT_URL + "/",
            "inLanguage": ["sr-Latn", "sr-Cyrl", "en"], "publisher": {"@id": SAJT_URL + "/#ors"}}
    d["@id"] = SAJT_URL + "/#ors"
    return '<script type="application/ld+json" data-notr>%s</script>\n' % json.dumps(
        {"@context": "https://schema.org", "@graph": [dict((k, v) for k, v in d.items() if k != "@context"), sajt]}, ensure_ascii=False)
LANG = {"lat": "sr-Latn", "cir": "sr-Cyrl", "en": "en"}
# Čitanje naglas (Web Speech API): dugme je skriveno dok site.js ne proveri da pregledač ume da čita
CITAJ_DUGME = ('<button type="button" class="dugme dugme-obrub dugme-mali citaj-naglas" data-citaj aria-pressed="false" hidden>'
               '<span class="citaj-start">Čitaj naglas</span><span class="citaj-stop" hidden>Zaustavi čitanje</span></button>'
               '<div class="citaj-kontrole" data-citaj-kontrole hidden>'
               '<button type="button" class="dugme dugme-obrub dugme-mali" data-citaj-pauza aria-pressed="false" hidden>Pauza</button>'
               '<span class="citaj-brzina-ime" id="citaj-brzina">Brzina</span>'
               '<span class="citaj-brzina" role="group" aria-labelledby="citaj-brzina">'
               '<button type="button" data-brzina="0.75" aria-pressed="false">Sporije</button>'
               '<button type="button" data-brzina="0.95" aria-pressed="true">Obično</button>'
               '<button type="button" data-brzina="1.2" aria-pressed="false">Brže</button></span></div>'
               '<button type="button" class="dugme dugme-obrub dugme-mali citanje-dugme" data-citanje-dugme aria-pressed="false" hidden>Režim čitanja</button>'
               '<p id="citaj-napomena" class="citaj-napomena" role="status" hidden>Ovaj uređaj nema srpski, hrvatski ni bosanski glas, pa ne može da čita na srpskom. '
               'U podešavanjima telefona ili računara (Pristupačnost, Izgovor ili Glas) preuzmite srpski ili hrvatski glas, pa pokušajte ponovo.</p>')
# Brošure i bolesti: dugme za štampu i čuvanje kao PDF (pregledač nudi „Sačuvaj kao PDF“), uz zaglavlje koje se vidi samo na papiru
STAMPA_STRANICE = ("vodic-", "bolest-")
def stampa_dugme(ime_fajla):
    if not ime_fajla.startswith(STAMPA_STRANICE):
        return ""
    return ('<button type="button" class="dugme dugme-obrub dugme-mali stampa-dugme ne-stampaj" data-stampaj>Odštampajte ili sačuvajte PDF</button>'
            '<button type="button" class="dugme dugme-obrub dugme-mali ne-stampaj" data-sacuvaj-offline aria-pressed="false" hidden>Sačuvaj za čitanje bez interneta</button>'
            '<div class="stampa-podnozje stampa-izvor"><p data-notr>%s/%s</p>'
            '<p>Udruženje obolelih od reumatskih bolesti Srbije (ORS). Ovaj tekst služi za informisanje i ne zamenjuje savet vašeg lekara.</p></div>'
            % (SAJT_URL.replace("https://", ""), ime_fajla))


# ---------------------------------------------------------------- Dugmad za deljenje (vesti i brošure)
# Obični linkovi, bez skripti i piksela društvenih mreža: ništa ne odlazi Facebook-u ni drugima dok posetilac ne klikne.
# Adresa i naslov se upisuju na kraju, za svako pismo posebno (oznake @@DELI-URL@@ i @@DELI-TEKST@@, deli_popuni).
DELI_STRANICE = ("vest-", "vodic-")
DELI_IKONE = {
    "facebook": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M14 21v-7.2h2.4l.4-2.9H14V9.1c0-.8.3-1.4 1.4-1.4h1.5V5.2c-.3 0-1.1-.1-2.2-.1-2.1 0-3.6 1.3-3.6 3.7v2.1H8.8v2.9h2.4V21" fill="currentColor"/></svg>',
    "whatsapp": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4.3 19.7l1.1-3.9A8.3 8.3 0 1 1 8.6 19z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M9.2 8.1c.2-.4.5-.4.8-.4h.5c.2 0 .4.1.5.4l.7 1.6c.1.2 0 .5-.1.6l-.5.6c-.1.1-.2.3 0 .5.6 1 1.4 1.8 2.5 2.3.2.1.4.1.5-.1l.6-.7c.2-.2.4-.2.6-.1l1.6.8c.2.1.3.3.3.5 0 .9-.7 1.7-1.6 1.8-.8.1-1.9-.1-3.6-1.1a9 9 0 0 1-3-3.2c-.7-1.3-.5-2.7.2-3.5z" fill="currentColor"/></svg>',
    "viber": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 3c4.7 0 8 1.4 8 7.5S16.7 18 12 18c-.7 0-1.4 0-2-.1L7 21v-3.6C4.9 16.4 4 14.3 4 10.5 4 4.4 7.3 3 12 3z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M9.4 7.6c.2-.2.5-.2.7 0l1 1.2c.2.2.2.5 0 .7l-.5.5c.4.9 1.1 1.6 2 2l.5-.5c.2-.2.5-.2.7 0l1.2 1c.2.2.2.5 0 .7l-.6.7c-.3.3-.8.4-1.2.3-2.2-.7-3.8-2.3-4.5-4.5-.1-.4 0-.9.3-1.2z" fill="currentColor"/></svg>',
    "mejl": OCTICONS["mejl"],
    "link": '<svg aria-hidden="true" focusable="false" fill="currentColor" viewBox="0 0 16 16"><path d="m7.775 3.275 1.25-1.25a3.5 3.5 0 1 1 4.95 4.95l-2.5 2.5a3.5 3.5 0 0 1-4.95 0 .751.751 0 0 1 .018-1.042.751.751 0 0 1 1.042-.018 1.998 1.998 0 0 0 2.83 0l2.5-2.5a2.002 2.002 0 0 0-2.83-2.83l-1.25 1.25a.751.751 0 0 1-1.042-.018.751.751 0 0 1-.018-1.042Zm-4.69 9.64a1.998 1.998 0 0 0 2.83 0l1.25-1.25a.751.751 0 0 1 1.042.018.751.751 0 0 1 .018 1.042l-1.25 1.25a3.5 3.5 0 1 1-4.95-4.95l2.5-2.5a3.5 3.5 0 0 1 4.95 0 .751.751 0 0 1-.018 1.042.751.751 0 0 1-1.042.018 1.998 1.998 0 0 0-2.83 0l-2.5 2.5a1.998 1.998 0 0 0 0 2.83Z"/></svg>',
    "deli": '<svg aria-hidden="true" focusable="false" fill="currentColor" viewBox="0 0 16 16"><path d="M3.75 6.5a.25.25 0 0 0-.25.25v6.5c0 .138.112.25.25.25h8.5a.25.25 0 0 0 .25-.25v-6.5a.25.25 0 0 0-.25-.25h-1a.75.75 0 0 1 0-1.5h1c.966 0 1.75.784 1.75 1.75v6.5A1.75 1.75 0 0 1 12.25 15h-8.5A1.75 1.75 0 0 1 2 13.25v-6.5C2 5.784 2.784 5 3.75 5h1a.75.75 0 0 1 0 1.5ZM7.47.22a.749.749 0 0 1 1.06 0l2.5 2.5a.749.749 0 0 1-1.042 1.08L8.75 2.56v7.69a.75.75 0 0 1-1.5 0V2.56L6.012 3.8a.749.749 0 0 1-1.042-1.08Z"/></svg>',
}


def deli_html(ime_fajla):
    """Odeljak „Podelite“ ispod vesti i brošure: Facebook, WhatsApp, Viber, e-pošta, kopiranje linka i deljenje iz telefona."""
    if not ime_fajla.startswith(DELI_STRANICE):
        return ""
    vest = ime_fajla.startswith("vest-")
    naslov = _par("Podelite ovaj tekst" if vest else "Podelite ovu brošuru", "Share this article" if vest else "Share this guide")
    stavke = [
        ("deli", '<button type="button" class="deli-dugme" data-deli-telefon hidden>%s<span>%s</span></button>', "Podelite…", "Share…"),
        ("facebook", '<a class="deli-dugme" href="https://www.facebook.com/sharer/sharer.php?u=@@DELI-URL@@" rel="noopener noreferrer">%s<span data-notr>%s</span></a>', "Facebook", "Facebook"),
        ("whatsapp", '<a class="deli-dugme" href="https://wa.me/?text=@@DELI-TEKST@@" rel="noopener noreferrer">%s<span data-notr>%s</span></a>', "WhatsApp", "WhatsApp"),
        ("viber", '<a class="deli-dugme" href="viber://forward?text=@@DELI-TEKST@@">%s<span data-notr>%s</span></a>', "Viber", "Viber"),
        ("mejl", '<a class="deli-dugme" href="mailto:?subject=@@DELI-NASLOV@@&amp;body=@@DELI-TEKST@@">%s<span>%s</span></a>', "E-pošta", "Email"),
        ("link", '<button type="button" class="deli-dugme" data-deli-kopiraj hidden>%s<span>%s</span></button>', "Kopirajte link", "Copy link"),
    ]
    li = []
    for ikona, sablon, sr, en_ in stavke:
        x = sablon % (DELI_IKONE[ikona], sr)
        _par(x, sablon % (DELI_IKONE[ikona], en_))
        _par("%s<span>%s</span>" % (DELI_IKONE[ikona], sr), "%s<span>%s</span>" % (DELI_IKONE[ikona], en_))   # segment je unutrašnjost dugmeta
        li.append("<li>%s</li>" % x)
    napomena = _par("Ovo su obični linkovi: Facebook i ostali ne saznaju da ste otvorili stranicu dok sami ne kliknete.",
                    "These are plain links: Facebook and the others do not know you opened this page unless you click.")
    return ('<section class="deli ne-stampaj" aria-labelledby="deli-naslov"><h2 id="deli-naslov" class="deli-naslov">%s</h2>'
            '<ul class="deli-lista">%s</ul><p class="deli-napomena">%s</p>'
            '<p class="deli-status" role="status" data-deli-status></p><p hidden data-deli-poruka>%s</p></section>'
            % (naslov, "".join(li), napomena, _par("Link je kopiran.", "Link copied.")))


def deli_ispod(telo, ime_fajla, meta):
    """Brošure (vodic-) dobijaju odeljak za deljenje ispod teksta; vesti ga imaju u samom članku (stranica_clanka)."""
    if meta.get("noindex") or not ime_fajla.startswith("vodic-"):
        return ""
    return '<div class="wrap">%s</div>' % deli_html(ime_fajla)


def deli_popuni(s, ime, pismo):
    """Upisuje adresu stranice i naslov (na pismu/jeziku stranice) u linkove za deljenje."""
    if "@@DELI-" not in s:
        return s
    from urllib.parse import quote
    url = "%s/%s%s" % (SAJT_URL, PREFIKS[pismo], ime)
    m = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    naslov = _bez_html(m.group(1)) if m else ""
    return (s.replace("@@DELI-URL@@", quote(url, safe=""))
             .replace("@@DELI-NASLOV@@", quote(naslov, safe=""))
             .replace("@@DELI-TEKST@@", quote(("%s %s" % (naslov, url)).strip(), safe="")))


def citaj_dugme(ime_fajla, pismo, root):
    """Ako postoji snimak srpskim neuralnim glasom (alati/glas.py), dugme pušta njega umesto glasa sa uređaja."""
    mp3 = os.path.join(STATIC, "audio", ime_fajla[:-5] + ".mp3")
    if pismo != "en" and os.path.exists(mp3):
        return CITAJ_DUGME.replace("data-citaj ", 'data-citaj data-audio="%sstatic/audio/%s.mp3" ' % (root, ime_fajla[:-5]), 1) + stampa_dugme(ime_fajla)
    return CITAJ_DUGME + stampa_dugme(ime_fajla)


# Stranice koje postoje za posetioce, ali ne treba da budu u Google-u (prazna stranica pretrage, rezultati se prave u pregledaču)
BEZ_INDEKSA = ("pretraga.html",)
LD_STRANE = {}   # ime stranice -> dodatni schema.org objekti (popunjavaju ih graditelji stranica)


def _bez_html(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def dogadjaji_ld(dogadjaji):
    """Redovne aktivnosti kao događaji koji se ponavljaju svake nedelje (schema.org eventSchedule)."""
    dani = {"MO": "Monday", "TU": "Tuesday", "WE": "Wednesday", "TH": "Thursday", "FR": "Friday", "SA": "Saturday", "SU": "Sunday"}
    out = []
    for d in dogadjaji:
        c = d.get("ics")
        if not c or not c.get("dani") or not c.get("od"):
            continue
        # Google traži startDate i kod događaja koji se ponavljaju: sledeći termin od dana pravljenja sajta (sajt se pravi svake noći)
        from zoneinfo import ZoneInfo
        from datetime import datetime
        danas = date.today()
        brojevi = [list(dani).index(x) for x in c["dani"].split(",") if x in dani]
        sledeci = min(date.fromordinal(danas.toordinal() + (b - danas.weekday()) % 7) for b in brojevi)
        tz = ZoneInfo("Europe/Belgrade")
        pocetak = datetime(sledeci.year, sledeci.month, sledeci.day, int(c["od"][:2]), int(c["od"][2:]), tzinfo=tz)
        do = c.get("do") or c["od"]
        kraj = datetime(sledeci.year, sledeci.month, sledeci.day, int(do[:2]), int(do[2:]), tzinfo=tz)
        out.append({"@type": "Event", "name": c["naslov"], "description": _bez_html(d.get("opis", "")),
                    "startDate": pocetak.isoformat(), "endDate": kraj.isoformat(), "url": SAJT_URL + "/dogadjaji.html",
                    "image": SAJT_URL + "/static/img/og-lat.jpg",
                    "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled",
                    "location": {"@type": "Place", "name": c.get("mesto", "").split(",")[0], "address": {"@type": "PostalAddress",
                                 "streetAddress": "Resavska 69", "postalCode": "11000", "addressLocality": "Beograd", "addressCountry": "RS"}
                                 if "Resavska 69" in c.get("mesto", "") else c.get("mesto", "")},
                    "organizer": {"@type": "NGO", "name": "Udruženje obolelih od reumatskih bolesti Srbije", "url": SAJT_URL + "/"},
                    "eventSchedule": {"@type": "Schedule", "repeatFrequency": "P1W", "scheduleTimezone": "Europe/Belgrade",
                                      "byDay": ["https://schema.org/" + dani[x] for x in c["dani"].split(",") if x in dani],
                                      "startTime": c["od"][:2] + ":" + c["od"][2:] + ":00", "endTime": (c.get("do") or c["od"])[:2] + ":" + (c.get("do") or c["od"])[2:] + ":00"}})
    return out


# Vrsta stranice za schema.org (WebPage podtip) tamo gde je jasna
LD_VRSTA = {"o-nama.html": "AboutPage", "kontakt.html": "ContactPage", "galerija.html": "CollectionPage", "arhiva.html": "CollectionPage",
            "vesti.html": "CollectionPage", "materijali.html": "CollectionPage", "pretraga.html": "SearchResultsPage"}
# Medicinske stranice (brošure, bolesti, lekovi, dijagnoza): MedicalWebPage za korisnike-pacijente
MED_LD_STRANE = ("bolest-", "lek-", "vodic-", "dijagnoza-")


def faq_iz_tela(telo):
    """Pitanja i odgovori iz harmonika (<details><summary>Pitanje?</summary>odgovor</details>) za FAQPage."""
    out = []
    for q, a in re.findall(r'<details\b(?![^>]*class="(?:jezik|arhiva-godina)[^"]*")[^>]*>\s*<summary[^>]*>((?:(?!</summary>).)*?\?)\s*</summary>(.*?)</details>', telo, re.S):
        q, a = _bez_html(q), _bez_html(a)
        if q and len(a) >= 20:
            out.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a[:1500]}})
    return out


def strukturirani_podaci(meta, ime, pismo, telo=""):
    """JSON-LD za Google. Samo na glavnoj verziji (GLAVNO, u korenu): stranica, putanja i, gde postoji, bolest, lek, pitanja ili događaji."""
    if pismo != GLAVNO or meta.get("noindex") or meta.get("greska") or ime == "404.html" or ime in BEZ_INDEKSA:
        return ""
    izdavac = {"@type": "NGO", "@id": SAJT_URL + "/#ors", "name": "Udruženje obolelih od reumatskih bolesti Srbije", "url": SAJT_URL + "/"}
    url = "%s/%s" % (SAJT_URL, "" if ime == "index.html" else ime)
    objekti = []
    if ime != "index.html" and meta.get("tip") != "pocetna":
        stavke = [("Početna", SAJT_URL + "/")] + [(_bez_html(n), "%s/%s" % (SAJT_URL, h)) for n, h in meta.get("mrvice") or []] + [(_bez_html(meta["naslov"]), url)]
        objekti.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(stavke)]})
    dodatni = [dict(o) for o in LD_STRANE.get(ime, [])]
    if ime.startswith(MED_LD_STRANE) and not any(o["@type"] == "MedicalWebPage" for o in dodatni):
        dodatni.append({"@type": "MedicalWebPage", "audience": {"@type": "Patient"}})
    if not any(o["@type"] in ("MedicalWebPage", "NewsArticle", "FAQPage") for o in dodatni) and ime != "index.html":
        dodatni.append({"@type": LD_VRSTA.get(ime, "WebPage")})
    if not any(o["@type"] == "FAQPage" for o in dodatni):
        pitanja = faq_iz_tela(telo)
        if len(pitanja) >= 2:
            dodatni.append({"@type": "FAQPage", "mainEntity": pitanja})
    for o in dodatni:
        if o["@type"] in ("MedicalWebPage", "WebPage", "FAQPage") or o["@type"] in LD_VRSTA.values():
            o.update({"url": url, "name": _bez_html(meta.get("seo_naslov") or meta["naslov"]), "inLanguage": "sr-Latn", "publisher": izdavac})
            if _bez_html(meta.get("opis", "")):
                o["description"] = _bez_html(meta.get("opis", ""))
            if meta.get("datum"):
                o.setdefault("dateModified", meta["datum"])
            if o["@type"] in ("AboutPage", "ContactPage"):
                o["about"] = {"@id": SAJT_URL + "/#ors"}
        objekti.append(o)
    if not objekti:
        return ""
    return '<script type="application/ld+json" data-notr>%s</script>\n' % json.dumps(
        {"@context": "https://schema.org", "@graph": objekti}, ensure_ascii=False).replace("</", "<\\/")


LD_TEKST = {"name", "headline", "description", "text", "alternativeHeadline", "caption", "articleSection", "keywords"}


def ld_na_cirilici(s):
    """JSON-LD na ćiriličnoj stranici: tekst (naslovi, opisi, pitanja) ćirilicom i inLanguage sr-Cyrl. prevedi_html ne dira <script>.
    Pravni naziv udruženja (NGO/Organization) ostaje kako je upisan; adrese i oznake se ne menjaju."""
    def obradi(o, roditelj=None):
        if isinstance(o, list):
            return [obradi(x, roditelj) for x in o]
        if not isinstance(o, dict):
            return o
        org = o.get("@type") in ("NGO", "Organization")
        n = {}
        for k, v in o.items():
            if k == "inLanguage" and v == "sr-Latn":
                v = "sr-Cyrl"
            elif k in LD_TEKST and isinstance(v, str) and not org:
                v = u_cirilicu(v)
            else:
                v = obradi(v, o)
            n[k] = v
        return n

    def z(m):
        try:
            d = json.loads(m.group(2).replace("<\\/", "</"))
        except ValueError:
            return m.group(0)
        return m.group(1) + json.dumps(obradi(d), ensure_ascii=False).replace("</", "<\\/") + m.group(3)
    return re.sub(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)', z, s, flags=re.S)


MED_NAPOMENA = ('<strong>ORS ne daje medicinske savete.</strong> Tekstovi na sajtu su opšte informacije i ne zamenjuju pregled kod lekara. '
                'U hitnim slučajevima pozovite <a href="tel:194" data-notr>194</a>.')
MED_NAPOMENA_EN = ('<strong>ORS does not give medical advice.</strong> The texts on this site are general information and do not replace a visit to your doctor. '
                   'In an emergency, call <a href="tel:194" data-notr>194</a>.')
MED_STRANE = ("index.html", "bolesti.html", "lekovi.html", "nova-dijagnoza.html", "cesta-pitanja.html", "recnik.html")


def medicinska_napomena(ime):
    if ime in MED_STRANE or ime.startswith(("bolest-", "lek-", "dijagnoza-")):
        return ('<aside class="med-napomena" aria-label="Medicinska napomena"><div class="wrap"><div class="med-napomena-okvir">' + OCTICONS["info"] + ''
                '<p>%s</p></div></div></aside>\n' % MED_NAPOMENA)
    return ""


# „Da li vam je ova stranica pomogla?“ na dnu stranica sa sadržajem (ne na vestima, listama i stranicama grešaka).
# Šalje se samo stranica i Da/Ne (i razlog sa spiska), bez ikakvih podataka o posetiocu; zbir je u CMS-u (Ocene i bezbednost).
# Bez JavaScript-a ili bez OBRASCI_URL deo ostaje skriven.
BEZ_OCENE = ("index.html", "404.html", "offline.html", "pretraga.html", "komponente.html", "arhiva.html", "vesti.html", "dogadjaji.html", "galerija.html", "novo-na-sajtu.html")


def pomogla_html(ime, meta):
    if not OBRASCI_URL or ime in BEZ_OCENE or ime.startswith(("vest-", "tema-", "greska-", "bilten")) or meta.get("noindex") or meta.get("greska"):
        return ""
    razlozi = [("nejasno", "Nejasno je napisano"), ("nedostaje", "Nedostaje mi informacija"), ("zastarelo", "Nešto je zastarelo"),
               ("tesko-citati", "Teško se čita"), ("drugo", "Nešto drugo")]
    return ('<section class="pomogla" aria-labelledby="pomogla-naslov" data-pomogla hidden><div class="wrap"><div class="pomogla-okvir">'
            '<h2 id="pomogla-naslov">Da li vam je ova stranica pomogla?</h2>'
            '<div class="pomogla-dugmad" data-pomogla-korak="1"><button type="button" class="dugme dugme-obrub dugme-mali" data-ocena="da">Da</button>'
            '<button type="button" class="dugme dugme-obrub dugme-mali" data-ocena="ne">Ne</button></div>'
            '<div class="pomogla-razlog" data-pomogla-korak="2" hidden><p id="pomogla-razlog-naslov">Šta je bio problem? Izaberite jedno.</p>'
            '<div class="pomogla-dugmad" role="group" aria-labelledby="pomogla-razlog-naslov">%s</div></div>'
            '<p class="pomogla-hvala" role="status" tabindex="-1"></p>'
            '<p class="pomogla-napomena">Šaljemo samo odgovor, bez podataka o vama. Za pitanje ili problem <a href="kontakt.html">pišite nam</a> ili pozovite helpera.</p>'
            '</div></div></section>\n') % "".join('<button type="button" class="dugme dugme-obrub dugme-mali" data-razlog="%s">%s</button>' % r for r in razlozi)


# Jezici u zaglavlju (padajući meni sa zastavicom). Novi jezik: dodati red ovde i prefiks u PREFIKS.
# Zastavice: flag-icons (MIT, https://flagicons.lipis.dev/), static/img/zastave/; srpska i španska su
# pretvorene u malu sliku jer su originalni SVG-ovi sa grbom preteški za zaglavlje.
JEZICI = [
    # (pismo, lang, naziv, kratko, zastava)
    ("cir", "sr-Cyrl", "Српски (ћирилица)", "Ћир", "rs.webp"),
    ("lat", "sr-Latn", "Srpski (latinica)", "Lat", "rs.webp"),
    ("en", "en", "English", "EN", "us.svg"),
    ("de", "de", "Deutsch", "DE", "de.svg"),
    ("es", "es", "Español", "ES", "es.webp"),
    ("it", "it", "Italiano", "IT", "it.svg"),
    ("fr", "fr", "Français", "FR", "fr.svg"),
]
STRELICA_DOLE = '<svg class="jezik-strelica" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false"><path d="M4.4 6.2a.75.75 0 0 1 1.06 0L8 8.74l2.54-2.54a.75.75 0 1 1 1.06 1.06l-3.07 3.07a.75.75 0 0 1-1.06 0L4.4 7.26a.75.75 0 0 1 0-1.06Z" fill="currentColor"/></svg>'


def jezik_meni(pismo, linkovi):
    root = koren_za(pismo)
    zast = lambda z: '<img class="zastavica" src="%sstatic/img/zastave/%s" alt="" width="20" height="15">' % (root, z)
    aktivni = [j for j in JEZICI if j[0] in PREFIKS]
    tren = next(j for j in aktivni if j[0] == pismo)
    stavke = "".join('<li><a href="%s" lang="%s" hreflang="%s" data-pismo="%s" data-notr%s>%s<span>%s</span></a></li>'
                     % (linkovi[p], lg, lg, p, ' aria-current="true"' if p == pismo else "", zast(z), naz)
                     for p, lg, naz, _, z in aktivni)
    oznaka = {"lat": "Jezik", "cir": "Језик", "en": "Language"}.get(pismo, "Jezik")
    _par(oznaka, oznaka)
    for x in re.findall(r'<a [^>]*>(.*?)</a>', stavke):
        _par(x, x)   # nazivi jezika se ne prevode
    sadrzaj = ('<span class="vidljivo-samo-citacu">%s: </span>%s<span class="sakrij-mob" lang="%s">%s</span><span class="samo-mob" lang="%s">%s</span>%s'
               % (oznaka, zast(tren[4]), tren[1], tren[2], tren[1], tren[3], STRELICA_DOLE))
    _par(sadrzaj, sadrzaj)
    return ('<details class="jezik"><summary data-notr><span class="vidljivo-samo-citacu">%s: </span>%s'
            '<span class="sakrij-mob" lang="%s">%s</span><span class="samo-mob" lang="%s">%s</span>%s</summary>'
            '<ul class="jezik-lista" role="list" aria-label="%s">%s</ul></details>'
            % (oznaka, zast(tren[4]), tren[1], tren[2], tren[1], tren[3], STRELICA_DOLE, oznaka, stavke))



def dodaj_text_reveal(s):
    """Dodaje klasu text-reveal svakom vidljivom h1 i h2 (ne naslovima samo za čitač ekrana)."""
    def zameni(m):
        tag, attrs = m.group(1), m.group(2) or ""
        if "vidljivo-samo-citacu" in attrs or "text-reveal" in attrs:
            return m.group(0)
        if 'class="' in attrs:
            attrs = attrs.replace('class="', 'class="text-reveal ', 1)
        else:
            attrs += ' class="text-reveal"'
        return "<%s%s>" % (tag, attrs)
    return re.sub(r"<(h[12])(\s[^>]*)?>", zameni, s)


# Blago izranjanje fotografija (components/image-reveal.css, site.js): klasu image-reveal dobijaju
# samo fotografije u sadržaju. Okviri u kojima se slika otkriva i oblasti/klase koje se preskaču:
IMAGE_REVEAL_OKVIRI = {"hero-slika", "kartica", "vest-kartica", "preporuka-slika", "zajednica-foto", "predsednica-foto",
                       "prica-slika", "gal-slika", "hrana-slika", "clanak-figura", "mk-slika", "app-red-slika", "tekst"}
IMAGE_REVEAL_BEZ = {"slajd", "partneri-slajder", "galerija-prozor", "ips-qr", "ishrana-pregled", "okvir", "bocno",
                    "ljudi", "citat", "uplatnica", "app-pristup-kartice", "mediji-logo", "il-raspored", "il-paneli", "okvir-pdf",
                    "slika-znak", "vk-cela", "zastavica", "portret-mali", "ljudi-foto", "partner-slika", "tel-svetla", "tel-tamna"}
_PRAZNI_TAGOVI = {"img", "br", "hr", "meta", "link", "input", "source", "wbr", "area", "col", "embed", "param", "track"}


class _ImageRevealParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stek, self.mesta = [], []

    def handle_starttag(self, tag, attrs):
        klase = set((dict(attrs).get("class") or "").split())
        if tag == "img":
            preci = set().union(*[k for _, k in self.stek]) if self.stek else set()
            if preci & IMAGE_REVEAL_OKVIRI and not (preci | klase) & IMAGE_REVEAL_BEZ and "image-reveal" not in klase:
                self.mesta.append(self.getpos())
        elif tag not in _PRAZNI_TAGOVI:
            self.stek.append((tag, klase))

    def handle_endtag(self, tag):
        for i in range(len(self.stek) - 1, -1, -1):
            if self.stek[i][0] == tag:
                del self.stek[i:]
                break


def dodaj_image_reveal(s):
    """Dodaje klasu image-reveal fotografijama u sadržaju (vidi IMAGE_REVEAL_OKVIRI / IMAGE_REVEAL_BEZ)."""
    if "<img" not in s:
        return s
    p = _ImageRevealParser()
    p.feed(s)
    p.close()
    if not p.mesta:
        return s
    pocetci = [0]
    for red in s.split("\n"):
        pocetci.append(pocetci[-1] + len(red) + 1)
    delovi, prethodni = [], 0
    for red, kol in p.mesta:
        i = pocetci[red - 1] + kol  # početak "<img"
        kraj = s.index(">", i)
        tag = s[i:kraj]
        m = re.search(r'\sclass="([^"]*)"', tag)
        tag = (tag[:m.start(1)] + "image-reveal " + tag[m.start(1):]) if m else tag[:4] + ' class="image-reveal"' + tag[4:]
        delovi += [s[prethodni:i], tag]
        prethodni = kraj
    delovi.append(s[prethodni:])
    return "".join(delovi)


# Fotografije u prvom ekranu (Lighthouse 8.12.2026): prva fotografija u <main> često je LCP, a sa lazy i
# image-reveal (opacity 0 dok se site.js ne izvrši) iscrtava se kasno. Fotografija ispred koje u <main> ima
# malo teksta verovatno je u prvom ekranu: učitava se odmah (bez lazy i sizes="auto"), bez izranjanja i sa
# fetchpriority="high". Mera: broj vidljivih znakova teksta ispred slike.
PRVI_EKRAN_PRVA = 800           # najviše ovoliko znakova teksta ispred prve fotografije


def _vidljivi_znakovi(x):
    x = re.sub(r"<(script|style|svg|template)\b[\s\S]*?</\1>", "", x)
    x = re.sub(r"<[^>]+>", " ", x)
    return len(" ".join(html.unescape(x).split()))


def prvi_ekran(s):
    m = s.find("<main")
    if m < 0:
        return s
    delovi, prethodni, prva = [], 0, True
    for im in re.finditer(r'<img\b[^>]*\bclass="[^"]*\bimage-reveal\b[^"]*"[^>]*>', s[m:]):
        i, kraj = m + im.start(), m + im.end()
        n = _vidljivi_znakovi(s[m:i])
        if not prva or n > PRVI_EKRAN_PRVA:   # samo prva: više slika odmah otima mrežu LCP slici na telefonu
            break
        tag = re.sub(r'\bimage-reveal\s*', "", im.group(0)).replace(' class=""', "")
        tag = tag.replace(' loading="lazy"', "").replace('sizes="auto, ', 'sizes="')
        if prva and "fetchpriority" not in tag:
            tag = tag[:4] + ' fetchpriority="high"' + tag[4:]
        # <source> u istom <picture> ima isti sizes="auto, …"
        p0 = s.rfind("<picture", prethodni, i)
        if p0 >= 0 and "</picture>" not in s[p0:i]:
            delovi += [s[prethodni:p0], s[p0:i].replace('sizes="auto, ', 'sizes="')]
        else:
            delovi.append(s[prethodni:i])
        delovi.append(tag)
        prethodni, prva = kraj, False
    delovi.append(s[prethodni:])
    return "".join(delovi)


def predlozi_pretrage():
    """Panel u prozoru pretrage dok je polje prazno: skorije pretrage ovog uređaja (samo ako ih osoba uključi prekidačem; puni site.js)
    i „Često traženo“ iz src/podaci/pretraga-predlozi.json (CMS). Pojam sa linkom vodi pravo na stranicu, ostali se pretražuju."""
    global _PREDLOZI_HTML
    if _PREDLOZI_HTML is None:
        for t in (("Skorije pretrage", "Recent searches"), ("Često traženo", "Popular searches"), ("Predlozi pretrage", "Search suggestions"),
                  ("Obriši skorije pretrage", "Clear recent searches"),
                  ("Pamti moje pretrage", "Remember my searches"),
                  ("Samo na ovom uređaju, nikome se ne šalju. Kad isključite, brišu se.", "Only on this device, never sent anywhere. Turning it off deletes them.")):
            _par(*t)
        opcije = ""
        for i, x in enumerate(ucitaj("pretraga-predlozi.json")):
            pojam = (x.get("pojam") or "").strip()
            if not pojam:
                continue
            _par(pojam, (x.get("pojam_en") or "").strip() or pojam)  # bez prevoda ostaje isti pojam (inače bi engleske stranice bile „nepotpune“)
            link = (x.get("link") or "").strip()
            opcije += '<li role="option" id="pp-cesto-%d" class="pp-cip" aria-selected="false"%s>%s</li>' % (
                i, (' data-link="%s"' % html.escape(link, quote=True)) if link else "", html.escape(pojam, quote=False))
        _PREDLOZI_HTML = (
            '<div id="zaglavlje-predlozi" class="pp-rezultati pp-predlozi" role="listbox" aria-label="Predlozi pretrage" hidden>'
            '<ul role="group" class="pp-skorije" aria-labelledby="pp-g-skorije" hidden><li role="presentation" id="pp-g-skorije" class="pp-grupa">Skorije pretrage</li></ul>'
            + ('<ul role="group" class="pp-cesto" aria-labelledby="pp-g-cesto"><li role="presentation" id="pp-g-cesto" class="pp-grupa">Često traženo</li>%s</ul>' % opcije if opcije else "")
            + '</div>'
            '<div class="pp-pamti-red" id="zaglavlje-pamti-red" hidden><button type="button" class="pr-prekidac pp-pamti" id="zaglavlje-pamti" aria-pressed="false">'
            '<span class="pr-ime">Pamti moje pretrage</span><span class="pr-opis">Samo na ovom uređaju, nikome se ne šalju. Kad isključite, brišu se.</span></button></div>')
    return _PREDLOZI_HTML


_PREDLOZI_HTML = None


def stranica_html(meta, telo, ime_fajla, pismo):
    cir = pismo == "cir"
    en = pismo == "en"
    root = koren_za(pismo)
    linkovi = {p: root + PREFIKS[p] + ime_fajla for p in PREFIKS}
    aktivan = meta.get("meni", "")
    stavke = meni_html(aktivan)
    naslov = meta["naslov"]
    pun_naslov = ("%s | ORS" % (meta.get("seo_naslov") or naslov)) if ime_fajla != "index.html" else "ORS — Udruženje obolelih od reumatskih bolesti Srbije"
    opis = meta.get("opis", "")
    zaglavlje_str = ""
    if meta.get("tip") != "pocetna":
        mrv = '<li><a href="index.html">Početna</a></li>' + "".join('<li><a href="%s">%s</a></li>' % (h, t) for t, h in meta.get("mrvice", []))
        mrv += '<li aria-current="page">%s</li>' % naslov
        if meta.get("hero"):  # stranica sama pravi uvodni deo sa h1; ovde ostaju samo mrvice
            zaglavlje_str = '<div class="stranica-zaglavlje samo-mrvice"><div class="wrap"><nav class="mrvice breadcrumbs" aria-label="Putanja"><ol>%s</ol></nav></div></div>' % mrv
        else:
          zaglavlje_str = ('<div class="stranica-zaglavlje"><div class="wrap"><nav class="mrvice breadcrumbs" aria-label="Putanja"><ol>%s</ol></nav>'
                         '<div class="zaglavlje-red"><div><h1%s>%s</h1>%s%s%s</div>%s</div></div></div>') % (mrv, "" if meta.get("tip") == "clanak" else ' class="text-reveal"', naslov, ('<p class="uvod">%s</p>' % meta["uvod"]) if meta.get("uvod") else "", meta.get("autor", ""),
                                                                                       citaj_dugme(ime_fajla, pismo, root) if '<article class="tekst' in telo else "", meta.get("ilustracija", ""))
    if meta.get("tip") == "pocetna":  # zavesa u boji (components/text-reveal.css) na h1 i naslovima sekcija početne
        telo = dodaj_text_reveal(telo)
    # više bočnih kolona (complementary) na stranici: čitač ekrana ih razlikuje po imenu
    telo = re.sub(r'<aside class="(bocno[^"]*)"(?![^>]*aria-)', r'<aside class="\1" aria-label="Dodatno uz tekst"', telo)
    put = "" if ime_fajla == "index.html" else ime_fajla
    kanon = SAJT_URL + "/" + PREFIKS[pismo] + put
    godina = date.today().year
    return f"""<!doctype html>
<html lang="{LANG[pismo]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{('<meta http-equiv="origin-trial" content="' + WEBMCP_OT + '">' + chr(10)) if WEBMCP_OT else ""}{('<base href="/' + PREFIKS[pismo] + '">' + chr(10) + '<meta name="robots" content="noindex">' + chr(10)) if ime_fajla == "404.html" or meta.get("greska") else ""}{('<meta name="robots" content="noindex">' + chr(10)) if (meta.get("noindex") or not INDEKSIRANJE or ime_fajla in BEZ_INDEKSA) and not (ime_fajla == "404.html" or meta.get("greska")) else ""}<title>{pun_naslov}</title>
<meta name="description" content="{html.escape(opis)}">
<meta property="og:title" content="{naslov if ime_fajla != "index.html" else html.escape(pun_naslov)}">
<meta property="og:description" content="{html.escape(opis)}">
<meta property="og:type" content="{"article" if meta.get("tip") == "clanak" else "website"}">
<meta property="og:site_name" content="ORS">
<meta property="og:url" content="{kanon}" data-ors-meta>
<meta property="og:image" content="{SAJT_URL}/{meta["og_slika"] if meta.get("og_slika") else "static/img/og-" + pismo + ".jpg"}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(naslov) if meta.get("og_slika") else OG_ALT[pismo]}">
<meta property="og:locale" content="{'en_US' if en else 'sr_RS'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="author" content="Udruženje obolelih od reumatskih bolesti Srbije">
<meta name="theme-color" content="#B8188A">
<script>{TEMA_SKRIPTA}</script>
<link rel="canonical" href="{kanon}">
<link rel="alternate" hreflang="sr-Cyrl" href="{SAJT_URL}/{PREFIKS['cir']}{put}">
<link rel="alternate" hreflang="sr-Latn" href="{SAJT_URL}/{PREFIKS['lat']}{put}">
<link rel="alternate" hreflang="en" href="{SAJT_URL}/{PREFIKS['en']}{put}">
<link rel="alternate" hreflang="x-default" href="{SAJT_URL}/{PREFIKS[GLAVNO]}{put}">
<link rel="icon" href="{root}static/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}static/img/apple-touch-icon.png">
<link rel="manifest" href="{root}manifest.webmanifest">
<link rel="alternate" type="application/rss+xml" title="ORS vesti" href="rss.xml">
<style>html{{visibility:hidden;background:#fff;animation:ors-prikazi 0s 3s forwards}}html[data-tema=tamna]{{background:#0d1117}}@keyframes ors-prikazi{{to{{visibility:visible}}}}</style>
<link rel="stylesheet" href="{root}static/css/style.css?v={VERZIJA['css']}">
{json_ld() if meta.get("tip") == "pocetna" or ime_fajla in ("o-nama.html", "kontakt.html") else ""}{strukturirani_podaci(meta, ime_fajla, pismo, telo)}</head>
<body>
<svg class="vid-filteri" aria-hidden="true" focusable="false" width="0" height="0"><filter id="vid-crveno-zelena"><feColorMatrix type="matrix" values="1 0 0 0 0 0.1628 0.725 0.1122 0 0 0.4547 -0.6454 1.1907 0 0 0 0 0 1 0"/></filter><filter id="vid-plavo-zuta"><feColorMatrix type="matrix" values="0.7412 -0.4072 0.666 0 0 0.0751 0.5852 0.3397 0 0 0 0 1 0 0 0 0 0 1 0"/></filter></svg>
<a class="skip" href="#sadrzaj">Preskoči na sadržaj</a>
<div class="topbar" role="region" aria-label="Brza pomoć i podešavanja"><div class="wrap">
  <span class="helper-tel"><span class="sakrij-mob">Pitajte helpera:</span> <a href="tel:+381603344692" data-notr>060 33 44 692</a></span>
  <div class="alati">
    <button type="button" class="izlaz-citanja" data-citanje-izlaz>Izađi iz režima čitanja</button>
    <button type="button" class="prikaz-dugme" aria-haspopup="dialog" aria-controls="prikaz-prozor" aria-expanded="false" aria-label="Prikaz i pristupačnost">{IKONA_PRISTUPACNOST}<span class="sakrij-mob">Prikaz</span></button>
    {jezik_meni(pismo, linkovi)}
  </div>
</div></div>
{PRIKAZ_PROZOR}
<header class="zaglavlje"><div class="wrap">
  {logo(root)}
  <button class="meni-dugme" type="button" aria-expanded="false" aria-controls="glavni-meni"><span class="crte" aria-hidden="true"></span> Meni</button>
  <nav class="glavni-meni" id="glavni-meni" aria-label="Glavni meni">
    <ul>{stavke}</ul>
    <div class="cta-mob"><a class="dugme dugme-roze" href="clanstvo.html">Učlani se</a><a class="dugme dugme-obrub" href="donacije.html">Podrži nas</a><a class="dugme dugme-obrub" href="kontakt.html">Kontakt</a></div>
  </nav>
  <a class="trazi-dugme" href="pretraga.html">{OCTICONS["lupa"]}<span class="trazi-tekst">Pretraga</span></a>
  <div class="cta"><a class="podrzi-link" href="donacije.html">{OCTICONS["srce16"]}Podrži nas</a><a class="dugme dugme-roze dugme-mali" href="clanstvo.html">Učlani se</a></div>
</div>
</header>
<dialog class="pretraga-prozor" id="zaglavlje-pretraga" aria-labelledby="pp-naslov">
  <form role="search" action="pretraga.html"{WEBMCP_PRETRAGA}>
    <h2 id="pp-naslov" class="vidljivo-samo-citacu">Pretraga sajta</h2>
    <label for="zaglavlje-trazi" class="pp-oznaka">Pretražite sajt</label>
    <div class="pp-polje">{OCTICONS["lupa"]}<input id="zaglavlje-trazi" name="q" type="search" toolparamdescription="Search terms in Serbian (Latin or Cyrillic) or English, e.g. lupus, metotreksat, helper" autocomplete="off" spellcheck="false" data-indeks="pretraga.json" placeholder="npr. lupus, metotreksat, helper" role="combobox" aria-expanded="false" aria-autocomplete="list" aria-controls="zaglavlje-rezultati" aria-describedby="zaglavlje-pomoc"><button type="button" class="pp-zatvori" data-zatvori aria-label="Zatvori pretragu"><span aria-hidden="true" data-notr>Esc</span></button></div>
    <p id="zaglavlje-status" class="vidljivo-samo-citacu" aria-live="polite"></p>
    <ul id="zaglavlje-rezultati" class="pp-rezultati" role="listbox" aria-label="Predlozi" hidden></ul>
    {predlozi_pretrage()}
    <div class="pp-dno"><p id="zaglavlje-pomoc" class="pp-pomoc">Radi i na ćirilici i na latinici. <span class="pp-tasteri"><kbd>↑</kbd><kbd>↓</kbd> kretanje, <kbd data-notr>Enter</kbd> otvara, <kbd data-notr>Esc</kbd> zatvara</span></p><button type="button" class="link-dugme pp-obrisi" id="zaglavlje-obrisi" hidden>Obriši skorije pretrage</button><a id="zaglavlje-svi" data-osnova="pretraga.html" href="pretraga.html" hidden>Svi rezultati</a></div>
  </form>
</dialog>
<main id="sadrzaj">
{zaglavlje_str}
{telo}
{deli_ispod(telo, ime_fajla, meta)}{medicinska_napomena(ime_fajla)}{pomogla_html(ime_fajla, meta)}</main>
<footer class="podnozje"><div class="wrap">
  {BILTEN_PODNOZJE}
  <div class="kolone">
    <div>
      {logo(root)}
      <p>Nestranačko, nevladino i neprofitno udruženje osnovano 2007. godine. Član <a href="https://www.eular.org/">EULAR-a</a> i osnivač <a href="http://www.agora-platform.eu/">AGORA-e</a>.</p>
      <h2 class="mreze-naslov">Pratite nas</h2>
      {mreze_html("mreze mreze-podnozje")}
    </div>
    <div><h2>Za pacijente</h2><ul>
      <li><a href="nova-dijagnoza.html">Tek ste dobili dijagnozu?</a></li>
      <li><a href="bolesti.html">Reumatske bolesti A–Ž</a></li>
      <li><a href="lekovi.html">Lekovi i terapije</a></li>
      <li><a href="materijali.html">Brošure i materijali</a></li>
      <li><a href="mobilna-aplikacija.html">Mobilna aplikacija</a></li>
      <li><a href="prava-pacijenata.html">Prava pacijenata</a></li>
      <li><a href="cesta-pitanja.html">Najčešća pitanja</a></li>
      <li><a href="recnik.html">Rečnik pojmova</a></li>
      <li><a href="tema-saveti.html">Saveti za svaki dan</a></li></ul></div>
    <div><h2>Podrška</h2><ul>
      <li><a href="podrska.html#helperi">Razgovarajte sa helperom</a></li>
      <li><a href="podrska.html#grupe">Grupe po bolestima</a></li>
      <li><a href="podrska.html#psiholoski-kutak">Psihološki kutak</a></li>
      <li><a href="podrska.html#kurs-samopomoci">Kurs samopomoći</a></li>
      <li><a href="podrska.html#vezbe">Vežbe za članove</a></li>
      <li><a href="price-clanova.html">Priče članova</a></li></ul></div>
    <div><h2>Udruženje</h2><ul>
      <li><a href="o-nama.html">O nama</a></li>
      <li><a href="clanstvo.html">Članstvo</a></li>
      <li><a href="donacije.html">Podrži nas</a></li>
      <li><a href="volontiranje.html">Volontiranje</a></li>
      <li><a href="za-partnere.html">Za kompanije i partnere</a></li>
      <li><a href="projekti.html">Projekti</a></li>
      <li><a href="o-nama.html#izvestaji">Izveštaji o radu</a></li>
      <li><a href="kontakt.html#podruznice">Podružnice</a></li>
      <li><a href="za-medije.html">Za medije</a></li></ul></div>
    <div><h2>Vesti i događaji</h2><ul>
      <li><a href="dogadjaji.html">Kalendar događaja</a></li>
      <li><a href="vesti.html">Najnovije vesti</a></li>
      <li><a href="arhiva.html">Arhiva od 2015.</a></li>
      <li><a href="novo-na-sajtu.html">Novo na sajtu</a></li>
      <li><a href="galerija.html">Galerija</a></li>
      <li><a href="tema-kongres.html">Kongres UReS/ORS</a></li>
      <li><a href="tema-eular.html">EULAR i Evropa</a></li></ul></div>
    <div><h2>Korisni linkovi</h2><ul>
      <li><a href="https://www.ures.org.rs/">Udruženje reumatologa Srbije (UReS)</a></li>
      <li><a href="https://www.rfzo.rs/">Republički fond za zdravstveno osiguranje</a></li>
      <li><a href="https://www.alims.gov.rs/">Agencija za lekove i medicinska sredstva</a></li>
      <li><a href="https://www.eular.org/" data-notr>EULAR</a></li>
      <li><a href="http://www.agora-platform.eu/" data-notr>AGORA</a></li>
      <li><a href="https://www.lupus-europe.org/" data-notr>Lupus Europe</a></li>
      <li><a href="https://www.reumatologija.rs/" rel="noopener" data-notr>reumatologija.rs</a></li></ul></div>
    <div><h2>Kontakt</h2><ul>
      <li><a class="mejl" href="mailto:udruzenje@ors.rs">udruzenje@ors.rs</a></li>
      <li>Helper Beograd: <a href="tel:+381603344692" data-notr>060 33 44 692</a></li>
      <li>Institut za reumatologiju, Resavska 69, Beograd</li>
      <li><a href="kontakt.html">Svi kontakti</a></li>
      <li class="hitno">Hitna pomoć: <a href="tel:194" data-notr>194</a></li></ul></div>
  </div>
  <div class="dno">
    <div class="podnozje-alati"><button type="button" class="prikaz-dugme" aria-haspopup="dialog" aria-controls="prikaz-prozor" aria-expanded="false">{IKONA_PRISTUPACNOST}<span>Prikaz i pristupačnost</span></button>{jezik_meni(pismo, linkovi).replace('<details class="jezik">', '<details class="jezik jezik-gore">', 1)}<span class="podnozje-pomoc"><button type="button" class="link-dugme instaliraj-dugme" data-instaliraj hidden>Instalirajte ORS na telefon</button><a class="prijava-problema" data-prijava-problem href="mailto:udruzenje@ors.rs?subject=Problem%20sa%20pristupa%C4%8Dno%C5%A1%C4%87u%20sajta">Nešto ne mogu da pročitam</a></span></div>
    <span>© {godina} Udruženje obolelih od reumatskih bolesti Srbije</span>{'<span data-notr>English pages are machine translated from Serbian. The Serbian version is authoritative.</span>' if en else ''}
    <span><a href="privatnost.html">Privatnost</a> · <a href="pristupacnost.html">Pristupačnost</a>{' · <button type="button" class="link-dugme" data-kol="otvori">Kolačići</button>' if (GA_ID or PRIKAZI_KOLACICE) else ''}</span>
  </div>
</div></footer>
{PRIJAVA_PROBLEMA}{KOL_TRAKA if (GA_ID or PRIKAZI_KOLACICE) else ''}<a class="poziv-helper" data-ors-poziv href="tel:+381603344692" aria-label="Pozovite helpera: 060 33 44 692">{OCTICONS["telefon24"]}</a>
<script src="{root}static/js/site.js?v={VERZIJA['js']}" defer{(' data-ga="%s"' % GA_ID) if GA_ID else ''}{(' data-obrasci="%s"' % OBRASCI_URL) if OBRASCI_URL else ''}{(' data-turnstile="%s"' % TURNSTILE_SITEKEY) if TURNSTILE_SITEKEY else ''}{(' data-cf-analitika="%s"' % CF_ANALITIKA_TOKEN) if CF_ANALITIKA_TOKEN else ''}></script>
</body>
</html>
"""

# ---------------------------------------------------------------- podaci
def ucitaj(ime):
    with open(os.path.join(SRC, "podaci", ime), encoding="utf-8") as f:
        return iz_cms(ime, json.load(f))  # {"sr", "en"} iz CMS-a -> [sr, en] (cms_podaci.py)


def danas_beograd():
    try:
        from zoneinfo import ZoneInfo
        from datetime import datetime
        return datetime.now(ZoneInfo("Europe/Belgrade")).date().isoformat()
    except Exception:
        return date.today().isoformat()


def ucitaj_clanke():
    """Svi članci iz src/podaci/clanci/<id>.json, najnoviji prvi (po datumu, pa po broju).
    Slike koje CMS upiše kao /static/ors-slike/... vraćaju se u oblik sa kojim radi ostatak build-a.
    Zakazana objava: članak sa budućim datumom se ne prikazuje do tog dana (objava se pokreće svake noći);
    na probnoj adresi (ORS_NACRT=1) vide se i zakazani."""
    fasc = os.path.join(SRC, "podaci", "clanci")
    out, vidjeni = [], {}
    danas = danas_beograd()
    nacrt = os.environ.get("ORS_NACRT") == "1"
    for ime in os.listdir(fasc):
        if not ime.endswith(".json"):
            continue
        with open(os.path.join(fasc, ime), encoding="utf-8") as f:
            a = json.load(f)
        if a.get("id") in (None, ""):   # nov članak iz CMS-a; broj mu dodeljuje alati/brojevi-clanaka.py
            print("Članak %s još nema broj (pokrenite python3 alati/brojevi-clanaka.py), preskačem ga." % ime)
            continue
        if a["id"] in vidjeni:
            sys.exit("Članak broj %d postoji dva puta: %s i %s" % (a["id"], vidjeni[a["id"]], ime))
        vidjeni[a["id"]] = ime
        if not nacrt and str(a.get("datum", "")) > danas:
            continue
        a["id"] = int(a["id"])
        a["teme"] = a.get("teme") or ["vesti"]
        if a.get("slika"):
            a["slika"] = _cms_put(a["slika"])
        a["html"] = re.sub(r'src="/?static/ors-slike/([^"]+)"', r'src="{{ORS-SLIKA:\1}}"', a.get("html") or "")
        a["html"] = re.sub(r'(href|src)="/(static/[^"]+)"', r'\1="{{ROOT}}\2"', a["html"])
        if not a.get("izvod"):
            t = re.sub(r"\s+", " ", _bez_html(a["html"])).strip()
            a["izvod"] = t if len(t) <= 200 else t[:200].rsplit(" ", 1)[0] + "…"
        out.append(a)
    return sorted(out, key=lambda a: (a["datum"], a["id"]), reverse=True)


def _bez_sudara(p):
    """Mac i Windows ne razlikuju velika i mala slova: 'Image-1.webp' i 'image-1.webp' bi se pregazile.
    Fajl sa velikim slovima čuva se kao 'Image-1-V.webp'."""
    d, ime = os.path.split(p)
    st, ext = os.path.splitext(ime)
    v = os.path.join(d, st + "-V" + ext) if d else st + "-V" + ext
    return v if st != st.lower() and os.path.exists(os.path.join(STATIC, "ors-slike", unquote(v))) else p


def _cms_put(put):
    """Pages CMS čuva putanju kao /static/ors-slike/...; generator radi sa putanjom unutar ors-slike/."""
    if put and not put.startswith("http"):
        put = re.sub(r"^/?static/ors-slike/", "", put)
    return put


def slika(put):
    put = _cms_put(put)
    if not put:
        return ""
    if put.startswith("/") and not put.startswith("//"):
        put = put.lstrip("/")   # Pages CMS upisuje putanju sa kosom crtom
    if put.startswith("http"):
        return put
    if LOKALNE_SLIKE:
        webp = os.path.splitext(put)[0] + ".webp"
        for p in (_bez_sudara(webp), _bez_sudara(put)):
            if os.path.exists(os.path.join(STATIC, "ors-slike", unquote(p))):
                return "{{ROOT}}static/ors-slike/" + p
    return "https://www.ors.rs/storage/" + put


OG_SLIKE = {}   # ime fajla -> izvorna slika; pravi se na kraju build-a u dist/static/og/


def je_znak(put):
    """Vektorski znak/logo (SVG): na karticama se prikazuje ceo, sa praznim prostorom oko njega (klasa slika-znak)."""
    return str(put or "").split("?")[0].lower().endswith(".svg")


def raster_za(put):
    """Za SVG vraća PNG iste putanje (ako postoji), za mejl i sliku za deljenje; inače put."""
    if je_znak(put):
        png = os.path.splitext(put)[0] + ".png"
        if os.path.exists(os.path.join(STATIC, "ors-slike", unquote(png.lstrip("/").replace("static/ors-slike/", "", 1)))):
            return png
    return put


def _dovoljno_velika(pun, w_min=600, h_min=315):
    try:
        from PIL import Image
        with Image.open(pun) as im:
            return im.width >= w_min and im.height >= h_min
    except Exception:
        return False


def lokalna_slika(put):
    """Putanja do fajla naslovne slike vesti na disku (WebP ako postoji, za SVG znak njegov PNG); None ako je nema."""
    put = raster_za(_cms_put(put))
    if not put or put.startswith("http") or not LOKALNE_SLIKE:
        return None
    for p in (_bez_sudara(os.path.splitext(put)[0] + ".webp"), _bez_sudara(put)):
        pun = os.path.join(STATIC, "ors-slike", unquote(p))
        if os.path.exists(pun):
            return pun
    return None


def og_slika_za(id_vesti, put):
    """Adresa naslovne fotografije za deljenje (1200×630) ako je izvorna slika dovoljno velika; inače None (ostaje opšta slika)."""
    pun = lokalna_slika(put)
    if not pun or not _dovoljno_velika(pun):   # premala slika: ostaje opšta slika (inače bi og:image vodio na nepostojeći fajl)
        return None
    OG_SLIKE["vest-%s.jpg" % id_vesti] = pun
    return "static/og/vest-%s.jpg" % id_vesti


def og_iz_tela(ime, telo):
    """Slika za deljenje (1200×630) za stranice bez naslovne fotografije: prva veća slika iz teksta.
    Položena slika se seče na 1200×630, a uspravna (npr. naslovna strana brošure) stavlja se na svetloroze podlogu."""
    if ime.startswith("tema-") or ime in ("arhiva.html", "vesti.html", "materijali.html", "dogadjaji.html", "listici.html"):
        return None   # liste vesti i materijala: prva slika pripada nekoj vesti, ne stranici
    uspravna_ok = ime.startswith(("vodic-", "aplikacija-", "mobilna-aplikacija"))
    try:
        from PIL import Image
    except ImportError:
        return None
    for put in re.findall(r'<img\b[^>]*?\ssrc="(?:\{\{ROOT\}\})?(static/(?:img|ors-slike)/[^"?]+\.(?:jpe?g|png|webp))', telo):
        if re.search(r"/(zastave|ikone|ips|partneri|logo|ilustracije)/|avatar|-640\.|-720\.", put) or ("/brosure/" in put and not uspravna_ok):
            continue
        pun = os.path.join(KOREN, unquote(put))
        if not os.path.exists(pun):
            continue
        try:
            with Image.open(pun) as im:
                w, h = im.size
        except Exception:
            continue
        if w >= 900 and w / h >= 1.3:
            OG_SLIKE["str-%s.jpg" % ime[:-5]] = pun
        elif uspravna_ok and h >= 400 and w / h < 1:
            OG_SLIKE["str-%s.jpg" % ime[:-5]] = (pun, "omot")
        else:
            continue
        return "static/og/str-%s.jpg" % ime[:-5]
    return None


# ---------------------------------------------------------------- SEO dorada (posle prevoda i preslovljavanja)
OPIS_MAKS = 160     # Google u rezultatima prikazuje oko 155–160 znakova opisa
NASLOV_MAKS = 70    # duži naslov gubi dodatak „ | ORS“, da se u rezultatu vidi ceo naslov teksta


def _skrati(t, n=OPIS_MAKS):
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= n:
        return t
    t = t[:n - 1]
    t = t[:t.rfind(" ")] if " " in t[n // 2:] else t
    return t.rstrip(" ,;:–—-") + "…"


# Kratki opisi tema i galerija (npr. „Fotografije: Kongres EULAR 2024.“) dobijaju rečenicu o tome šta je na stranici
DOPUNA_OPISA = {
    "tema-": {"lat": "Vesti, izveštaji i tekstovi Udruženja obolelih od reumatskih bolesti Srbije na ovu temu.",
              "en": "News, reports and articles on this topic from the Association of People with Rheumatic Diseases of Serbia."},
    "galerija-": {"lat": "Galerija Udruženja obolelih od reumatskih bolesti Srbije (ORS): ljudi, skupovi i susreti.",
                  "en": "Gallery of the Association of People with Rheumatic Diseases of Serbia (ORS): people, meetings and gatherings."},
}


def seo_dorada(s, ime="", pismo="lat"):
    """Opis (description, og:description) između ~70 i 160 znakova; predug naslov bez „ | ORS“."""
    dopuna = next((v for k, v in DOPUNA_OPISA.items() if ime.startswith(k)), None)
    def opis(m):
        t = re.sub(r"\s+", " ", html.unescape(m.group(2))).strip()
        if dopuna and len(t) < 90:
            d = dopuna["en" if pismo == "en" else "lat"]
            t = (t if t[-1:] in ".!?…" else t + ".") + " " + (u_cirilicu(d) if pismo == "cir" else d)
        return m.group(1) + html.escape(_skrati(t), quote=True) + '"'
    s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")([^"]*)"', opis, s)
    def naslov(m):
        t = html.unescape(m.group(1))
        for kraj in (" | ORS", " | ОРС"):
            if t.endswith(kraj) and len(t) > NASLOV_MAKS:
                return "<title>%s</title>" % html.escape(t[:-len(kraj)], quote=False)
        return m.group(0)
    return re.sub(r"<title>(.*?)</title>", naslov, s, count=1)


DODATAK_TEMA = {"lat": "tekstovi", "cir": "текстови", "en": "articles"}


def razlikuj_naslove(naslovi_jezik):
    """Dve stranice sa istim naslovom (npr. stranica „Psihološki kutak“ i tema „Psihološki kutak“, ili brošura i stara
    vest o njoj) dobijaju razliku u <title>: tema dodaje „tekstovi“, stara vest godinu objave."""
    godine = {"vest-%d.html" % a["id"]: a["datum"][:4] for a in ARHIVA}
    n = 0
    for pismo, mapa in naslovi_jezik.items():
        for naslov, imena in mapa.items():
            if len(imena) < 2:
                continue
            for ime in imena:
                if ime.startswith("tema-"):
                    dodatak = ": " + DODATAK_TEMA[pismo]
                elif ime in godine:
                    dodatak = " (%s)" % godine[ime]
                else:
                    continue
                put = os.path.join(DIST, PREFIKS[pismo], ime)
                with open(put, encoding="utf-8") as f:
                    s = f.read()
                kraj = next((k for k in (" | ORS", " | ОРС") if naslov.endswith(k)), "")
                osnova = naslov[:-len(kraj)] if kraj else naslov
                s = s.replace("<title>%s</title>" % naslov, "<title>%s%s%s</title>" % (osnova, dodatak, kraj), 1)
                s = re.sub(r'(<meta property="og:title" content=")([^"]*)"', lambda m: m.group(1) + m.group(2) + html.escape(dodatak) + '"', s, count=1)
                with open(put, "w", encoding="utf-8") as f:
                    f.write(s)
                n += 1
    return n


def razlikuj_opise(opisi_jezik):
    """Isti opis na više stranica (npr. ista pozivnica objavljena više godina): opis počinje naslovom stranice."""
    for pismo, mapa in opisi_jezik.items():
        for opis, imena in mapa.items():
            if len(imena) < 2 or not opis:
                continue
            for ime in imena:
                put = os.path.join(DIST, PREFIKS[pismo], ime)
                with open(put, encoding="utf-8") as f:
                    s = f.read()
                naslov = re.sub(r" \| (ORS|ОРС)$", "", html.unescape(re.search(r"<title>(.*?)</title>", s).group(1)))
                if naslov[:40] in html.unescape(opis):
                    continue
                nov = html.escape(_skrati(naslov.rstrip(".") + ". " + html.unescape(opis)), quote=True)
                s = s.replace('<meta name="description" content="%s"' % opis, '<meta name="description" content="%s"' % nov, 1)
                s = s.replace('<meta property="og:description" content="%s"' % opis, '<meta property="og:description" content="%s"' % nov, 1)
                with open(put, "w", encoding="utf-8") as f:
                    f.write(s)


def git_izmene():
    """Datum poslednje izmene svakog izvornog fajla iz istorije repozitorijuma (za <lastmod> u sitemap-u)."""
    import subprocess
    try:
        izlaz = subprocess.run(["git", "log", "--format=@@%cs", "--name-only", "--", "src"], cwd=KOREN,
                               capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return {}
    izmene, datum = {}, None
    for red in izlaz.splitlines():
        if red.startswith("@@"):
            datum = red[2:]
        elif red.strip() and datum:
            izmene.setdefault(red.strip(), datum)
    return izmene


def poslednja_izmena(ime, meta, izmene):
    """Stvarni datum poslednje izmene stranice: datum vesti ili poslednja izmena njenog izvora. Bez pouzdanog
    podatka vraća None (bolje bez <lastmod> nego današnji datum na svakoj stranici posle svake objave)."""
    if ime.startswith("vest-"):
        return (meta.get("datum") or "")[:10] or None
    kor = ime[:-5]
    izvori = ["src/stranice/" + ime, "src/podaci/stranice/%s.json" % kor]
    if ime.startswith("bolest-"):
        izvori.append("src/podaci/bolesti.json")
    elif ime.startswith("lek-") or ime == "lekovi.html":
        izvori.append("src/podaci/lekovi.json")
    elif ime.startswith("galerija"):
        izvori.append("src/podaci/galerija.json")
    elif ime in ("dogadjaji.html",):
        izvori.append("src/podaci/dogadjaji.json")
    elif ime in ("recnik.html",):
        izvori.append("src/podaci/recnik.json")
    datumi = [izmene[x] for x in izvori if x in izmene]
    if meta.get("datum"):
        datumi.append(meta["datum"][:10])
    return max(datumi) if datumi else None


LLMS_GRUPE = [
    # (naslov lat, naslov en, stranice; „*“ = sve stranice sa tim početkom, po abecedi)
    ("Osnovno", "Start here", ["index.html", "nova-dijagnoza.html", "cesta-pitanja.html", "kontakt.html", "o-nama.html", "lako-za-citanje.html"]),
    ("Reumatske bolesti", "Rheumatic diseases", ["bolesti.html", "bolest-*", "bol-u-*", "sindrom-karpalnog-tunela.html", "dijagnoza-*", "recnik.html"]),
    ("Lekovi i terapije", "Medicines and treatment", ["lekovi.html", "lek-*"]),
    ("Vodiči (brošure kao tekst)", "Guides (brochures as web pages)", ["tema-brosure.html", "vodic-*"]),
    ("Podrška i članstvo", "Support and membership", ["podrska.html", "podrska-*", "vezbe-uz-video.html", "clanstvo.html", "clanstvo-*", "dogadjaji.html", "price-clanova.html", "volontiranje.html"]),
    ("Podržite udruženje", "Support the association", ["donacije.html", "za-partnere.html"]),
    ("Vesti", "News", ["vesti.html", "arhiva.html", "projekti.html"]),
    ("Optional", "Optional", ["o-nama-*", "za-medije.html", "galerija.html", "privatnost.html", "pristupacnost.html"]),
]


def napravi_llms_txt():
    """llms.txt (llmstxt.org): kratak spisak najvažnijih stranica za AI asistente i agente, u Markdown-u.
    /llms.txt je na latinici i vodi na /lat/ stranice, /en/llms.txt na engleskom. Naslovi i opisi se uzimaju iz
    gotovih stranica (<title>, meta description), pa prate CMS. Odeljak „Optional“ agent sme da preskoči."""
    def podaci(put):
        try:
            with open(put, encoding="utf-8") as f:
                h = f.read(20000)
        except OSError:
            return None
        if 'name="robots" content="noindex"' in h and INDEKSIRANJE:
            return None
        t = re.search(r"<title>(.*?)</title>", h, re.S)
        o = re.search(r'<meta name="description" content="([^"]*)"', h)
        naslov = html.unescape(t.group(1)).replace(" | ORS", "").strip() if t else ""
        return naslov, html.unescape(o.group(1)).strip() if o else ""
    tekst = {
        "lat": ("# ORS – Udruženje obolelih od reumatskih bolesti Srbije",
                "> Udruženje pacijenata sa reumatskim bolestima iz Srbije, osnovano 2007. Sajt objašnjava bolesti i lekove razumljivim jezikom, "
                "povezuje ljude sa helperima (pacijentima koji pomažu drugim pacijentima) i najavljuje predavanja i vežbe.",
                "Sadržaj je informativan i ne zamenjuje savet lekara. Helperi: telefon +381 60 33 44 692, e-pošta udruzenje@ors.rs. "
                "Sajt postoji i na ćirilici (%s/) i na engleskom (%s/en/, spisak: %s/en/llms.txt). Nove vesti: %s/lat/rss.xml" % (SAJT_URL, SAJT_URL, SAJT_URL, SAJT_URL)),
        "en": ("# ORS – Association of People with Rheumatic Diseases of Serbia",
               "> A patient association for people with rheumatic diseases in Serbia, founded in 2007. The site explains diseases and medicines "
               "in plain language, connects people with helpers (patients who support other patients) and lists lectures and exercise classes.",
               "The content is for information and does not replace medical advice. Helpers: phone +381 60 33 44 692, e-mail udruzenje@ors.rs. "
               "Most news articles are in Serbian only (%s/lat/). News feed: %s/en/rss.xml" % (SAJT_URL, SAJT_URL)),
    }
    for pismo, (naslov, sazetak, uvod) in tekst.items():
        osnova = os.path.join(DIST, PREFIKS[pismo])
        sve = sorted(f for f in os.listdir(osnova) if f.endswith(".html"))
        redovi = [naslov, "", sazetak, "", uvod]
        for g_lat, g_en, stranice in LLMS_GRUPE:
            stavke = []
            for st in stranice:
                for ime in ([f for f in sve if f.startswith(st[:-1])] if st.endswith("*") else [st]):
                    d = podaci(os.path.join(osnova, ime))
                    if d and d[0]:
                        url = "%s/%s%s" % (SAJT_URL, PREFIKS[pismo], "" if ime == "index.html" else ime)
                        stavke.append("- [%s](%s)%s" % (d[0], url, ": " + d[1] if d[1] else ""))
            if stavke:
                redovi += ["", "## " + (g_en if pismo == "en" else g_lat), ""] + stavke
        with open(os.path.join(osnova if pismo == "en" else DIST, "llms.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(redovi) + "\n")


def napravi_og_slike():
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return 0
    n = 0
    os.makedirs(os.path.join(DIST, "static", "og"), exist_ok=True)
    for ime, izvor in OG_SLIKE.items():
        try:
            omot = isinstance(izvor, tuple)
            im = ImageOps.exif_transpose(Image.open(izvor[0] if omot else izvor)).convert("RGB")
            if omot:   # uspravna naslovna strana brošure na svetloroze podlozi (boja --color-pink-0)
                im.thumbnail((1200, 560), Image.LANCZOS)
                podloga = Image.new("RGB", (1200, 630), "#FBEAF4")
                podloga.paste(im, ((1200 - im.width) // 2, (630 - im.height) // 2))
                im = podloga
            elif im.width < 600 or im.height < 315:
                continue
            else:
                im = ImageOps.fit(im, (1200, 630), Image.LANCZOS, centering=(0.5, 0.35))
            im.save(os.path.join(DIST, "static", "og", ime), "JPEG", quality=80, optimize=True, progressive=True)
            n += 1
        except Exception:
            pass
    return n


def mala_slika(put, sirina=800):
    """Umanjena WebP kopija (static/ors-slike/_male/) za kartice; pravi se pri prvom build-u ako postoji Pillow."""
    put = _cms_put(put)
    if not put or put.startswith("http") or not LOKALNE_SLIKE or je_znak(put):
        return slika(put)
    izvor = None
    for p in (_bez_sudara(os.path.splitext(put)[0] + ".webp"), _bez_sudara(put)):
        if os.path.exists(os.path.join(STATIC, "ors-slike", unquote(p))):
            izvor = p
            break
    if not izvor:
        return slika(put)
    mala = "_male/" + os.path.splitext(izvor)[0] + ".webp"
    cilj = os.path.join(STATIC, "ors-slike", unquote(mala))
    if not os.path.exists(cilj):
        try:
            from PIL import Image, ImageOps
            im = ImageOps.exif_transpose(Image.open(os.path.join(STATIC, "ors-slike", unquote(izvor))))
            im = im.convert("RGB")
            if im.width > sirina:
                im = im.resize((sirina, round(im.height * sirina / im.width)), Image.LANCZOS)
            os.makedirs(os.path.dirname(cilj), exist_ok=True)
            im.save(cilj, "WEBP", quality=74, method=6)
        except Exception:
            return slika(put)
    return "{{ROOT}}static/ors-slike/" + mala


def _gal_slika(put, sirina, opis=""):
    from PIL import Image
    m = mala_slika(put, sirina)
    lok = os.path.join(STATIC, unquote(m.replace("{{ROOT}}static/", ""))) if m.startswith("{{ROOT}}static/") else None
    w, h = Image.open(lok).size if lok and os.path.exists(lok) else (sirina, round(sirina * .75))
    return m, w, h, html.escape(SLIKE_ALT.get(_cms_put(put), opis), quote=True)


VELIKA = 2400   # najduža strana fotografije u punoj veličini (galerija)


def velika_slika(put):
    """Fotografija u punoj veličini za galeriju. Velike fotografije iz CMS-a (npr. JPG sa telefona od 4000 px)
    pri objavi se smanjuju na najviše VELIKA px i pretvaraju u WebP (static/ors-slike/_velike/); original ostaje."""
    s = slika(put)
    if not s.startswith("{{ROOT}}static/ors-slike/"):
        return s
    izvor = s[len("{{ROOT}}static/ors-slike/"):]
    lok = os.path.join(STATIC, "ors-slike", unquote(izvor))
    try:
        from PIL import Image, ImageOps
        im = Image.open(lok)
        if izvor.endswith(".webp") and max(im.size) <= VELIKA:
            return s
        velika = "_velike/" + os.path.splitext(izvor)[0] + ".webp"
        cilj = os.path.join(STATIC, "ors-slike", unquote(velika))
        if not os.path.exists(cilj):
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((VELIKA, VELIKA), Image.LANCZOS)
            os.makedirs(os.path.dirname(cilj), exist_ok=True)
            im.save(cilj, "WEBP", quality=80, method=6)
        return "{{ROOT}}static/ors-slike/" + velika
    except Exception:
        return s


GAL_PROZOR = """<dialog class="galerija-prozor" id="galerija-prozor" aria-label="Fotografija">
  <figure><img alt=""><figcaption></figcaption></figure>
  <div class="galerija-kontrole">
    <button type="button" class="dugme dugme-obrub dugme-mali" data-g="-1">Prethodna</button>
    <span class="galerija-broj" aria-live="polite"></span>
    <button type="button" class="dugme dugme-obrub dugme-mali" data-g="1">Sledeća</button>
    <button type="button" class="dugme dugme-roze dugme-mali" data-g="0">Zatvori</button>
  </div>
</dialog>"""


# Vrste događaja u Galeriji (polje „vrsta“ u galerija.json; filter na stranici Galerija)
VRSTE_GALERIJE = [("kongres", "Kongresi i konferencije", "Congresses and conferences"),
                  ("dan", "Svetski dani", "World days"),
                  ("skup", "Skupovi i proslave", "Gatherings and celebrations")]
GAL_TRAKA_BROJ = 6   # najnoviji događaji u horizontalnom nizu na vrhu Galerije


def _broj_fotografija(n):
    return "%d %s" % (n, "fotografija" if n % 10 == 1 and n % 100 != 11 else ("fotografije" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "fotografija"))


def _gal_godina(d):
    m = re.search(r"(19|20)\d\d", d.get("datum", ""))
    return m.group(0) if m else ""


def _gal_vrsta(d):
    return d.get("vrsta") if d.get("vrsta") in [v[0] for v in VRSTE_GALERIJE] else "skup"


def _gal_kartica(d, sirina=800):
    """Kartica događaja (naslovna 3:2, datum, broj fotografija, naslov) za niz i za arhivu."""
    put = d.get("naslovna") or d.get("istaknuta") or d["slike"][0]
    m, w, h, alt = _gal_slika(put, sirina, _bez_html(d["naslov"]))
    if os.path.exists(os.path.join(STATIC, "img", "galerija", d["slug"] + ".webp")):   # obrađena naslovna 3:2 (alati/naslovne-galerije.py)
        m, w, h = "{{ROOT}}static/img/galerija/%s.webp" % d["slug"], 960, 640
    return ('<a class="gal-kartica" href="galerija-%s.html"><span class="gal-slika"><img src="%s" alt="%s" loading="lazy" decoding="async" width="%d" height="%d"></span>'
            '<span class="gal-datum">%s · %s</span><strong class="gal-naslov">%s</strong></a>'
            % (d["slug"], m, alt, w, h, d["datum"], _broj_fotografija(len(d["slike"])), d["naslov"]))


def galerija_html():
    """Stranica Galerija: najnoviji događaji u horizontalnom nizu (po jedna naslovna fotografija), a ispod
    arhiva svih događaja po godinama, sa filterima po godini i vrsti (site.js „Galerija: filteri“).
    Bez JavaScript-a filteri su skriveni, a arhiva prikazuje sve. Adresa galerija.html?godina=2024&vrsta=dan
    otvara arhivu već filtriranu (link sa stranice događaja)."""
    G = [d for d in ucitaj("galerija.json") if not d.get("bez_galerije")]
    for t in (("Najnoviji događaji", "Latest events"), ("Svi događaji po godinama", "All events by year"),
              ("Godina", "Year"), ("Vrsta događaja", "Type of event"), ("Sve godine", "All years"), ("Sve vrste", "All types"),
              ("Nijedan događaj ne odgovara izabranim filterima.", "No event matches the selected filters."),
              ("Poništi filtere", "Clear filters"), ("Pogledajte sve događaje po godinama", "See all events by year")):
        _par(*t)
    for v in VRSTE_GALERIJE:
        _par(v[1], v[2])
    kartice = "".join("<li>%s</li>" % _gal_kartica(d) for d in G[:GAL_TRAKA_BROJ])
    traka = ('<section class="gal-traka" aria-labelledby="gal-dogadjaji"><div class="gal-zaglavlje"><h2 id="gal-dogadjaji">Najnoviji događaji</h2>'
             '<div class="gal-strelice"><button type="button" class="dugme dugme-obrub dugme-mali" data-gal="-1" aria-controls="gal-niz"><span aria-hidden="true">←</span> Prethodni</button>'
             '<button type="button" class="dugme dugme-obrub dugme-mali" data-gal="1" aria-controls="gal-niz">Sledeći <span aria-hidden="true">→</span></button></div></div>'
             '<div class="gal-niz-okvir" id="gal-niz" role="region" aria-label="Događaji u galeriji, pomerajte strelicama levo i desno" tabindex="0"><ul class="gal-niz">%s</ul></div>'
             '<p class="gal-sve"><a href="#arhiva-dogadjaja">Pogledajte sve događaje po godinama</a></p></section>') % kartice
    godine = []
    for d in G:
        g = _gal_godina(d)
        if g and g not in godine:
            godine.append(g)
    godine.sort(reverse=True)
    vrste = [v for v in VRSTE_GALERIJE if any(_gal_vrsta(d) == v[0] for d in G)]
    dugme = '<button type="button" class="filter-cip" data-%s="%s" aria-pressed="%s">%s</button>'
    f_god = dugme % ("gf-godina", "", "true", "Sve godine") + "".join(dugme % ("gf-godina", g, "false", g) for g in godine)
    f_vrs = dugme % ("gf-vrsta", "", "true", "Sve vrste") + "".join(dugme % ("gf-vrsta", v[0], "false", v[1]) for v in vrste)
    filteri = ('<div class="gal-filteri" data-gal-filteri hidden>'
               '<div class="gal-filter" role="group" aria-labelledby="gf-godina-naslov"><span class="gal-filter-naslov" id="gf-godina-naslov">Godina</span><div class="filter-cipovi">%s</div></div>'
               '<div class="gal-filter" role="group" aria-labelledby="gf-vrsta-naslov"><span class="gal-filter-naslov" id="gf-vrsta-naslov">Vrsta događaja</span><div class="filter-cipovi">%s</div></div>'
               '<p class="gal-filter-stanje" role="status" aria-live="polite" data-gf-stanje></p></div>') % (f_god, f_vrs)
    arhiva = ""
    for g in godine:
        ovde = [d for d in G if _gal_godina(d) == g]
        stavke = "".join('<li data-godina="%s" data-vrsta="%s">%s</li>' % (g, _gal_vrsta(d), _gal_kartica(d, 600)) for d in ovde)
        arhiva += ('<section class="gal-godina" id="godina-%s" data-godina="%s" aria-labelledby="gal-godina-%s"><h3 id="gal-godina-%s">%s <span class="gal-godina-broj">%s</span></h3>'
                   '<ul class="gal-mreza">%s</ul></section>') % (g, g, g, g, g, _broj_dogadjaja(len(ovde)), stavke)
    prazno = ('<div class="prazno gal-prazno" data-gf-prazno hidden><p>Nijedan događaj ne odgovara izabranim filterima.</p>'
              '<button type="button" class="dugme dugme-obrub dugme-mali" data-gf-ponisti>Poništi filtere</button></div>')
    return traka + ('<section class="gal-arhiva" id="arhiva-dogadjaja" aria-labelledby="gal-arhiva-naslov"><h2 id="gal-arhiva-naslov">Svi događaji po godinama</h2>'
                     '%s%s%s</section>') % (filteri, arhiva, prazno)


def _broj_dogadjaja(n):
    if n % 10 == 1 and n % 100 != 11:
        return "%d događaj" % n
    return "%d događaja" % n


def stranice_galerije():
    """Posebna stranica za svaki događaj iz galerija.json (osim onih sa „bez_galerije“: samo na početnoj):
    sve fotografije (prva velika, ostale u mozaiku, sve se otvaraju u punoj veličini), vrsta i godina vode
    na filtriranu arhivu u Galeriji."""
    G = [d for d in ucitaj("galerija.json") if not d.get("bez_galerije")]
    vrste = {v[0]: v[1] for v in VRSTE_GALERIJE}
    for t in (("Pročitajte vest", "Read the news"), ("Svi događaji", "All events"), ("Fotografije", "Photos")):
        _par(*t)
    out = []
    for i, d in enumerate(G):
        prva, ostale = d["slike"][0], d["slike"][1:]
        ime = _bez_html(d["naslov"])
        god, vr = _gal_godina(d), _gal_vrsta(d)
        m, w, h, alt = _gal_slika(prva, 1600, ime + ", fotografija 1")
        telo = '<div class="wrap gal-dogadjaj">'
        vest = '<li><a href="%s">Pročitajte vest</a></li>' % VEST_LINK.get(d["vest"], "arhiva.html") if d.get("vest") else ""
        broj = ("<li>%s</li>" % _broj_fotografija(len(d["slike"]))) if len(d["slike"]) > 1 else ""
        telo += ('<ul class="gal-meta"><li>%s</li>%s<li><a href="galerija.html?vrsta=%s#arhiva-dogadjaja">%s</a></li>%s'
                 '<li><a href="galerija.html?godina=%s#arhiva-dogadjaja">Svi događaji iz %s.</a></li></ul>') % (
            d["datum"], broj, vr, vrste[vr], vest, god, god)
        _par("Svi događaji iz %s." % god, "All events from %s" % god)
        telo += '<figure class="gal-velika"><a href="%s" data-galerija="g"><img src="%s" alt="%s" width="%d" height="%d" decoding="async"></a></figure>' % (velika_slika(prva), m, alt, w, h)
        if ostale:
            telo += '<ul class="gal-mozaik">'
            for j, put in enumerate(ostale, 2):
                m2, w2, h2, alt2 = _gal_slika(put, 900, "%s, fotografija %d" % (ime, j))
                telo += '<li><a href="%s" data-galerija="g"><img src="%s" alt="%s" loading="lazy" decoding="async" width="%d" height="%d"></a></li>' % (velika_slika(put), m2, alt2, w2, h2)
            telo += '</ul>'
        pre, posle = G[i - 1] if i > 0 else None, G[i + 1] if i + 1 < len(G) else None
        telo += '<nav class="gal-dalje" aria-label="Drugi događaji">'
        if pre:
            telo += '<a href="galerija-%s.html"><span>Noviji događaj</span><strong>%s</strong></a>' % (pre["slug"], pre["naslov"])
        if posle:
            telo += '<a class="gal-sledeci" href="galerija-%s.html"><span>Stariji događaj</span><strong>%s</strong></a>' % (posle["slug"], posle["naslov"])
        telo += '</nav></div>' + GAL_PROZOR
        meta = {"naslov": d["naslov"], "meni": "dogadjaji", "mrvice": [("Galerija", "galerija.html")],
                "opis": "Fotografije: %s (%s)." % (_bez_html(d["naslov"]), d["datum"].rstrip(".")),
                "uvod": d.get("opis") or "Fotografije sa događaja. Kliknite na fotografiju da je vidite u punoj veličini."}
        LD_VRSTA["galerija-%s.html" % d["slug"]] = "ImageGallery"   # schema.org: stranica sa fotografijama
        out.append(("galerija-%s.html" % d["slug"], meta, telo))
    return out


SLAJDER_BROJ = 5          # najviše događaja u slajderu na početnoj
SLAJDER_SEKUNDE = 8       # koliko dugo stoji jedan događaj


def _slajd_pomak(k, n, ukupno):
    """Mesto kartice u nizu u odnosu na istaknutu (0 = sredina, -1 levo, 1 desno…)."""
    o = (k - n) % ukupno
    return o - ukupno if o > ukupno / 2 else o


def _istaknuto_slajd(d, i, ukupno):
    """Jedan događaj (kartica) u slajderu na početnoj."""
    from PIL import Image
    put = d.get("naslovna") or d.get("istaknuta") or d["slike"][0]
    m = mala_slika(put, 1200)
    lok = os.path.join(STATIC, unquote(m.replace("{{ROOT}}static/", ""))) if m.startswith("{{ROOT}}static/") else None
    w, h = Image.open(lok).size if lok and os.path.exists(lok) else (1200, 900)
    if os.path.exists(os.path.join(STATIC, "img", "galerija", d["slug"] + ".webp")):   # ista obrađena naslovna 3:2 kao u Galeriji
        m, w, h = "{{ROOT}}static/img/galerija/%s.webp" % d["slug"], 960, 640
    alt = html.escape(SLIKE_ALT.get(_cms_put(put), _bez_html(d["naslov"])), quote=True)
    opis = '<p class="slajd-opis">%s</p>' % d["opis"] if d.get("opis") else ""
    # Skriveni nastavak sa naslovom: inače bi na početnoj bilo više istih linkova („Pročitajte vest“, „Fotografije“),
    # pa čitač ekrana i AI agenti ne bi znali koji link vodi kuda. Naslov je poseban tekst, pa ima isti prevod kao h3.
    uz = '<span class="vidljivo-samo-citacu">–</span><span class="vidljivo-samo-citacu">%s</span>' % d["naslov"]
    vest = ('<a class="dugme dugme-roze dugme-mali" href="{{VEST:%d}}">Pročitajte vest%s</a>' % (d["vest"], uz)) if d.get("vest") else ""
    foto = "" if d.get("bez_galerije") else '<a class="dugme dugme-obrub dugme-mali" href="galerija-%s.html">Fotografije%s</a>' % (d["slug"], uz)
    o = _slajd_pomak(i, 0, ukupno)
    return ('<div class="slajd%s" id="slajd-%d" role="group" aria-labelledby="slajd-%d-naslov" style="--o:%d;--a:%d"%s>'
            '<figure class="slajd-slika"><img src="%s" alt="%s" width="%d" height="%d" %s></figure>'
            '<div class="slajd-tekst"><p class="slajd-datum">%s</p><h3 class="slajd-naslov" id="slajd-%d-naslov">%s</h3>%s'
            '<div class="dugmad">%s%s</div></div>'
            '</div>') % (" aktivan" if i == 0 else (" daleko" if abs(o) == 2 else (" daleko van" if abs(o) > 2 else "")), i + 1, i + 1, o, abs(o), "" if i == 0 else " inert",
                         m, alt, w, h, 'decoding="async"' if i == 0 else 'loading="lazy" decoding="async"',
                         d["datum"], i + 1, d["naslov"], opis, vest, foto)


def istaknuto_html(vesti=()):
    """Početna, „Najnovije iz udruženja“: slajder sa do SLAJDER_BROJ najnovijih događaja (prve stavke u galerija.json), niz kartica:
    istaknuta u sredini, susedne manje i zatamnjene sa strane. Menja se sam na SLAJDER_SEKUNDE; tačkice i
    strelice levo/desno kruže (bez kraja). Staje na miš/fokus i dugmetom Zaustavi (WCAG 2.2.2);
    uz „Smanji pokrete“ ne kreće sam. Bez JavaScript-a niz stoji, najnoviji je u sredini.
    Ispod su tri najnovije vesti kojih nema u slajderu, da se isti događaj ne ponavlja."""
    G = [d for d in ucitaj("galerija.json") if d.get("slike")][:SLAJDER_BROJ]
    slajdovi = "".join(_istaknuto_slajd(d, i, len(G)) for i, d in enumerate(G))
    if len(G) < 2:
        kontrole = ""
    else:
        tacke = "".join(
            '<li><button type="button" class="slajder-tacka" data-slajd="%d" aria-controls="slajd-%d"%s>'
            '<span class="vidljivo-samo-citacu">%s</span></button></li>'
            % (i, i + 1, ' aria-current="true"' if i == 0 else "", _bez_html(d["naslov"])) for i, d in enumerate(G))
        kontrole = ('<div class="slajder-kontrole" hidden>'
                    '<button type="button" class="slajder-dugme" data-slajder="pauza" aria-pressed="false">'
                    '<span class="slajder-ikona-pauza">%s</span><span class="slajder-ikona-pusti" hidden>%s</span>'
                    '<span class="vidljivo-samo-citacu">Zaustavi automatsko menjanje</span></button>'
                    '<button type="button" class="slajder-dugme" data-slajder="nazad">%s<span class="vidljivo-samo-citacu">Prethodni događaj</span></button>'
                    '<ol class="slajder-tacke">%s</ol>'
                    '<button type="button" class="slajder-dugme" data-slajder="napred">%s<span class="vidljivo-samo-citacu">Sledeći događaj</span></button>'
                    '</div>'
                    '<p class="vidljivo-samo-citacu" data-slajder="najava" aria-live="polite" aria-atomic="true"></p>') % (
            OCTICONS["pauza"], OCTICONS["pusti"], OCTICONS["chevron-levo"], tacke, OCTICONS["chevron-desno"])
    u_slajderu = {d.get("vest") for d in G}
    ostale = [v for v in vesti if _broj_vesti(v["link"]) not in u_slajderu][:3]
    return ('<section class="sekcija sekcija-bela istaknuto-dogadjaj" aria-labelledby="istaknuto-naslov"><div class="wrap">'
            '<div class="sekcija-zaglavlje"><h2 id="istaknuto-naslov">Najnovije iz udruženja</h2>'
            '<div class="dugmad-zaglavlje"><a class="dugme dugme-obrub dugme-mali" href="bilten.html">Mesečni bilten</a>'
            '<a class="dugme dugme-obrub dugme-mali" href="vesti.html">Sve vesti</a></div></div>'
            '<div class="slajder" data-slajder-sekunde="%d"><div class="slajdovi">%s</div>%s</div>%s'
            '</div></section>') % (SLAJDER_SEKUNDE, slajdovi, kontrole,
                                   '<div class="mreza mreza-3 vesti-kratko">%s</div>' % kartice_vesti(ostale, kratko=True) if ostale else "")


def _broj_vesti(link):
    m = re.search(r"vest(?:i/|-)(\d+)", link or "")
    return int(m.group(1)) if m else None


_MRTVI = None



# ---------- Pristupačnost: dorada gotovog HTML-a (A11y Project / Gestalt, 10.12.2026) ----------
NOVA_KARTICA = {"lat": " (otvara se u novoj kartici)", "cir": " (отвара се у новој картици)", "en": " (opens in a new tab)"}
_NOVA_KARTICA_IMA = re.compile(r"novoj kartici|новој картици|new tab", re.I)
_OPSTI_TEKST_LINKA = re.compile(r"^(saznajte više|сазнајте више|learn more|pročitajte više|прочитајте више|read more|više|више|more|"
                                r"ovde|овде|here|opširnije|опширније|detaljnije|детаљније)\W*$", re.I)


def _bez_oznaka(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def _najava_nove_kartice(s, pismo):
    """Linkovi sa target=_blank dobijaju najavu za čitač ekrana (A11y Project: „Identify links that open in a new tab“)."""
    dodatak = '<span class="vidljivo-samo-citacu">%s</span>' % NOVA_KARTICA[pismo]
    def zameni(m):
        atr, unutra = m.group(1), m.group(2)
        if "yt-fasada" in atr or _NOVA_KARTICA_IMA.search(unutra) or _NOVA_KARTICA_IMA.search(atr):
            return m.group(0)   # YouTube fasada se pušta na mestu; najava već postoji
        return "<a%s>%s%s</a>" % (atr, unutra, dodatak)
    return re.sub(r'<a(\s[^>]*\btarget="_blank"[^>]*)>(.*?)</a>', zameni, s, flags=re.S)


def _opisni_linkovi(s):
    """„Saznajte više“, „ovde“… bez dopune: ako je link deo rečenice, rečenica postaje opis linka (aria-describedby);
    ako stoji sam, dobija naslov svoje kartice/sekcije za čitač ekrana (WCAG 2.4.4, Gestalt „descriptive link text“)."""
    main = s.find("<main")
    if main < 0:
        return s
    izmene, n, novi_id = [], 0, {}
    for m in re.finditer(r"<a(\s[^>]*)?>(.*?)</a>", s[main:], flags=re.S):
        atr, unutra = m.group(1) or "", m.group(2)
        if not _OPSTI_TEKST_LINKA.match(_bez_oznaka(unutra)) or "vidljivo-samo-citacu" in unutra or "aria-label" in atr or "aria-describedby" in atr or "href=" not in atr:
            continue
        poc = main + m.start()
        pre = s[:poc]
        blok = max((x for x in (pre.rfind("<p"), pre.rfind("<li")) if x >= 0), default=-1)
        while blok >= 0 and s[blok + (2 if s[blok + 1] == "p" else 3)] not in " >":   # <path, <picture, <link… nisu blok
            blok = max((x for x in (pre.rfind("<p", 0, blok), pre.rfind("<li", 0, blok)) if x >= 0), default=-1)
        tag = ("p" if s[blok + 1] == "p" else "li") if blok >= 0 else ""
        zatvoren = blok < 0 or ("</%s>" % tag) in s[blok:poc]
        if not zatvoren:
            kraj = s.find("</%s>" % tag, poc)
            ceo = _bez_oznaka(s[blok:kraj])
            if len(ceo) > len(_bez_oznaka(unutra)) + 3:
                otvaranje = s[blok:s.find(">", blok) + 1]
                idm = re.search(r'\sid="([^"]+)"', otvaranje)
                if idm:
                    bid = idm.group(1)
                elif blok in novi_id:
                    bid = novi_id[blok]
                else:
                    n += 1
                    novi_id[blok] = "kontekst-linka-%d" % n
                    bid = "kontekst-linka-%d" % n
                    izmene.append((blok + len(tag) + 1, blok + len(tag) + 1, ' id="%s"' % bid))
                izmene.append((poc + 2, poc + 2, ' aria-describedby="%s"' % bid))
                continue
        nas = list(re.finditer(r"<h([2-4])\b[^>]*>(.*?)</h\1>", s[main:poc], flags=re.S))
        if nas:
            t = _bez_oznaka(nas[-1].group(2))
            kraj_a = main + m.end() - len("</a>")
            izmene.append((kraj_a, kraj_a, '<span class="vidljivo-samo-citacu">: %s</span>' % html.escape(t, quote=False)))
    for a, b, t in sorted(izmene, reverse=True):
        s = s[:a] + t + s[b:]
    return s


def _tabele(s):
    """Tabela bez naslova dobija aria-labelledby ka naslovu iznad nje (kao caption); stara tabela bez <th>,
    čiji je prvi red ceo podebljan, dobija prvi red kao zaglavlje (<th scope="col">)."""
    main = s.find("<main")
    if main < 0 or "<table" not in s:
        return s
    izmene = []
    for m in re.finditer(r"<table\b([^>]*)>(.*?)</table>", s[main:], flags=re.S):
        atr, telo = m.group(1), m.group(2)
        poc = main + m.start()
        if "<caption" not in telo and "aria-label" not in atr:
            nas = list(re.finditer(r"<h([2-4])\b([^>]*)>(.*?)</h\1>", s[main:poc], flags=re.S))
            if nas and poc - (main + nas[-1].end()) < 4000 and "<table" not in s[main + nas[-1].end():poc]:
                h = nas[-1]
                idm = re.search(r'\sid="([^"]+)"', h.group(2))
                if idm:
                    hid = idm.group(1)
                else:
                    hid = "tabela-naslov-%d" % (len(izmene) + 1)
                    izmene.append((main + h.start() + 3, main + h.start() + 3, ' id="%s"' % hid))
                izmene.append((poc + 6, poc + 6, ' aria-labelledby="%s"' % hid))
        if not re.search(r"<th[\s>]", telo):
            r = re.search(r"<tr\b[^>]*>(.*?)</tr>", telo, flags=re.S)
            if r:
                celije = re.findall(r"<td\b[^>]*>(.*?)</td>", r.group(1), flags=re.S)
                if celije and all(not _bez_oznaka(c) or re.match(r"^\s*(<p>\s*)?<(strong|b|h[1-6])\b", c) for c in celije):
                    red = r.group(0)
                    novi = re.sub(r"<td\b", '<th scope="col"', red).replace("</td>", "</th>")
                    a = poc + len("<table") + len(atr) + 1 + r.start()
                    izmene.append((a, a + len(red), novi))
    for a, b, t in sorted(izmene, key=lambda x: (x[0], x[1]), reverse=True):
        s = s[:a] + t + s[b:]
    return s


def pristupacnost_dorada(s, pismo):
    return _tabele(_opisni_linkovi(_najava_nove_kartice(s, pismo)))

def bez_mrtvih_linkova(s):
    """Spoljni linkovi koji više ne rade (src/podaci/mrtvi-linkovi.json): ostaje tekst, bez linka."""
    global _MRTVI
    if _MRTVI is None:
        p = os.path.join(SRC, "podaci", "mrtvi-linkovi.json")
        _MRTVI = json.load(open(p, encoding="utf-8")).get("linkovi", []) if os.path.exists(p) else []
    if not _MRTVI:
        return s
    def z(m):
        return m.group(2) if html.unescape(m.group(1)).startswith(tuple(_MRTVI)) else m.group(0)
    return re.sub(r'<a\b[^>]*?\shref="(https?://[^"]+)"[^>]*>(.*?)</a>', z, s, flags=re.S)


_HES_SLIKA = {}


def verzija_slika(s):
    """Lokalnim slikama dodaje ?v=<heš sadržaja>: kad se fotografija zameni pod istim imenom,
    pregledač i service worker ne prikazuju staru kopiju iz keša."""
    import hashlib

    def z(m):
        put = m.group(1)
        if put not in _HES_SLIKA:
            f = os.path.join(STATIC, unquote(put[len("static/"):]))
            try:
                with open(f, "rb") as fh:
                    _HES_SLIKA[put] = hashlib.md5(fh.read()).hexdigest()[:8]
            except OSError:
                _HES_SLIKA[put] = ""
        h = _HES_SLIKA[put]
        return m.group(0) + ("?v=" + h if h else "")
    return re.sub(r'(?<![\w/])(?:\.\./)*(static/(?:ors-slike|img)/[^"\'\s?#)<>]+\.(?:webp|jpe?g|png|gif|svg|avif))(?![?\w])', z, s)

# --- AVIF: svaka lokalna fotografija (WebP/JPG/PNG) dobija i AVIF kopiju, a <img> se umotava u
# <picture><source type="image/avif" ...><img ...></picture>. Pregledač koji ne zna AVIF uzima isti <img> kao do sada.
# <picture> ima display: contents (base.css), pa raspored, animacije i CSS selektori za img ostaju isti.
# AVIF kopije se čuvaju u avif-kes/ (nije u gitu; GitHub Actions ga pamti između objava), ime sadrži heš izvora,
# pa zamenjena fotografija automatski dobija novu kopiju. Bez Pillow-a sa AVIF podrškom sajt ostaje samo sa WebP.
AVIF_KVALITET = 58        # Pillow 0–100; 58 ≈ WebP 74 po izgledu, a ~30 % manje
AVIF_NAJMANJE = 6000      # manje slike (zastavice, ikonice) ne vrede posebnu kopiju
AVIF_KES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "avif-kes")
AVIF_POTREBNE = {}        # "ors-slike/x/y.webp" -> "ors-slike/x/y.<heš>.avif"
_AVIF_IME = {}
_AVIF_LOSE = set()        # izvori za koje AVIF nije manji (ili ne može da se napravi): ostaju samo WebP


def _avif_moguc():
    if "_m" not in _avif_moguc.__dict__:
        if os.environ.get("ORS_BEZ_AVIF"):   # npr. bilten i provera linkova: AVIF im ne treba
            _avif_moguc._m = False
            return False
        try:
            from PIL import features
            _avif_moguc._m = bool(features.check("avif"))
        except Exception:
            _avif_moguc._m = False
    return _avif_moguc._m


def _avif_ime(rel):
    """rel: putanja ispod static/ (bez ?v=). Vraća putanju AVIF kopije ispod static/ ili None."""
    if rel in _AVIF_IME:
        return _AVIF_IME[rel]
    ime = None
    lok = os.path.join(STATIC, unquote(rel))
    if re.search(r"\.(webp|jpe?g|png)$", rel, re.I) and os.path.isfile(lok) and os.path.getsize(lok) >= AVIF_NAJMANJE:
        import hashlib
        with open(lok, "rb") as fh:
            h = hashlib.md5(fh.read()).hexdigest()[:8]
        ime = "avif/" + os.path.splitext(rel)[0] + "." + h + ".avif"
        if os.path.exists(os.path.join(AVIF_KES, unquote(ime)) + ".lose"):
            _AVIF_LOSE.add(ime)
            ime = None
    _AVIF_IME[rel] = ime
    return ime


_AVIF_IMG = re.compile(r"<img\b[^>]*>")
_AVIF_URL = re.compile(r"^((?:\.\./)*)static/((?:ors-slike|img)/[^\s?#]+)$")


# ---------------------------------------------------------------- odgovorne slike svuda (srcset)
# Svaka lokalna fotografija šira od SIRINE_OD px, koja još nema srcset, dobija umanjene WebP kopije (SIRINE)
# i srcset, pa telefon preuzima manju sliku, a veliki ekran veću. sizes="auto" (Chrome, Edge, Firefox, Samsung)
# uzima stvarnu širinu lenjo učitane slike; Safari i slike koje se učitavaju odmah koriste rezervu 100vw,
# što je isto ponašanje kao bez srcset-a, pa nijedna slika ne postaje mutnija.
# Kopije su u static/img/_sirine/ (nije u gitu; GitHub Actions ga pamti zajedno sa avif-kes), ime sadrži heš izvora.
SIRINE = (480, 800, 1200, 1600)
SIRINE_OD = 700            # uže slike (npr. *-640 kopije za kartice) ostaju kakve jesu
SIRINE_NAJMANJE = 30000    # fajl manji od ~30 KB se ne isplati deliti
SIRINE_KVALITET = 76
SIRINE_DIR = "img/_sirine"
# Slike čija širina u CSS-u zavisi od prirodne veličine (width: auto): srcset bi im promenio prikazanu veličinu.
SIRINE_BEZ_OKVIRA = ("brosura-slika", "uspravna", "prica-slika-cela", "mk-slika", "okvir-naslovna", "mediji-logo")
_SIRINE = {}               # rel -> [(url-rel, širina), ...] ili None
_SIRINE_NOVIH = [0]


def _sirine_za(rel):
    """rel: putanja ispod static/. Vraća [(rel kopije, širina), …, (rel, prirodna širina)] ili None."""
    if rel in _SIRINE:
        return _SIRINE[rel]
    rez = None
    lok = os.path.join(STATIC, unquote(rel))
    if (re.search(r"\.(webp|jpe?g|png)$", rel, re.I) and not rel.startswith(SIRINE_DIR + "/") and "/_male/" not in "/" + rel
            and os.path.isfile(lok) and os.path.getsize(lok) >= SIRINE_NAJMANJE):
        try:
            from PIL import Image, ImageOps
            with Image.open(lok) as im0:
                w, h = im0.size
            if w >= SIRINE_OD:
                import hashlib
                with open(lok, "rb") as fh:
                    hs = hashlib.md5(fh.read()).hexdigest()[:8]
                rez, im = [], None
                for sw in SIRINE:
                    if sw > w * .85:
                        break
                    ime = "%s/%s.%s-%d.webp" % (SIRINE_DIR, os.path.splitext(rel)[0], hs, sw)
                    cilj = os.path.join(STATIC, unquote(ime))
                    if not os.path.exists(cilj):
                        if im is None:
                            im = ImageOps.exif_transpose(Image.open(lok))
                            im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
                        os.makedirs(os.path.dirname(cilj), exist_ok=True)
                        im.resize((sw, max(1, round(h * sw / w))), Image.LANCZOS).save(cilj + ".tmp", "WEBP", quality=SIRINE_KVALITET, method=4)
                        os.replace(cilj + ".tmp", cilj)
                        _SIRINE_NOVIH[0] += 1
                    if os.path.getsize(cilj) > .8 * os.path.getsize(lok):   # umanjena nije bitno lakša: ne nudi se
                        continue
                    d = os.path.join(DIST, "static", unquote(ime))
                    if not os.path.exists(d):
                        os.makedirs(os.path.dirname(d), exist_ok=True)
                        shutil.copyfile(cilj, d)
                    rez.append((ime, sw))
                rez = rez + [(rel, w)] if rez else None
        except Exception:
            rez = None
    _SIRINE[rel] = rez
    return rez


def odgovorne_svuda(s):
    """Dodaje srcset/sizes lokalnim fotografijama bez srcset-a (vidi gore). Radi pre uz_avif, pa i AVIF dobija sve širine."""
    if os.environ.get("ORS_BEZ_SIRINA") or "<img" not in s:
        return s

    def zameni(m):
        tag = m.group(0)
        if "srcset=" in tag or "data-bez-avif" in tag or "data-bez-sirina" in tag or re.search(r'class="[^"]*(znak|logo)', tag):
            return tag
        src = re.search(r'\ssrc="([^"]+)"', tag)
        u = _AVIF_URL.match(src.group(1)) if src else None
        if not u:
            return tag
        pre = s[max(0, m.start() - 600):m.start()]
        for okvir in SIRINE_BEZ_OKVIRA:
            k = pre.rfind(okvir)
            if k >= 0 and not re.search(r"</(figure|div|a|li|p)>", pre[k:]):
                return tag
        if re.search(r'class="[^"]*\b(%s)\b' % "|".join(SIRINE_BEZ_OKVIRA), tag):
            return tag
        sir = _sirine_za(u.group(2))
        if not sir:
            return tag
        srcset = ", ".join("%sstatic/%s %dw" % (u.group(1), r, w) for r, w in sir)
        lenja = 'loading="lazy"' in tag
        stari = re.search(r'\ssizes="([^"]*)"', tag)
        if stari:   # postojeći sizes ostaje kao rezerva, ispred ide auto za lenje slike
            if lenja and not stari.group(1).startswith("auto"):
                tag = tag.replace(stari.group(0), ' sizes="auto, %s"' % stari.group(1))
            return tag[:-1].rstrip("/").rstrip() + ' srcset="%s">' % srcset
        return tag[:-1].rstrip("/").rstrip() + ' srcset="%s" sizes="%s">' % (srcset, "auto, 100vw" if lenja else "100vw")
    return _AVIF_IMG.sub(zameni, s)


def uz_avif(s):
    """Umotava <img> sa lokalnim fotografijama u <picture> sa AVIF izvorom (vidi gore)."""
    if not _avif_moguc() or "<img" not in s:
        return s

    def avif_url(u):
        m = _AVIF_URL.match(u)
        if not m:
            return None
        ime = _avif_ime(m.group(2))
        if not ime:
            return None
        AVIF_POTREBNE[m.group(2)] = ime
        return m.group(1) + "static/" + ime

    def zameni(m):
        tag = m.group(0)
        if "data-bez-avif" in tag:
            return tag
        pre = s[max(0, m.start() - 400):m.start()]
        if pre.rfind("<picture") > pre.rfind("</picture>"):
            return tag
        src = re.search(r'\ssrc="([^"]+)"', tag)
        if not src:
            return tag
        srcset = re.search(r'\ssrcset="([^"]+)"', tag)
        if srcset:
            delovi = []
            for d in srcset.group(1).split(","):
                d = d.strip().split()
                a = avif_url(d[0]) if d else None
                if not a:
                    return tag
                delovi.append(" ".join([a] + d[1:]))
            novi = ", ".join(delovi)
        else:
            novi = avif_url(src.group(1))
            if not novi:
                return tag
        sizes = re.search(r'\ssizes="([^"]+)"', tag)
        return '<picture><source type="image/avif" srcset="%s"%s>%s</picture>' % (
            novi, (' sizes="%s"' % sizes.group(1)) if sizes else "", tag)
    return _AVIF_IMG.sub(zameni, s)


def _avif_napravi(zadatak):
    izvor, cilj = zadatak
    try:
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(izvor))
        providna = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        im = im.convert("RGBA" if providna else "RGB")
        os.makedirs(os.path.dirname(cilj), exist_ok=True)
        privremeni = cilj + ".tmp"
        im.save(privremeni, "AVIF", quality=AVIF_KVALITET, speed=6)
        if os.path.getsize(privremeni) > 0.85 * os.path.getsize(izvor):   # ne isplati se: ostaje samo WebP
            os.remove(privremeni)
            open(cilj + ".lose", "w").close()
            return False
        os.replace(privremeni, cilj)
        return True
    except Exception:
        return False


def napravi_avif():
    """Pravi AVIF kopije koje stranice traže (paralelno, samo nove), kopira ih u dist/ i, za retke slike gde AVIF
    nije manji, vraća stranice na običan <img>. Vraća (novih, ukupno)."""
    if not AVIF_POTREBNE:
        return 0, 0
    zadaci = [(os.path.join(STATIC, unquote(rel)), os.path.join(AVIF_KES, unquote(ime)))
              for rel, ime in AVIF_POTREBNE.items() if not os.path.exists(os.path.join(AVIF_KES, unquote(ime)))]
    if zadaci:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor() as ex:
            list(ex.map(_avif_napravi, zadaci, chunksize=4))
    lose = set()
    for rel, ime in AVIF_POTREBNE.items():
        izvor = os.path.join(AVIF_KES, unquote(ime))
        if os.path.exists(izvor):
            cilj = os.path.join(DIST, "static", unquote(ime))
            os.makedirs(os.path.dirname(cilj), exist_ok=True)
            shutil.copyfile(izvor, cilj)
        else:
            lose.add("static/" + ime)
    if lose:   # stranice koje pokazuju na AVIF kog nema vraćaju se na običan <img>
        obrazac = re.compile(r'<picture><source type="image/avif" srcset="([^"]*)"[^>]*>(<img\b[^>]*>)</picture>')
        for koren, _, fajlovi in os.walk(DIST):
            for f in fajlovi:
                if not f.endswith(".html"):
                    continue
                put = os.path.join(koren, f)
                with open(put, encoding="utf-8") as fh:
                    t = fh.read()
                if "image/avif" not in t:
                    continue
                n = obrazac.sub(lambda m: m.group(2) if any(l in m.group(1) for l in lose) else m.group(0), t)
                if n != t:
                    with open(put, "w", encoding="utf-8") as fh:
                        fh.write(n)
    # stare kopije (zamenjene ili obrisane fotografije) se brišu iz keša
    koriste = {os.path.normpath(os.path.join(AVIF_KES, unquote(i))) for i in list(AVIF_POTREBNE.values()) + list(_AVIF_LOSE)}
    for koren, _, fajlovi in os.walk(AVIF_KES):
        if os.path.relpath(koren, AVIF_KES).split(os.sep)[0] == "mreze":   # slike za mreže čisti napravi_slike_za_mreze
            continue
        for f in fajlovi:
            p = os.path.normpath(os.path.join(koren, f))
            if p not in koriste and os.path.normpath(p[:-5]) not in koriste:
                os.remove(p)
    return len(zadaci), len(AVIF_POTREBNE) - len(lose)


NEDOSTUPNO = {"lat": "(dokument više nije dostupan)", "cir": "(документ више није доступан)", "en": "(document no longer available)"}


def lokalni_storage(s, root, pismo="lat"):
    """Linkovi koji su u tekstu upisani kao https://www.ors.rs/storage/... vode na lokalnu kopiju, ako postoji."""
    if not LOKALNI_FAJLOVI:
        return s

    def z(m):
        put = m.group(2)
        if os.path.exists(os.path.join(STATIC, "ors-fajlovi", unquote(put))):
            return root + "static/ors-fajlovi/" + put
        # slika: link ka originalu vodi na lokalnu webp kopiju
        webp = re.sub(r"\.(jpe?g|png|gif)$", ".webp", unquote(put), flags=re.I)
        if webp != unquote(put) and os.path.exists(os.path.join(STATIC, "ors-slike", webp)):
            return root + "static/ors-slike/" + webp
        return m.group(0)
    s = re.sub(r'(https?://(?:www\.)?ors\.rs/storage/)([^"\'\s<>)]+)', z, s)
    # dokument kojeg nema ni na starom sajtu: link postaje običan tekst sa napomenom
    return re.sub(r'<a href="https?://(?:www\.)?ors\.rs/storage/[^"]*"[^>]*>(.*?)</a>',
                  lambda m: '%s <span class="nedostupno">%s</span>' % (m.group(1), NEDOSTUPNO[pismo]), s, flags=re.S)


# ---------------------------------------------------------------- materijali kao kartice (PDF + „čitajte na sajtu“)
_LI_A = re.compile(r'\s*<li><a href="([^"]+\.pdf[^"]*)"><span class="tip">PDF</span>(.*?)</a>(?: · <a href="([^"]+)">čitajte na sajtu</a>)?</li>\s*', re.I)
_LI_B = re.compile(r'\s*<li><a href="([^"]+\.pdf[^"]*)">(.*?) \(PDF\)</a> · <a href="([^"]+)">čitajte na sajtu</a></li>\s*', re.I)
_MK_BR = iter(range(1, 100000))
_BROSURE_OPISI = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "podaci", "brosure-opisi.json"), encoding="utf-8"))


_CIR_LAT_NASLOVNE = {'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'ђ': 'dj', 'е': 'e', 'ж': 'z', 'з': 'z', 'и': 'i', 'ј': 'j', 'к': 'k', 'л': 'l', 'љ': 'lj', 'м': 'm', 'н': 'n', 'њ': 'nj', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'ћ': 'c', 'у': 'u', 'ф': 'f', 'х': 'h', 'ц': 'c', 'ч': 'c', 'џ': 'dz', 'ш': 's', 'А': 'A', 'Б': 'B', 'В': 'V', 'Г': 'G', 'Д': 'D', 'Ђ': 'Dj', 'Е': 'E', 'Ж': 'Z', 'З': 'Z', 'И': 'I', 'Ј': 'J', 'К': 'K', 'Л': 'L', 'Љ': 'Lj', 'М': 'M', 'Н': 'N', 'Њ': 'Nj', 'О': 'O', 'П': 'P', 'Р': 'R', 'С': 'S', 'Т': 'T', 'Ћ': 'C', 'У': 'U', 'Ф': 'F', 'Х': 'H', 'Ц': 'C', 'Ч': 'C', 'Џ': 'Dz', 'Ш': 'S'}


def ime_naslovne(pdf):
    """Ime sličice prve strane brošure (isto kao u alati/brosure-naslovne.py)."""
    import unicodedata
    n = unquote(re.sub(r"[?#].*$", "", pdf).rstrip("}").split("/")[-1])
    n = ''.join(_CIR_LAT_NASLOVNE.get(c, c) for c in n)  # ćirilična imena fajlova
    n = unicodedata.normalize("NFKD", os.path.splitext(n)[0]).replace("đ", "dj").replace("Đ", "Dj")
    n = "".join(c for c in n if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")


def strana_za_pdf_link(link):
    """Stranica sa tekstom brošure za PDF link (https://www.ors.rs/storage/files/…, {{ORS-FAJL:…}} ili files/…), ako postoji."""
    global _STRANE_PDF
    if _STRANE_PDF is None:
        _STRANE_PDF = {k.lower(): v for k, v in strane_za_pdf().items()}
    m = re.search(r"((?:files|brosure|documents)/[^}?#\"]+\.pdf)", unquote(link or ""), re.I)
    return _STRANE_PDF.get(m.group(1).lower()) if m else None


_STRANE_PDF = None


def kartica_materijala(naslov, pdf=None, strana=None, kompaktno=False, tip="PDF"):
    hid = "mk-%d" % next(_MK_BR)
    if pdf and not strana:  # brošura koja ima svoju stranicu vodi prvo na stranicu
        strana = strana_za_pdf_link(pdf)
    slika = ""
    if pdf:
        put = os.path.join(STATIC, "img", "brosure", ime_naslovne(pdf) + ".webp")
        if os.path.exists(put):
            from PIL import Image
            w, h = Image.open(put).size
            slika = ('<span class="mk-slika"><img src="{{ROOT}}static/img/brosure/%s.webp" alt="" width="%d" height="%d" loading="lazy" decoding="async"></span>'
                     % (ime_naslovne(pdf), w, h))
    if not slika:
        slika = '<span class="mk-slika mk-bez-slike" aria-hidden="true">%s</span>' % tip
    opis = "" if kompaktno else _BROSURE_OPISI.get(ime_naslovne(pdf), "") if pdf else ""
    akcije = []
    if strana:
        akcije.append('<a class="dugme dugme-mali" href="%s" aria-describedby="%s">Čitajte na sajtu</a>' % (strana, hid))
    if pdf:
        akcije.append('<a class="dugme dugme-obrub dugme-mali" href="%s" aria-describedby="%s">%s</a>' % (pdf, hid, tip if strana else "Preuzmite " + tip))
    return ('<li class="mk%s">%s<div class="mk-telo"><h3 class="mk-naslov" id="%s">%s</h3>%s<p class="mk-akcije">%s</p></div></li>'
            % (" mk-kompaktno" if kompaktno else "", slika, hid, naslov, ('<p class="mk-opis">%s</p>' % opis) if opis else "", "".join(akcije)))


_OKVIR_PDF = re.compile(r'<div class="okvir([^"]*)"><h2>([^<]*u PDF-u)</h2>(.*?)<a class="(dugme[^"]*)" href="([^"]+\.pdf[^"]*)"', re.S)


def naslovne_u_okviru(s):
    """Bočni okvir „… u PDF-u“ dobija sliku naslovne strane dokumenta, kao kartice u Materijalima."""
    def zameni(m):
        put = os.path.join(STATIC, "img", "brosure", ime_naslovne(m.group(5)) + ".webp")
        if not os.path.exists(put):
            return m.group(0)
        from PIL import Image
        w, h = Image.open(put).size
        slika = ('<span class="okvir-naslovna"><img src="{{ROOT}}static/img/brosure/%s.webp" alt="" width="%d" height="%d" loading="lazy" decoding="async"></span>'
                 % (ime_naslovne(m.group(5)), w, h))
        return '<div class="okvir okvir-pdf%s">%s<h2>%s</h2>%s<a class="%s" href="%s"' % (m.group(1), slika, m.group(2), m.group(3), m.group(4), m.group(5))
    return _OKVIR_PDF.sub(zameni, s)


def kartice_materijala(s):
    """Lista brošura (PDF, uz eventualno „čitajte na sajtu“) postaje lista kartica sa sličicom prve strane."""
    def ul(m):
        stavke = re.findall(r"<li>.*?</li>", m.group(2), re.S)
        if not stavke or m.group(2).count("<li") != len(stavke):
            return m.group(0)
        kartice = []
        for li in stavke:
            x = _LI_A.fullmatch(li) or _LI_B.fullmatch(li)
            if not x:
                return m.group(0)
            kartice.append(kartica_materijala(x.group(2), x.group(1), x.group(3)))
        if not any(_LI_B.fullmatch(li) or (_LI_A.fullmatch(li) and _LI_A.fullmatch(li).group(3)) for li in stavke) and 'class="fajlovi"' not in m.group(1):
            return m.group(0)
        return '<ul class="materijali-kartice">' + "".join(kartice) + "</ul>"
    return re.sub(r'(<ul(?: class="fajlovi")?>)(.*?)</ul>', ul, s, flags=re.S)


def fajl(put):
    if LOKALNI_FAJLOVI and os.path.exists(os.path.join(STATIC, "ors-fajlovi", unquote(put))):
        return "{{ROOT}}static/ors-fajlovi/" + put
    return SAJT_URL + "/storage/" + put


MESECI = ["Januar", "Februar", "Mart", "April", "Maj", "Jun", "Jul", "Avgust", "Septembar", "Oktobar", "Novembar", "Decembar"]


def istaknuti_clanci(arhiva, najvise=9):
    """Kartice za početnu od članaka sa uključenim „Istakni na početnoj“ (CMS), najnoviji prvi.
    Dodaju se ispred ručno napravljenih kartica iz vesti.json; ista vest se ne ponavlja."""
    rucne = ucitaj("vesti.json")
    out = []
    for a in arhiva:
        if not a.get("istaknuto"):
            continue
        if any(re.search(r"(vest-%d\.html|/vesti/%d/)" % (a["id"], a["id"]), v.get("link", "")) for v in rucne):
            continue
        g, m = a["datum"][:4], int(a["datum"][5:7])
        out.append({"naslov": a["naslov"], "kratko": a["izvod"], "tema": TEME.get(a["teme"][0], ("Vesti",))[0],
                    "datum": "%s %s" % (MESECI[m - 1], g), "slika": a.get("slika", ""), "link": "vest-%d.html" % a["id"],
                    "boja": a.get("boja", "")})
    return out[:najvise]


def kartice_vesti(vesti, kratko=False):
    out = []
    for v in vesti:
        if kratko:   # samo tekst, bez fotografije (naslovna, ispod slajdera)
            out.append('<article class="kartica"><div class="kartica-telo"><span class="oznaka%s">%s</span>'
                       '<h3><a href="%s">%s</a></h3><span class="datum">%s</span></div></article>'
                       % (" oznaka-roze" if v.get("boja") == "roze" else "", v["tema"], interni_link(v["link"]), v["naslov"], v["datum"]))
            continue
        img = ('<img%s src="%s" alt="" loading="lazy" width="640" height="400">' % (' class="slika-znak"' if je_znak(v["slika"]) else "", slika(v["slika"]))) if v.get("slika") else \
            '<div class="kartica-bez-slike" aria-hidden="true"><span></span><span></span></div>'
        out.append('<article class="kartica">%s<div class="kartica-telo"><span class="oznaka%s">%s</span>'
                   '<h3><a href="%s">%s</a></h3><p>%s</p><span class="datum">%s</span></div></article>'
                   % (img, " oznaka-roze" if v.get("boja") == "roze" else "", v["tema"], interni_link(v["link"]), v["naslov"], v["kratko"], v["datum"]))
    return "".join(out)


DANI_ICS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]


def datum_dogadjaja(d, danas=None):
    """(dan, mesec, godina) za kockicu: sledeći termin nedeljnog događaja, sledeći godišnji datum ili samo godina."""
    danas = danas or date.today()
    if d.get("dani"):
        dani = [DANI_ICS.index(x.strip()) for x in d["dani"].split(",") if x.strip() in DANI_ICS]
        for i in range(7):
            t = date.fromordinal(danas.toordinal() + i)
            if t.weekday() in dani:
                return t.day, MESECI_KRATKO[t.month - 1], t.year
    if d.get("datum"):
        g, m, dn = (int(x) for x in d["datum"][:10].split("-"))
        if d.get("svake_godine"):
            g = danas.year + (1 if (m, dn) < (danas.month, danas.day) else 0)
        return dn, MESECI_KRATKO[m - 1], g
    return None, None, d.get("godina", "")


def _red_dogadjaja(d):   # nedeljni prvi, pa po datumu, a događaji bez tačnog datuma na kraju svoje godine
    dn, mes, god = datum_dogadjaja(d)
    return (0 if d.get("dani") else 1, int(god or 9999), MESECI_KRATKO.index(mes) if mes else 12, dn or 32)


def _dodaj_u_kalendar(d):
    """Dva dugmeta ispod događaja: Google kalendar (gotov unos u novoj kartici) i .ics za Apple, Outlook i druge
    (sa podsetnikom). Samo za događaje sa tačnim terminom (nedeljni, godišnji, sa datumom)."""
    t = kal_termin(d)
    if not t:
        return ""
    for x in (("Dodaj u kalendar:", "Add to calendar:"), ("Google kalendar", "Google Calendar"),
              ("Apple, Outlook i drugi", "Apple, Outlook and others"), ("(otvara se u novoj kartici)", "(opens in a new tab)")):
        _par(*x)
    return ('<div class="dodaj-kal"><span class="dodaj-kal-naslov">{{IKONA:kalendar}}Dodaj u kalendar:</span>'
            '<a class="dugme dugme-obrub dugme-mali" href="%s" target="_blank" rel="noopener">Google kalendar<span class="vidljivo-samo-citacu"> (otvara se u novoj kartici)</span></a>'
            '<a class="dugme dugme-obrub dugme-mali" href="{{ROOT}}static/kalendar/%s.ics">Apple, Outlook i drugi</a></div>'
            ) % (html.escape(google_kal_link(t), quote=True), t["ime"])


def id_dogadjaja(d):
    """Stalna oznaka događaja za prijave (CMS broji prijave po njoj): polje id, ime .ics fajla ili naslov kao slug."""
    t = d.get("id") or (d.get("ics") or {}).get("ime") or re.sub(r"<[^>]+>", "", d.get("naslov", ""))
    t = t.lower().translate(str.maketrans("čćšđž", "ccsdz"))
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:60]


def prijava_otvorena(d, danas=None):
    """Događaj prima prijave sa sajta (polje prijava u CMS-u), a rok (prijava_do) još nije prošao."""
    if not d.get("prijava"):
        return False
    rok = (d.get("prijava_do") or "")[:10]
    return not rok or rok >= (danas or date.today()).isoformat()


def _rok_lepo(rok):
    g, m, dn = (int(x) for x in rok[:10].split("-"))
    return "%d. %d. %d." % (dn, m, g)


def _prijava_dogadjaja(d):
    """Dugme „Prijavite se“ ispod događaja koji prima prijave (vodi na obrazac sa već izabranim događajem)."""
    if not d.get("prijava"):
        return ""
    _par("Prijavite se", "Register")
    _par("Prijave su zatvorene.", "Registration is closed.")
    rok = (d.get("prijava_do") or "")[:10]
    if not prijava_otvorena(d):
        return '<p class="dogadjaj-prijava"><span class="tekst-prigusen">Prijave su zatvorene.</span></p>'
    rok_html = ""
    if rok:
        rok_html = ' <span class="tekst-mali tekst-prigusen">Prijave do <time datetime="%s">%s</time></span>' % (rok, _rok_lepo(rok))
        _par("Prijave do <time datetime=\"%s\">%s</time>" % (rok, _rok_lepo(rok)), "Register by <time datetime=\"%s\">%s</time>" % (rok, _rok_lepo(rok).rstrip(".").replace(". ", ".")))
    return ('<p class="dogadjaj-prijava"><a class="dugme dugme-roze dugme-mali" href="prijava-na-dogadjaj.html?d=%s">Prijavite se'
            '<span class="vidljivo-samo-citacu">: %s</span></a>%s</p>' % (id_dogadjaja(d), re.sub(r"<[^>]+>", "", d["naslov"]), rok_html))


def izbor_dogadjaja(dog):
    """<option> za obrazac „Prijava na događaj“: samo događaji kojima su prijave otvorene.
    data-mesta i data-rok čita site.js (broj slobodnih mesta pita CMS); CMS iste vrednosti proverava pri prijavi."""
    out = []
    for d in sorted(dog, key=_red_dogadjaja):
        if not prijava_otvorena(d):
            continue
        naslov = re.sub(r"<[^>]+>", "", d["naslov"])
        kada = re.sub(r"<[^>]+>", "", d.get("kada") or "")
        if not kada and d.get("datum"):
            dn, mes, god = datum_dogadjaja(d)
            kada = "%s. %s %s." % (dn, MESECI_GEN_SR[MESECI_KRATKO.index(mes)], god)
        out.append('<option value="%s"%s%s>%s</option>' % (id_dogadjaja(d), (' data-mesta="%d"' % int(d["mesta"])) if str(d.get("mesta") or "").strip().isdigit() and int(d["mesta"]) > 0 else "",
                   (' data-rok="%s"' % d["prijava_do"][:10]) if d.get("prijava_do") else "", naslov + (" (%s)" % kada if kada else "")))
    return "".join(out)


def _stavka_dogadjaja(d, i, kratko=False):
    dn, mes, god = datum_dogadjaja(d)
    nedeljno = (' data-dani="%s"' % d["dani"]) if d.get("dani") else ""
    kocka = ('<div class="kal"%s aria-hidden="true"><span class="d">%s</span><span class="m">%s</span><span class="g">%s</span></div>'
             % (nedeljno, dn if dn else "–", mes if mes else "uskoro", god))
    kada = ('<p class="kada">%s</p>' % d["kada"]) if d.get("kada") else ""
    if kratko:   # naslovna: samo datum, naslov i vreme; opis, prijava i kalendar su na stranici Događaji
        return ('<li class="dogadjaj%s">%s<div><h3><a href="dogadjaji.html#d-%s">%s</a></h3>%s</div></li>'
                % (" rezeda" if i % 2 else "", kocka, id_dogadjaja(d), d["naslov"], kada))
    naslov = ('<a href="%s">%s</a>' % (d["link"], d["naslov"])) if d.get("link") else d["naslov"]
    return ('<li class="dogadjaj%s"%s>%s<div><h3>%s</h3>%s<p>%s</p>%s%s</div></li>'
            % (" rezeda" if i % 2 else "", ' id="d-%s"' % id_dogadjaja(d), kocka, naslov, kada,
               d.get("opis", ""), _prijava_dogadjaja(d), _dodaj_u_kalendar(d)))


def lista_dogadjaja(dog, kratko=False):
    _par("uskoro", "TBA")
    for sr, en_ in zip(MESECI_KRATKO, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]):
        _par(sr, en_)
    dog = sorted(dog, key=_red_dogadjaja)
    if kratko:
        return '<ul class="dogadjaji dogadjaji-kratko">%s</ul>' % "".join(_stavka_dogadjaja(d, i, True) for i, d in enumerate(dog))
    return '<ul class="dogadjaji">%s</ul>' % "".join(_stavka_dogadjaja(d, i) for i, d in enumerate(dog))


# Važni datumi: (mesec-dan za redosled, pločica, naslov, ispis datuma, stranica). Svi su na stranici Događaji,
# a naslovna prikazuje sledeća tri: build ih poređa od današnjeg dana, a site.js to ponovi pri poseti.
VAZNI_DATUMI = [
    ("02-28", "28", "feb", "Dan retkih bolesti", "Poslednji dan februara", "bolest-sistemska-skleroza.html"),
    ("05-10", "10", "maj", "Svetski dan lupusa", "10. maj", "bolest-lupus.html"),
    ("05-12", "12", "maj", "Svetski dan fibromijalgije", "12. maj", "bolest-fibromijalgija.html"),
    ("05-15", "15", "maj", "Svetski dan vaskulitisa", "15. maj", "bolest-vaskulitisi.html"),
    ("06-29", "29", "jun", "Svetski dan sklerodermije", "29. jun", "bolest-sistemska-skleroza.html"),
    ("07-23", "23", "jul", "Svetski dan Šegrenovog sindroma", "23. jul", "bolest-sjogrenov-sindrom.html"),
    ("10-12", "12", "okt", "Svetski dan borbe protiv artritisa", "12. oktobar", "svetski-dan-artritisa.html"),
    ("10-14", None, "jesen", "Godišnji kongres UReS/ORS", "Jesen", "tema-kongres.html"),
    ("10-20", "20", "okt", "Svetski dan osteoporoze", "20. oktobar", "bolest-osteoporoza.html"),
]


def vazni_datumi(sledeca=0):
    danas = danas_beograd()[5:]
    L = sorted(VAZNI_DATUMI, key=lambda x: (x[0] < danas, x[0])) if sledeca else VAZNI_DATUMI
    out = ""
    for i, (md, dan, mes, naslov, ispis, link) in enumerate(L):
        broj = '<span class="dan-broj">%s</span>' % dan if dan else '<span class="dan-broj dan-ikona">{{IKONA:kalendar}}</span>'
        out += ('<li data-md="%s"%s><a href="%s"><span class="dan-plocica" aria-hidden="true">%s<span class="dan-mesec">%s</span></span>'
                '<span class="dan-tekst"><strong>%s</strong><span class="datum-dan">%s</span></span></a></li>'
                % (md, " hidden" if sledeca and i >= sledeca else "", link, broj, mes, naslov, ispis))
    return '<ul class="dani%s"%s>%s</ul>' % (" dani-sledeci" if sledeca else "", ' data-sledeci="%d"' % sledeca if sledeca else "", out)


def kalendar_dogadjaja(dog):
    """Stranica Događaji: kalendar u tri grupe (svake nedelje, sledeći datumi, najavljeno bez datuma),
    uz dodavanje svakog događaja u Google ili Apple kalendar i pretplatu na ceo kalendar."""
    lista_dogadjaja([])   # parovi za mesece
    grupe = [("svake-nedelje", "Svake nedelje", "Every week", [d for d in dog if d.get("dani")]),
             ("sledeci", "Sledeći datumi", "Upcoming dates", [d for d in dog if not d.get("dani") and d.get("datum")]),
             ("najavljeno", "Najavljeno, datum uskoro", "Announced, date to follow", [d for d in dog if not d.get("dani") and not d.get("datum")])]
    _par("Podsetnik: fajl za Apple i Outlook sam vas podseti, sat vremena pre vežbi i dan ranije u 9 h za svetske dane. U Google kalendaru važi vaš uobičajeni podsetnik.",
         "Reminder: the file for Apple and Outlook reminds you on its own, one hour before exercise classes and at 9 am the day before world days. In Google Calendar your usual reminder applies.")
    out = ('<p class="kal-napomena">{{IKONA:kalendar}}<span>Podsetnik: fajl za Apple i Outlook sam vas podseti, sat vremena pre vežbi i dan ranije u 9 h za svetske dane. '
           'U Google kalendaru važi vaš uobičajeni podsetnik.</span></p>')
    for kljuc, sr, en_, stavke in grupe:
        if not stavke:
            continue
        _par(sr, en_)
        stavke = sorted(stavke, key=_red_dogadjaja)
        out += ('<section class="kal-grupa" aria-labelledby="kal-%s"><h3 class="kal-grupa-naslov" id="kal-%s">%s</h3><ul class="dogadjaji">%s</ul></section>'
                % (kljuc, kljuc, sr, "".join(_stavka_dogadjaja(d, i) for i, d in enumerate(stavke))))
    return out


def pretplata_kalendar():
    """Okvir ispod svih događaja: pretplata na zajednički kalendar static/kalendar/ors.ics (site.js pravi webcal:// link)."""
    for t in (("Svi događaji u vašem kalendaru", "All events in your calendar"),
              ("Pretplatite se jednom i događaji udruženja stižu sami u kalendar na telefonu ili računaru. Kada dodamo novi događaj, pojaviće se i kod vas.",
               "Subscribe once and the association's events arrive automatically in the calendar on your phone or computer. When we add a new event, it will appear for you too."),
              ("Pretplatite se na kalendar", "Subscribe to the calendar"),
              ("Google kalendar: Ostali kalendari › + › Sa URL-a, pa nalepite adresu", "Google Calendar: Other calendars › + › From URL, then paste the address"),
              ("Adresa kalendara:", "Calendar address:")):
        _par(*t)
    return ('<div class="okvir kal-pretplata"><h2>Svi događaji u vašem kalendaru</h2>'
            '<p>Pretplatite se jednom i događaji udruženja stižu sami u kalendar na telefonu ili računaru. Kada dodamo novi događaj, pojaviće se i kod vas.</p>'
            '<p class="dodaj-kal"><a href="{{ROOT}}static/kalendar/ors.ics" data-webcal>{{IKONA:kalendar}}Pretplatite se na kalendar</a></p>'
            '<p class="kal-adresa"><span>Adresa kalendara:</span> <code data-kal-adresa data-notr>%s/static/kalendar/ors.ics</code></p>'
            '<p class="kal-adresa">Google kalendar: Ostali kalendari › + › Sa URL-a, pa nalepite adresu</p></div>') % SAJT_URL


# Kampanja za Svetski dan borbe protiv artritisa (svetski-dan-artritisa.html). Godine su u
# src/podaci/svetski-dan-artritisa.json (CMS: Događaji i vesti › Svetski dan artritisa › Godine), najnovija prva.
# Kad prođe 12. oktobar te godine, stranica sama najavljuje sledeću godinu, a prošla prelazi u „ranije godine“.
DANI_NEDELJE = ["ponedeljak", "utorak", "sreda", "četvrtak", "petak", "subota", "nedelja"]
DANI_NEDELJE_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _svetski_dan():
    """(aktuelna godina ili None, godina sledećeg 12. oktobra, ranije godine)."""
    godine = sorted(ucitaj("svetski-dan-artritisa.json").get("godine", []), key=lambda g: -int(g["godina"]))
    danas = date.fromisoformat(danas_beograd())
    if godine and date(int(godine[0]["godina"]), 10, 12) >= danas:
        return godine[0], int(godine[0]["godina"]), godine[1:]
    return None, danas.year + (0 if (danas.month, danas.day) <= (10, 12) else 1), godine


def _veze_kampanje(g):
    out = []
    for l in g.get("linkovi") or []:
        href = VEST_LINK.get(int(l["vest"])) if l.get("vest") else l.get("link")
        if href:
            out.append('<li><a href="%s">%s</a></li>' % (href, l["naziv"]))
    return '<ul class="kampanja-veze">%s</ul>' % "".join(out) if out else ""


def _slogan(g):
    return "„%s“" % g["slogan"] if g.get("slogan") else ""


def svetski_dan_ove_godine(ctx):
    g, god, _ = _svetski_dan()
    d12 = date(god, 10, 12)
    dan = "%s, 12. oktobar %d." % (DANI_NEDELJE[d12.weekday()].capitalize(), god)
    _par(dan, "%s, 12 October %d" % (DANI_NEDELJE_EN[d12.weekday()], god))
    naslov = "Svetski dan %d." % god
    _par(naslov, "World Arthritis Day %d" % god)
    _par("Ove godine", "This year")
    _par("Program", "Programme")
    delovi = ['<p class="kampanja-oznaka">%s</p>' % dan, '<h2 id="ove-godine-naslov">%s</h2>' % naslov]
    if g and g.get("slogan"):
        _par("Slogan:", "Slogan:")
        delovi.append('<p class="kampanja-slogan"><span class="vidljivo-samo-citacu">Slogan:</span> %s</p>' % _slogan(g))
    if g and g.get("opis"):
        delovi.append(g["opis"].strip())
    program = (g or {}).get("program") or []
    if program:
        stavke = ""
        for p in program:
            stavke += ('<li><p class="kampanja-kada">%s</p><h4>%s</h4>%s%s</li>'
                       % (p.get("kada", ""), p["naslov"], '<p class="kampanja-gde">%s</p>' % p["gde"] if p.get("gde") else "",
                          "<p>%s</p>" % p["opis"] if p.get("opis") else ""))
        delovi.append('<h3>Program</h3><ol class="kampanja-program">%s</ol>' % stavke)
    else:
        t = ("Program za %d. godinu objavljujemo krajem septembra, na ovoj stranici, u kalendaru događaja i u biltenu. "
             "Datum već sada možete da dodate u svoj kalendar." % god)
        _par(t, "We publish the %d programme at the end of September, on this page, in the events calendar and in the newsletter. "
                "You can already add the date to your calendar." % god)
        delovi.append('<p class="kampanja-najava">%s</p>' % t)
    if g:
        delovi.append(_veze_kampanje(g))
    dog = next((d for d in ctx["dogadjaji"] if d.get("svake_godine") and str(d.get("datum", ""))[5:10] == "10-12"), None)
    if dog:
        delovi.append(_dodaj_u_kalendar(dog))
    return ('<section class="kampanja-godina" id="ove-godine" aria-labelledby="ove-godine-naslov">'
            '<div class="kal" aria-hidden="true"><span class="d">12</span><span class="m">Okt</span><span class="g">%d</span></div>'
            '<div class="kampanja-telo">%s</div></section>' % (god, "".join(delovi)))


def svetski_dan_godine():
    _, _, ranije = _svetski_dan()
    out = ""
    for g in ranije:
        slogan = ' <span class="kampanja-godine-slogan">%s</span>' % _slogan(g) if g.get("slogan") else ""
        out += ('<li><h3><span class="kampanja-godine-godina">%s</span>%s</h3>%s%s</li>'
                % (g["godina"], slogan, (g.get("opis") or "").strip(), _veze_kampanje(g)))
    return '<ol class="kampanja-godine">%s</ol>' % out if out else ""


def lista_bolesti(bolesti):
    return '<ul class="bolesti-lista">%s</ul>' % "".join(
        '<li><a href="bolest-%s.html">%s<div>%s<span>%s</span></div></a></li>' % (b["slug"], ILUSTRACIJE[b["slug"]]() if b["slug"] in ILUSTRACIJE else "", b["naziv"], b["ukratko"]) for b in bolesti)


# Ilustracije za priču „Reumatske bolesti“ (alati/ilustracije-price.py pravi static/img/prica/il-*.svg), umesto stock fotografija.
ILUSTRACIJE_PRICE_BOLESTI = {
    "reumatoidni-artritis": ("il-ra-jutro",
        "Ilustracija: dve šake obuhvataju toplu šolju, zglobovi prstiju su označeni roze bojom, a kroz prozor izlazi sunce",
        "Illustration: two hands wrapped around a warm mug, with the finger joints marked in pink and the sun rising outside the window"),
    "lupus": ("il-lupus-sunce",
        "Ilustracija: žena sa šeširom stoji u hladu suncobrana dok jako sunce sija, a pored nje leti leptir",
        "Illustration: a woman in a sun hat stands in the shade of a parasol under a bright sun, with a butterfly beside her"),
    "sistemska-skleroza": ("il-ss-krema",
        "Ilustracija: jedna ruka nanosi kremu na nadlanicu druge, a pored su tople rukavice i pahulje",
        "Illustration: one hand applies cream to the back of the other, next to warm mittens and snowflakes"),
    "aksijalni-spondiloartritis": ("il-spa-ledja",
        "Ilustracija: osoba se isteže na prostirci sa rukama iznad glave, a kičma je označena isprekidanom zelenom linijom",
        "Illustration: a person stretches on a mat with arms above the head, with the spine shown as a dashed green line"),
    "psorijazni-artritis": ("il-psa-koza",
        "Ilustracija: podlaktica sa roze promenama na koži i šaka sa otečenim prstom i tačkicama na noktu, a pored je krema",
        "Illustration: a forearm with pink skin patches and a hand with a swollen finger and pitted nail, next to a jar of cream"),
    "fibromijalgija": ("il-fm-umor",
        "Ilustracija: žena se uveče odmara na kauču pod ćebetom, a roze tačke pokazuju bolna mesta po telu",
        "Illustration: a woman rests on a sofa under a blanket in the evening, with pink spots showing painful places on the body"),
    "osteoporoza": ("il-op-kost",
        "Ilustracija: kost sa poroznom unutrašnjošću, a pored su čaša mleka, sunce i teg",
        "Illustration: a bone with a porous interior, next to a glass of milk, the sun and a dumbbell"),
    "osteoartroza": ("il-oa-koleno",
        "Ilustracija: stariji čovek šeta, a uvećan prikaz kolena pokazuje istanjenu hrskavicu između kostiju",
        "Illustration: an older man out for a walk, with a close-up of the knee showing thinned cartilage between the bones"),
    "juvenilni-artritis": ("il-jia-dete",
        "Ilustracija: dete šutira loptu dok roditelj stoji pored, a koleno deteta je označeno roze bojom",
        "Illustration: a child kicks a ball while a parent stands nearby, with the child's knee marked in pink"),
    "sjogrenov-sindrom": ("il-sj-oci",
        "Ilustracija: žena zabacuje glavu i ukapava veštačke suze, a pored su čaša vode i kapljice",
        "Illustration: a woman tilts her head back to put in artificial tears, next to a glass of water and droplets"),
    "giht": ("il-gh-stopalo",
        "Ilustracija: stopalo odmara na jastuku, nožni palac je označen roze sjajem, a pored su obloga sa ledom i čaša vode",
        "Illustration: a foot rests on a cushion with the big toe marked by a pink glow, next to an ice pack and a glass of water"),
    "polimijalgija-reumatika": ("il-pmr-jutro",
        "Ilustracija: stariji čovek sedi na ivici kreveta ujutru, a ramena i kukovi su označeni roze sjajem",
        "Illustration: an older man sits on the edge of the bed in the morning, with his shoulders and hips marked by a pink glow"),
    "vaskulitisi": ("il-vas-sudovi",
        "Ilustracija: krvni sud koji se grana u sve manje sudove, sa uvećanim presekom upaljenog zida",
        "Illustration: a blood vessel branching into smaller and smaller vessels, with an enlarged cross-section of an inflamed wall"),
    "dermatomiozitis-polimiozitis": ("il-mio-stepenice",
        "Ilustracija: žena se penje uz stepenice držeći se za rukohvat, a butine i ramena su označeni roze sjajem",
        "Illustration: a woman climbs the stairs holding the handrail, with her thighs and shoulders marked by a pink glow"),
}


def prica_bolesti(bolesti):
    """Stranica Reumatske bolesti kao priča: jedna bolest po sekciji, ilustracija, kratak opis i „Saznajte više →“."""
    _par("Ilustracija: ORS", "Illustration: ORS")
    out, n = [], 0
    for b in bolesti:
        blok = {"id": b["slug"], "naslov": b["naziv"], "link": "bolest-%s.html" % b["slug"],
                "tekst": '<p class="prica-lid">%s</p><p>%s</p>' % (b["ukratko"], b["uvod"])}
        il = ILUSTRACIJE_PRICE_BOLESTI.get(b["slug"])
        if il:
            ime, alt, alt_en = il
            _par(alt, alt_en)
            blok.update(slika="/static/img/prica/%s.svg" % ime, alt=alt, sirina=1200, visina=900, izvor="Ilustracija: ORS")
        out.append(blok_prica(blok, n % 2 == 1))
        n += 1
    return "\n".join(out)


# ---------------------------------------------------------------- prošireni tekstovi o bolestima
EN_PAROVI = []
TEKSTOVI_BOLESTI = {}   # (srpski segment, engleski segment) za rečnik engleske verzije


def ucitaj_tekstove_bolesti():
    """Čita src/podaci/bolesti-tekst/*.txt (format je opisan na vrhu 1.txt)."""
    tekstovi = {}
    fasc = os.path.join(SRC, "podaci", "bolesti-tekst")
    if not os.path.isdir(fasc):
        return tekstovi
    for ime in sorted(os.listdir(fasc)):
        redovi = [r.rstrip("\n") for r in open(os.path.join(fasc, ime), encoding="utf-8")]
        b = sek = None
        i = 0
        while i < len(redovi):
            r = redovi[i].strip()
            i += 1
            if not r or r.startswith("#") and not r.startswith("## "):
                continue
            if r.startswith("== "):
                b = tekstovi.setdefault(r[3:].strip(), {"sekcije": [], "linkovi": [], "pregled": []})
                continue
            if r.startswith("pregled:"):
                pid, sr, en_, sr_o, en_o, sl = [x.strip() for x in r[8:].split("|")]
                b["pregled"].append((pid, sr, sr_o, sl))
                EN_PAROVI.append((sr, en_)); EN_PAROVI.append((sr_o, en_o))
                continue
            if r.startswith("slika:"):
                sek["slike"].append(r[6:].strip())
                continue
            if r.startswith("## "):
                pol = [x.strip() for x in r[3:].split("|")]
                sid, sr, en_ = pol[:3]
                sek = {"id": sid, "naslov": sr, "blokovi": [], "slike": [], "dodatak": "dodatak" in pol[3:]}
                b["sekcije"].append(sek)
                EN_PAROVI.append((sr, en_))
                continue
            if r.startswith("link:"):
                url, sr, en_, sr_k, en_k = [x.strip() for x in r[5:].split("|")]
                b["linkovi"].append((url, sr, en_, sr_k, en_k))
                continue
            vrsta, tekst = r.split(":", 1)
            tekst = tekst.strip()
            prevod = ""
            if i < len(redovi) and redovi[i].startswith("= "):
                prevod = redovi[i][2:].strip()
                i += 1
            sek["blokovi"].append((vrsta, tekst))
            if prevod and vrsta == "mit":
                for a_, b_ in zip(tekst.split(" | "), prevod.split(" | ")):
                    EN_PAROVI.append((a_.strip(), b_.strip()))
            elif prevod:
                EN_PAROVI.append((tekst, prevod))
    return tekstovi


# Originalne ilustracije ORS (alati/ilustracije-spa.py); natpisi su u HTML-u radi prevoda i ćirilice
IL = "{{ROOT}}static/img/bolesti/ilustracije/"
ILUSTRACIJE_BOLESTI = {
    "tok": {"vrsta": "paneli", "paneli": [
        ("spa-zdrava", 260, 320, "Tri zdrava pršljena sa diskovima između njih", "Three healthy vertebrae with discs between them",
         "Zdrava kičma", "Healthy spine",
         "Pršljenovi su odvojeni elastičnim diskovima, pa se kičma slobodno savija.", "The vertebrae are separated by flexible discs, so the spine bends freely."),
        ("spa-upala", 260, 320, "Isti pršljenovi sa zapaljenjem označenim roze bojom na ivicama i malim zglobovima", "The same vertebrae with inflammation shown in pink at the edges and small joints",
         "Zapaljenje", "Inflammation",
         "Zapaljenje zahvata ivice pršljenova i male zglobove kičme. Javljaju se bol i jutarnja ukočenost.", "Inflammation affects the edges of the vertebrae and the small joints of the spine, causing pain and morning stiffness."),
        ("spa-srastanje", 260, 320, "Pršljenovi srasli u jedan koštani blok, diskovi su tanki", "Vertebrae fused into one bony block, with thin discs",
         "Srastanje", "Fusion",
         "Kod dela obolelih nova kost premošćava diskove i spaja pršljenove, pa kičma postaje kruta („bambusova kičma“).", "In some people new bone bridges the discs and joins the vertebrae, so the spine becomes stiff (\"bamboo spine\")."),
    ], "opis": ("Kako bolest može da napreduje: bočni prikaz tri pršljena slabinskog dela kičme. Savremeno lečenje i redovne vežbe mogu da uspore ili spreče srastanje. Ilustracija: ORS.",
                "How the disease can progress: side view of three vertebrae in the lower back. Modern treatment and regular exercise can slow or prevent fusion. Illustration: ORS.")},
    "drzanje": {"vrsta": "paneli", "paneli": [
        ("spa-drzanje", 380, 420, "Dve figure iz profila: levo uspravno držanje, desno pognuto držanje sa savijenim gornjim delom leđa", "Two figures in profile: upright posture on the left, stooped posture with a rounded upper back on the right",
         "Uspravno i pognuto držanje", "Upright and stooped posture",
         "Levo: kičma ima prirodne krivine, a glava je iznad ramena. Desno: kod uznapredovale bolesti grudni deo kičme se savija napred, a glava se pomera ispred tela.",
         "Left: the spine has its natural curves and the head is above the shoulders. Right: in advanced disease the upper back curves forward and the head moves in front of the body."),
    ], "opis": ("Vežbe za držanje i disanje, uz lečenje, pomažu da se sačuva uspravno držanje. Ilustracija: ORS.",
                "Posture and breathing exercises, together with treatment, help keep an upright posture. Illustration: ORS.")},
    "karlica": {"vrsta": "legenda", "slika": ("spa-karlica", 420, 330, "Karlica spreda sa krsnom kosti u sredini; levi krsno-bedreni zglob je zdrav, desni je upaljen",
                                            "The pelvis from the front with the sacrum in the middle; the left sacroiliac joint is healthy and the right one is inflamed"),
        "stavke": [("Zdrav krsno-bedreni zglob: uzan i ravnomeran zglobni prostor.", "Healthy sacroiliac joint: a narrow, even joint space."),
                   ("Sakroiliitis: zapaljenje krsno-bedrenog zgloba, obično prvo mesto koje bolest zahvata. Rano se vidi na magnetnoj rezonanci, a kasnije i na rendgenu.",
                    "Sacroiliitis: inflammation of the sacroiliac joint, usually the first place the disease affects. It shows early on MRI and later also on X-ray.")],
        "boje": ["rezeda", "roze"],
        "opis": ("Krsno-bedreni (sakroilijačni) zglobovi povezuju krsnu kost sa karlicom. Ilustracija: ORS.",
                 "The sacroiliac joints connect the sacrum to the pelvis. Illustration: ORS.")},
    "telo": {"vrsta": "legenda", "slika": ("spa-telo", 300, 440, "Silueta tela sa 7 označenih mesta koja bolest može da zahvati", "Body outline with 7 marked places the disease can affect"),
        "stavke": [("Oči: uveitis, crveno i bolno oko", "Eyes: uveitis, a red and painful eye"),
                   ("Srce i krvni sudovi", "Heart and blood vessels"),
                   ("Creva: Kronova bolest ili ulcerozni kolitis", "Bowel: Crohn's disease or ulcerative colitis"),
                   ("Kičma i krsno-bedreni zglobovi, kao i kosti (osteoporoza)", "Spine and sacroiliac joints, as well as bones (osteoporosis)"),
                   ("Koža i nokti: psorijaza, na primer na laktovima", "Skin and nails: psoriasis, for example on the elbows"),
                   ("Kolena i drugi zglobovi ruku i nogu: otok", "Knees and other joints of the arms and legs: swelling"),
                   ("Pete i tetive: bol na mestu pripoja tetive", "Heels and tendons: pain where the tendon attaches")],
        "opis": ("Delovi tela koje spondiloartritis može da zahvati osim kičme. Ilustracija: ORS.",
                 "Parts of the body that spondyloarthritis can affect besides the spine. Illustration: ORS.")},
}


# Reumatoidni artritis i lupus (alati/ilustracije-ra-lupus.py)
ILUSTRACIJE_BOLESTI.update({
    "ra-tok": {"vrsta": "paneli", "paneli": [
        ("ra-faza-0", 200, 320, "Zdravo koleno spreda: glatka hrskavica na krajevima kostiju i tanka sinovijalna opna", "A healthy knee from the front: smooth cartilage on the ends of the bones and a thin synovial membrane",
         "Zdrav zglob", "Healthy joint",
         "Glatka hrskavica, tanka sinovijalna opna i bez zapaljenja.", "Smooth cartilage, a thin synovial membrane and no inflammation."),
        ("ra-faza-1", 200, 320, "Koleno sa upaljenom sinovijalnom opnom označenom roze bojom; hrskavica je još cela", "A knee with an inflamed synovial membrane shown in pink; the cartilage is still whole",
         "1. Rana faza", "1. Early stage",
         "Bol, otok i ukočenost. Sinovijalna opna je upaljena, ali zglob još nema trajnih promena.", "Pain, swelling and stiffness. The synovial membrane is inflamed, but the joint has no permanent changes yet."),
        ("ra-faza-2", 200, 320, "Koleno sa zadebljanom upaljenom opnom i prvim oštećenjima hrskavice i kosti", "A knee with a thickened, inflamed membrane and the first damage to cartilage and bone",
         "2. Aktivna bolest", "2. Active disease",
         "Zapaljenje traje, opna se zadebljava i počinje da razgrađuje hrskavicu i kost.", "The inflammation continues, the membrane thickens and starts to break down cartilage and bone."),
        ("ra-faza-3", 200, 320, "Koleno bez hrskavice, sa suženim zglobnim prostorom, vezivnim tkivom i oštećenjima kosti", "A knee without cartilage, with a narrowed joint space, fibrous tissue and bone damage",
         "3. Oštećenje zgloba", "3. Joint damage",
         "Hrskavica je razgrađena, zglobni prostor se sužava, stvara se vezivno tkivo, a na kostima se vide oštećenja (erozije).", "The cartilage has broken down, the joint space narrows, fibrous tissue forms and the bones show damage (erosions)."),
        ("ra-faza-4", 200, 320, "Koleno u kome su butna kost i golenjača srasle u jednu kost", "A knee in which the thigh bone and shin bone have fused into one bone",
         "4. Srastanje", "4. Fusion",
         "Posle dugotrajnog zapaljenja bez lečenja kosti mogu da srastu, pa zglob gubi pokretljivost.", "After long-lasting untreated inflammation the bones can fuse, so the joint loses its movement."),
    ], "opis": ("Kako RA može da napreduje bez lečenja, prikazano na kolenu spreda. Uz rano i redovno lečenje većina obolelih ne dolazi do kasnih faza. Ilustracija: ORS.",
                "How RA can progress without treatment, shown on a knee from the front. With early and regular treatment most people never reach the late stages. Illustration: ORS.")},
    "ra-zglob": {"vrsta": "legenda", "slika": ("ra-poredjenje", 470, 320,
        "Dva kolena spreda: levo zdrav zglob, desno zglob sa upaljenom, zadebljanom sinovijalnom opnom, oštećenom hrskavicom i imunskim ćelijama oko zgloba",
        "Two knees from the front: a healthy joint on the left, and on the right a joint with an inflamed, thickened synovial membrane, damaged cartilage and immune cells around it"),
        "stavke": [("Hrskavica: glatki sloj na krajevima kostiju", "Cartilage: the smooth layer on the ends of the bones"),
                   ("Sinovijalna opna: tanak sloj koji oblaže zglob iznutra", "Synovial membrane: a thin layer lining the inside of the joint"),
                   ("Zglobna tečnost", "Joint fluid"),
                   ("Kod RA opna je upaljena i zadebljana i stvara višak tečnosti", "In RA the membrane is inflamed and thickened and makes too much fluid"),
                   ("Hrskavica i kost se vremenom razgrađuju (erozije)", "Cartilage and bone break down over time (erosions)"),
                   ("Imunski sistem greškom napada sopstveni zglob", "The immune system attacks the joint by mistake")],
        "boje": ["rezeda", "rezeda", "rezeda", "roze", "roze", "roze"],
        "opis": ("Levo zdrav zglob, desno zglob sa reumatoidnim artritisom. Ilustracija: ORS.",
                 "A healthy joint on the left and a joint with rheumatoid arthritis on the right. Illustration: ORS.")},
    "ra-artroza": {"vrsta": "paneli", "paneli": [
        ("ra-artroza", 200, 320, "Koleno sa artrozom: stanjena hrskavica, sužen zglobni prostor i koštani izraštaji na ivicama", "A knee with osteoarthritis: thinned cartilage, a narrowed joint space and bony spurs at the edges",
         "Artroza", "Osteoarthritis",
         "Hrskavica se troši i stanjuje, a na ivicama kostiju rastu koštani izraštaji. Najčešće zahvata kolena i kukove.", "The cartilage wears and thins, and bony spurs grow at the edges of the bones. It most often affects the knees and hips."),
        ("ra-faza-2", 200, 320, "Koleno sa reumatoidnim artritisom: upaljena, zadebljana opna i oštećenja hrskavice i kosti", "A knee with rheumatoid arthritis: an inflamed, thickened membrane and damage to cartilage and bone",
         "Reumatoidni artritis", "Rheumatoid arthritis",
         "Zapaljenska autoimuna bolest: upaljena sinovijalna opna razgrađuje hrskavicu i kost. Najčešće zahvata male zglobove šaka i stopala.", "An inflammatory autoimmune disease: the inflamed synovial membrane breaks down cartilage and bone. It most often affects the small joints of the hands and feet."),
    ], "opis": ("Artroza i RA nisu ista bolest i leče se drugim lekovima. Ilustracija: ORS.",
                "Osteoarthritis and RA are not the same disease and are treated with different medicines. Illustration: ORS.")},
    "ra-simptomi": {"vrsta": "ikone", "stavke": [
        ("ra-ik-otok", "Bol, otok i toplota u više zglobova", "Pain, swelling and warmth in several joints"),
        ("ra-ik-jutro", "Jutarnja ukočenost duža od pola sata", "Morning stiffness lasting more than half an hour"),
        ("ra-ik-stopalo", "Bol pri hodu, kao po kamenčićima", "Pain when walking, as if on pebbles"),
        ("ra-ik-umor", "Umor i malaksalost", "Tiredness and weakness")],
        "opis": ("Najčešći prvi znaci reumatoidnog artritisa. Ilustracija: ORS.", "The most common early signs of rheumatoid arthritis. Illustration: ORS.")},
    "ra-dijagnoza": {"vrsta": "ikone", "stavke": [
        ("ra-ik-krv", "Analize krvi: SE i CRP", "Blood tests: ESR and CRP"),
        ("ra-ik-antitela", "Antitela: RF i anti-CCP", "Antibodies: RF and anti-CCP"),
        ("ra-ik-ultrazvuk", "Ultrazvuk zglobova", "Joint ultrasound"),
        ("ra-ik-rendgen", "Rendgen šaka i stopala", "X-ray of the hands and feet")],
        "opis": ("Reumatolog postavlja dijagnozu na osnovu pregleda, tegoba i analiza. Ilustracija: ORS.",
                 "A rheumatologist makes the diagnosis based on the examination, symptoms and test results. Illustration: ORS.")},
    "ra-lecenje": {"vrsta": "ikone", "stavke": [
        ("ra-ik-tablete", "Lekovi koji menjaju tok bolesti, kao metotreksat", "Disease-modifying medicines such as methotrexate"),
        ("ra-ik-injekcija", "Biološki i ciljani lekovi", "Biologic and targeted medicines"),
        ("ra-ik-vezbe", "Fizikalna terapija i vežbe", "Physiotherapy and exercise"),
        ("ra-ik-pomagala", "Pomagala za zaštitu zglobova", "Aids that protect the joints")],
        "opis": ("Lečenje vodi reumatolog, a cilj je remisija ili niska aktivnost bolesti. Ilustracija: ORS.",
                 "Treatment is led by a rheumatologist, and the goal is remission or low disease activity. Illustration: ORS.")},
    "lup-koza": {"vrsta": "paneli", "paneli": [
        ("lup-akutni", 240, 240, "Lice bez crta sa crvenilom u obliku leptira preko obraza i nosa i suncem u uglu", "A featureless face with butterfly-shaped redness over the cheeks and nose and the sun in the corner",
         "Akutni kožni lupus", "Acute cutaneous lupus",
         "Crvenilo lica u obliku leptira preko obraza i nosa, često posle izlaganja suncu.", "Butterfly-shaped redness over the cheeks and nose, often after sun exposure."),
        ("lup-subakutni", 240, 240, "Ramena i gornji deo leđa sa prstenastim crvenim promenama i suncem u uglu", "Shoulders and upper back with ring-shaped red patches and the sun in the corner",
         "Subakutni kožni lupus", "Subacute cutaneous lupus",
         "Prstenaste ili ljuspaste crvene promene na ramenima, leđima i rukama, na delovima izloženim suncu. Obično ne ostavljaju ožiljke.", "Ring-shaped or scaly red patches on the shoulders, back and arms, on skin exposed to the sun. They usually do not leave scars."),
        ("lup-diskoidni", 240, 240, "Glava otpozadi sa okruglim mestom bez kose i okruglim promenama na vratu i uhu", "The back of a head with a round bald patch and round patches on the neck and ear",
         "Diskoidni lupus", "Discoid lupus",
         "Okrugle ljuspaste promene koje mogu da ostave ožiljke. Na koži glave na tom mestu kosa može trajno da opadne.", "Round, scaly patches that can leave scars. On the scalp the hair in that spot can be lost for good."),
    ], "opis": ("Oblici kožnog lupusa. Mogu da se jave sami ili uz sistemski lupus. Ilustracija: ORS.",
                "Forms of cutaneous lupus. They can occur on their own or together with systemic lupus. Illustration: ORS.")},
    "lup-telo": {"vrsta": "legenda", "slika": ("lup-telo", 300, 440, "Silueta tela sa 8 označenih mesta na kojima se javljaju simptomi lupusa", "Body outline with 8 marked places where lupus symptoms appear"),
        "stavke": [("Izražen umor i povremeno povišena temperatura", "Severe tiredness and an occasional raised temperature"),
                   ("Bolovi i otok zglobova, najčešće šaka, ručja i kolena", "Joint pain and swelling, most often in the hands, wrists and knees"),
                   ("Crvenilo lica u obliku leptira preko obraza i nosa", "Butterfly-shaped redness over the cheeks and nose"),
                   ("Ranice u ustima i nosu, pojačano opadanje kose", "Sores in the mouth and nose, increased hair loss"),
                   ("Bleđenje i plavljenje prstiju na hladnoći (Rejnoov fenomen)", "Fingers turning pale and blue in the cold (Raynaud's phenomenon)"),
                   ("Bol u grudima pri dubokom udahu", "Chest pain when breathing in deeply"),
                   ("Otoci nogu i penušav urin kao znak zahvatanja bubrega", "Swollen legs and foamy urine as a sign of kidney involvement"),
                   ("Promene u krvnoj slici", "Changes in the blood count")],
        "opis": ("Najčešći simptomi lupusa. Retko se javljaju svi odjednom, a kod svake osobe bolest izgleda drugačije. Ilustracija: ORS.",
                 "The most common symptoms of lupus. They rarely all appear at once, and the disease looks different in each person. Illustration: ORS.")},
    "lup-uzroci": {"vrsta": "ikone", "stavke": [
        ("lup-ik-nasledje", "Nasleđe", "Heredity"),
        ("lup-ik-hormoni", "Ženski hormoni", "Female hormones"),
        ("lup-ik-uv", "Ultraljubičasto zračenje sunca", "Ultraviolet radiation from the sun"),
        ("lup-ik-virus", "Virusne infekcije i stres", "Viral infections and stress"),
        ("lup-ik-pusenje", "Pušenje", "Smoking")],
        "opis": ("Šta doprinosi nastanku lupusa i pogoršanjima. Lupus nije zarazan. Ilustracija: ORS.",
                 "What contributes to lupus and its flares. Lupus is not contagious. Illustration: ORS.")},
    "lup-sunce": {"vrsta": "ikone", "stavke": [
        ("lup-ik-krema", "Krema sa faktorom 50", "Sunscreen with SPF 50"),
        ("lup-ik-sesir", "Šešir", "A hat"),
        ("lup-ik-odeca", "Odeća dugih rukava", "Long-sleeved clothing"),
        ("lup-ik-sat", "Izbegavanje sunca između 11 i 16 časova", "Avoiding the sun between 11 and 16 h")],
        "opis": ("Zaštita od sunca tokom cele godine. Ilustracija: ORS.", "Sun protection all year round. Illustration: ORS.")},
})


def figura_ilustracije(ime):
    f = ILUSTRACIJE_BOLESTI.get(ime)
    if not f:
        return ""
    _par(*f["opis"])
    slika = lambda n, w, h, alt: '<img src="%s%s.svg" alt="%s" width="%d" height="%d" loading="lazy" decoding="async">' % (IL, n, html.escape(alt), w, h)
    if f["vrsta"] == "ikone":
        stavke = ""
        for n, sr, en_ in f["stavke"]:
            img = '<img src="%s%s.svg" alt="" width="160" height="160" loading="lazy" decoding="async">' % (IL, n)
            _par(sr, en_)
            EN_PAROVI.append((img + "<span>%s</span>" % sr, img + "<span>%s</span>" % en_))
            stavke += '<li>%s<span>%s</span></li>' % (img, sr)
        return '<figure class="ilustracija il-ikone"><ul class="il-ikone-lista il-n%d">%s</ul><figcaption>%s</figcaption></figure>' % (len(f["stavke"]), stavke, f["opis"][0])
    if f["vrsta"] == "paneli":
        paneli = ""
        for n, w, h, alt, alt_en, nas, nas_en, op, op_en in f["paneli"]:
            _par(alt, alt_en); _par(nas, nas_en); _par(op, op_en)
            paneli += '<div class="il-panel">%s<p class="il-naslov">%s</p><p class="il-opis">%s</p></div>' % (slika(n, w, h, alt), nas, op)
        return '<figure class="ilustracija il-%d">%s<figcaption>%s</figcaption></figure>' % (len(f["paneli"]), '<div class="il-paneli">%s</div>' % paneli, f["opis"][0])
    n, w, h, alt, alt_en = f["slika"]
    _par(alt, alt_en)
    boje = f.get("boje", [])
    stavke = ""
    for i, (sr, en_) in enumerate(f["stavke"]):
        _par(sr, en_)
        stavke += '<li class="il-%s">%s</li>' % (boje[i] if i < len(boje) else "roze", sr)
    return ('<figure class="ilustracija il-legenda"><div class="il-raspored"><div class="il-panel">%s</div><ol class="il-stavke">%s</ol></div><figcaption>%s</figcaption></figure>'
            % (slika(n, w, h, alt), stavke, f["opis"][0]))



def html_sekcije(blokovi, kao_listu=False):
    out, lista = [], []
    q = None
    mitovi, ol = [], []
    for vrsta, t in blokovi + [("kraj", "")]:
        if vrsta != "li" and lista:
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % x for x in lista))
            lista = []
        if vrsta != "mit" and mitovi:
            out.append('<dl class="mitovi">%s</dl>' % "".join("<dt>%s</dt><dd>%s</dd>" % m for m in mitovi))
            mitovi = []
        if vrsta != "ol" and ol:
            out.append("<ol>%s</ol>" % "".join("<li>%s</li>" % x for x in ol))
            ol = []
        if vrsta == "li":
            lista.append(t)
        elif vrsta == "mit":
            mitovi.append(tuple(x.strip() for x in t.split(" | ", 1)))
        elif vrsta == "ol":
            ol.append(t)
        elif vrsta == "p":
            out.append("<p>%s</p>" % t)
        elif vrsta == "ilustracija":
            out.append(figura_ilustracije(t))
        elif vrsta == "q":
            q = t
        elif vrsta == "a":
            out.append('<details class="pitanje"><summary>%s</summary><p>%s</p></details>' % (q, t))
    return out if kao_listu else "".join(out)


# Bolesti sa „vodičkim“ rasporedom (pregled sa slikama, fotografije, harmonike), po uzoru na vodic-osteoporoza
SLIKE_BOLESTI = os.path.join(STATIC, "img", "bolesti")
CEO_DEO = {"mitovi", "pitanja-lekaru", "koraci", "hitno", "pitanja", "zapaljenski-bol"}


def _izvori_slika_bolesti():
    p = os.path.join(SLIKE_BOLESTI, "izvori.json")
    if not os.path.exists(p):
        return {}
    return {x["ime"]: x for x in json.load(open(p, encoding="utf-8"))
            if os.path.exists(os.path.join(SLIKE_BOLESTI, "ilustracije", x["ime"] + ".svg") if x.get("ilustracija")
                              else os.path.join(SLIKE_BOLESTI, x["ime"] + ".jpg"))}


def figura_bolesti(ime, izvori):
    s = izvori.get(ime)
    if not s:
        return ""
    _par(s["alt_sr"], s["alt_en"])
    if s.get("ilustracija"):   # sopstvena ilustracija ORS-a (alati/ilustracije-bolesti-nove.py), 3:2
        return ('<figure class="hrana-slika hrana-slika-siroka"><img src="{{ROOT}}static/img/bolesti/ilustracije/%s.svg" alt="%s" width="1200" height="800" loading="lazy" decoding="async">'
                '<figcaption>Ilustracija: ORS</figcaption></figure>' % (ime, html.escape(s["alt_sr"])))
    utm = "?utm_source=ors_rs&utm_medium=referral"
    p = "{{ROOT}}static/img/bolesti/"
    return ('<figure class="hrana-slika hrana-slika-siroka"><img src="%s%s.jpg" srcset="%s%s-640.jpg 640w, %s%s.jpg 1200w" sizes="(min-width: 1000px) 760px, 100vw" alt="%s" width="1200" height="800" loading="lazy" decoding="async">'
            '<figcaption>Foto: <a href="%s" rel="noopener"><span data-notr>%s</span></a>, <a href="https://unsplash.com/%s" rel="noopener">Unsplash</a></figcaption></figure>'
            % (p, ime, p, ime, p, ime, html.escape(s["alt_sr"]), html.escape(s["autor_url"] + utm), html.escape(s["autor"]), utm))


def sekcija_vodic(x, izvori):
    out = ""
    if x.get("dodatak"):
        out += '<p class="dodatak-oznaka">Dodatak ORS sajta · nacrt za stručnu proveru</p>'
    out += "".join(figura_bolesti(i, izvori) for i in x.get("slike", []))
    b = html_sekcije(x["blokovi"], kao_listu=True)
    n = len(b) if x["id"] in CEO_DEO else 1
    if n == 1 and len(b) > 1 and b[0].startswith("<figure"):
        n = 2    # ilustracija na početku: vidljiv ostaje i prvi pasus
    while n < len(b) and b[n].startswith("<figure"):
        n += 1   # ilustracija posle vidljivog pasusa ostaje vidljiva
    out += "".join(b[:n])
    if b[n:]:
        out += ('<details class="vise"><summary>Pročitajte ceo tekst<span class="vidljivo-samo-citacu">: %s</span></summary>%s</details>'
                % (x["naslov"], "".join(b[n:])))
    return out


def pregled_bolesti(pregled, izvori):
    stavke = ""
    for pid, n, opis, ime in pregled:
        img = ('<img src="{{ROOT}}static/img/bolesti/%s" alt="" width="640" height="427" loading="lazy" decoding="async">'
               % (("ilustracije/%s.svg" if izvori[ime].get("ilustracija") else "%s-640.jpg") % ime)) if ime in izvori else ""
        stavke += '<li><a href="#%s">%s<span class="pregled-naslov">%s</span><span class="pregled-opis">%s</span></a></li>' % (pid, img, n, opis)
    return ('<nav class="ishrana-pregled" aria-labelledby="pregled-naslov"><h2 id="pregled-naslov">Kratak pregled</h2>'
            '<p>Izaberite temu ili čitajte redom; duži delovi teksta otvaraju se na „Pročitajte ceo tekst“.</p><ul>%s</ul>'
            '<button type="button" class="dugme dugme-obrub dugme-mali otvori-sve" hidden>Otvorite sve delove teksta</button></nav>') % stavke


def linkovi_bolesti(linkovi):
    stavke = []
    for url, sr, en_, sr_k, en_k in linkovi:
        spolja = url.startswith("http")
        atr = ' target="_blank" rel="noopener"' if spolja else ""
        sr_li = '<a href="%s"%s>%s</a><span>%s</span>' % (url, atr, sr, sr_k)
        en_li = '<a href="%s"%s>%s</a><span>%s</span>' % (url, atr, en_, en_k)
        EN_PAROVI.append((sr_li, en_li))
        stavke.append('<li class="%s">%s</li>' % ("spolja" if spolja else "unutra", sr_li))
    return '<section class="korisni-linkovi" aria-labelledby="linkovi"><h2 id="linkovi">Korisni linkovi</h2><ul>%s</ul></section>' % "".join(stavke)


def stranica_bolesti(b):
    sekcije = [("sta-je", "Šta je %s?" % b["naziv_mali"], b["sta_je"]), ("simptomi", "Prvi znaci i simptomi", b["simptomi"]),
               ("lecenje", "Kako se leči", b["lecenje"]), ("zivot", "Život sa bolešću", b["zivot"])]
    tekst = TEKSTOVI_BOLESTI.get(b["slug"])
    if tekst:
        if tekst.get("pregled"):
            izv = _izvori_slika_bolesti()
            sekcije = [(x["id"], x["naslov"], sekcija_vodic(x, izv)) for x in tekst["sekcije"]]
        else:
            sekcije = [(x["id"], x["naslov"], html_sekcije(x["blokovi"])) for x in tekst["sekcije"]]
    telo = ""
    if b.get("ukratko3"):
        _par(*b["ukratko3"])
        telo += ('<section class="ukratko" aria-labelledby="ukratko-naslov"><h2 id="ukratko-naslov">Ukratko</h2><p>%s</p>'
                 '<p class="lako-link"><a href="lako-za-citanje.html#bolest-%s">Pročitajte jednostavnije, kratkim rečenicama</a></p></section>') % (b["ukratko3"][0], b["slug"])
    if tekst and tekst.get("pregled"):
        telo += pregled_bolesti(tekst["pregled"], _izvori_slika_bolesti())
    for sid, nasl, sad in sekcije:
        telo += '<h2 id="%s">%s</h2>%s' % (sid, nasl, sad)
    if b.get("ors"):
        telo += '<div class="istaknuto"><h3>Šta ORS nudi</h3>%s</div>' % b["ors"]
    if tekst and tekst["linkovi"]:
        telo += linkovi_bolesti(tekst["linkovi"])
    telo += ('<div class="napomena"><p><strong>Važno:</strong> tekst je informativan i ne zamenjuje pregled kod lekara. '
             'Dijagnozu postavlja i terapiju određuje reumatolog. Stručni pregled teksta: %s.</p></div>') % b.get("pregledao", "u pripremi")
    toc = "".join('<li><a href="#%s">%s</a></li>' % (s, n) for s, n, _ in sekcije) + ('<li><a href="#linkovi">Korisni linkovi</a></li>' if tekst and tekst["linkovi"] else "")
    grupe = {}
    for naslov_m, link_m in b.get("materijali", []):
        kljuc = re.sub(r"\s*\((PDF|čitajte na sajtu)\)$", "", naslov_m)
        g = grupe.setdefault(kljuc, {})
        g["pdf" if re.search(r"\.pdf", link_m, re.I) else "strana"] = link_m
    materijali = "".join(kartica_materijala(k, g.get("pdf"), g.get("strana"), kompaktno=True) if g.get("pdf")
                         else '<li><a href="%s">%s</a></li>' % (g["strana"], k) for k, g in grupe.items())
    bocno = ('<aside class="bocno sidebar"><div class="okvir"><h2>Na ovoj stranici</h2><ul class="sadrzaj-stranice">%s</ul></div>'
             '<div class="okvir okvir-rezeda"><h2>Imate pitanje?</h2><p>Helper je osoba koja i sama živi sa reumatskom bolešću i zna kako je.</p>'
             '<a class="tel" href="tel:+381603344692" data-notr>060 33 44 692</a><a class="dugme dugme-rezeda dugme-mali" href="podrska.html">Svi helperi</a></div>'
             '%s%s</aside>') % (toc, ('<div class="okvir"><h2>Materijali</h2><ul class="materijali-kartice">%s</ul></div>' % materijali) if materijali else "",
                                ('<div class="okvir"><h2>Iz naših vesti</h2>%s</div>' % lista_tema_kratko(ARHIVA, b["slug"], 4))
                                if any(b["slug"] in a["teme"] for a in ARHIVA) else "")
    LD_STRANE["bolest-%s.html" % b["slug"]] = [{"@type": "MedicalWebPage", "audience": {"@type": "Patient"},
        "about": {"@type": "MedicalCondition", "name": b["naziv"]}}]
    seo = b.get("seo", {})
    if seo:
        _par(*seo["naslov"])
        _par(seo["naslov"][0] + " | ORS", seo["naslov"][1] + " | ORS")
        _par(*seo["opis"])
    meta = {"naslov": b["naziv"], "opis": seo["opis"][0] if seo else b["ukratko"], "seo_naslov": seo["naslov"][0] if seo else None,
            "meni": "bolesti", "mrvice": [("Reumatske bolesti", "bolesti.html")], "uvod": b["uvod"],
            "ilustracija": ILUSTRACIJE[b["slug"]]() if b["slug"] in ILUSTRACIJE else ""}
    return meta, '<div class="wrap sadrzaj-raspored"><article class="tekst">%s</article>%s</div>' % (telo, bocno)


# ---------------------------------------------------------------- lekovi (src/podaci/lekovi.json)
KATEGORIJE_LEKOVA = [("bio", "Biološki lekovi", "Biologics"), ("jak", "Ciljani lekovi u tabletama (JAK inhibitori)", "Targeted tablets (JAK inhibitors)"),
                     ("klasicni", "Klasični lekovi koji menjaju tok bolesti", "Conventional disease-modifying drugs"),
                     ("imuno", "Imunosupresivi", "Immunosuppressants")]


def _par(sr, en_):
    """Zapamti engleski prevod segmenta (i unutrašnjeg teksta, ako je ceo segment jedan link)."""
    if sr and en_:
        EN_PAROVI.append((sr, en_))
        a, b = re.fullmatch(r"<a\b[^>]*>(.*)</a>", sr, re.S), re.fullmatch(r"<a\b[^>]*>(.*)</a>", en_, re.S)
        if a and b:
            EN_PAROVI.append((a.group(1), b.group(1)))
    return sr


def naslov_leka(l):
    return "%s (%s)" % (l["naziv"][0].upper() + l["naziv"][1:], ", ".join(l["brendovi"]))


def pregled_lekova(lekovi):
    out = []
    for k, sr, en_ in KATEGORIJE_LEKOVA:
        _par(sr, en_)
        stavke = ""
        for l in lekovi:
            if l["kat"] != k:
                continue
            f = '<a href="lek-%s.html"><strong>%s</strong><span class="brend" data-notr>%s</span><span class="grupa">%s</span><span class="nacin">%s</span></a>'
            li_sr = f % (l["slug"], l["naziv"], ", ".join(l["brendovi"]), l["grupa"][0], l["nacin"][0])
            _par(li_sr, f % (l["slug"], l["naziv_en"], ", ".join(l["brendovi"]), l["grupa"][1], l["nacin"][1]))
            stavke += "<li>%s</li>" % li_sr
        out.append('<h3 class="lekovi-grupa">%s</h3><ul class="lekovi-mreza">%s</ul>' % (sr, stavke))
    return "".join(out)


def _veliko(t):
    return t[0].upper() + t[1:]


# „Šta pitati lekara“ na stranicama lekova (nacrt, čeka stručni pregled): zajednička pitanja + pitanja za grupu leka
PITANJA_LEKAR = {
    "zajednicka": [
        ("Koji je cilj lečenja ovim lekom i kada ćemo proceniti da li deluje?", "What is the goal of treatment with this medicine, and when will we judge whether it is working?"),
        ("Koje kontrole i analize su mi potrebne i koliko često?", "Which check-ups and tests do I need, and how often?"),
        ("Šta da radim ako preskočim dozu ili se razbolim od infekcije?", "What should I do if I miss a dose or get an infection?"),
        ("Da li smem da primim vakcine i koje mi preporučujete?", "Can I have vaccines, and which ones do you recommend?"),
        ("Kako lek utiče na trudnoću, dojenje i planiranje porodice?", "How does the medicine affect pregnancy, breastfeeding and family planning?"),
    ],
    "bio": [
        ("Ko mi daje lek, kako se čuva i kako da ga nosim na putovanje?", "Who gives me the medicine, how is it stored, and how do I carry it when travelling?"),
        ("Da li treba da prekinem lek pre operacije ili vađenja zuba?", "Should I stop the medicine before surgery or a tooth extraction?"),
    ],
    "jak": [
        ("Da li zbog mojih drugih bolesti, godina ili pušenja treba da budem oprezniji sa ovim lekom?", "Should I be more careful with this medicine because of my other conditions, age or smoking?"),
        ("Da li mi je potrebna vakcina protiv herpes zostera pre početka?", "Do I need a shingles vaccine before starting?"),
    ],
    "imuno": [
        ("Kako da se zaštitim od infekcija dok uzimam ovaj lek?", "How can I protect myself from infections while taking this medicine?"),
        ("Koja kontracepcija mi je potrebna i koliko dugo posle prekida leka?", "What contraception do I need, and for how long after stopping the medicine?"),
    ],
    "klasicni": [
        ("Koliko alkohola smem da pijem i koje lekove ne smem da kombinujem sa ovim?", "How much alcohol can I drink, and which medicines must I not combine with this one?"),
        ("Koliko dugo treba da čekam da vidim efekat?", "How long should I wait to see an effect?"),
    ],
}


def stranica_leka(l, svi):
    brend = ", ".join(l["brendovi"])
    LD_STRANE["lek-%s.html" % l["slug"]] = [{"@type": "MedicalWebPage", "audience": {"@type": "Patient"},
        "about": {"@type": "Drug", "name": _veliko(l["naziv"]), "nonProprietaryName": l["naziv"], "proprietaryName": l["brendovi"]}}]
    telo = '<dl class="lek-ukratko">'
    for sr_k, en_k, v in (("Grupa", "Group", l["grupa"]), ("Način primene", "How it is given", l["nacin"]), ("Koliko često", "How often", l["ucestalost"]),
                          ("Primer zaštićenog naziva", "Example brand name", None)):
        _par(sr_k, en_k)
        vr = _par('<span data-notr>%s</span>' % brend, '<span data-notr>%s</span>' % brend) if v is None else _par(*v)
        telo += "<div><dt>%s</dt><dd>%s</dd></div>" % (sr_k, vr)
    telo += "</dl>"
    if l.get("ukratko3"):
        _par(*l["ukratko3"])
        telo += '<section class="ukratko" aria-labelledby="ukratko-naslov"><h2 id="ukratko-naslov">Ukratko</h2><p>%s</p></section>' % l["ukratko3"][0]
    for sek in l["sekcije"]:
        telo += '<h2 id="%s">%s</h2>' % (sek["id"], _par(*sek["naslov"]))
        lista = []
        for vrsta, sr, en_ in sek["blokovi"] + [["kraj", "", ""]]:
            if vrsta != "li" and lista:
                telo += "<ul>%s</ul>" % "".join("<li>%s</li>" % x for x in lista)
                lista = []
            if vrsta == "kraj":
                continue
            _par(sr, en_)
            if vrsta == "li":
                lista.append(sr)
            elif vrsta == "upoz":
                telo += '<div class="napomena napomena-upozorenje"><p>%s</p></div>' % sr
            else:
                telo += "<p>%s</p>" % sr
    pit = PITANJA_LEKAR["zajednicka"] + PITANJA_LEKAR[l["kat"]]
    for sr, en_ in pit:
        _par(sr, en_)
    _par("Šta pitati lekara", "What to ask your doctor")
    _par("Zapišite pitanja pre pregleda. Ova lista je samo pomoć, pitajte i sve drugo što vas brine.",
         "Write your questions down before your appointment. This list is only a help, so ask anything else that worries you.")
    telo += ('<h2 id="pitanja-lekaru">Šta pitati lekara</h2><p>Zapišite pitanja pre pregleda. Ova lista je samo pomoć, pitajte i sve drugo što vas brine.</p>'
             '<ul class="tacke-lista">%s</ul>') % "".join("<li>%s</li>" % sr for sr, _ in pit)
    linkovi = [("https://www.alims.gov.rs/humani-lekovi/pretrazivanje-humanih-lekova/", "Registar lekova ALIMS, sa uputstvom za lek na srpskom", "ALIMS medicines register, with patient leaflets in Serbian"),
               ("https://www.ema.europa.eu/en/search?search_api_fulltext=%s" % l["epar"].replace(" ", "+"), "Evropska agencija za lekove (EMA): %s" % l["epar"], "European Medicines Agency (EMA): %s" % l["epar"])
               if not l.get("bez_epar") else
               ("https://www.ema.europa.eu/en/search?search_api_fulltext=%s" % l["epar"].replace(" ", "+"), "Evropska agencija za lekove (EMA): dokumenti o bezbednosti za %s" % l["naziv"], "European Medicines Agency (EMA): safety documents for %s" % l["naziv_en"]),
               ("https://www.alims.gov.rs/farmakovigilanca/prijavljivanje-nezeljenih-reakcija-na-lek/", "Prijava neželjenog dejstva Agenciji za lekove (ALIMS)", "Report a side effect to the medicines agency (ALIMS)")]
    li = []
    for u, sr, en_ in linkovi:
        f = '<a href="%s" rel="noopener">%s</a>'
        _par(f % (u, sr), f % (u, en_))
        li.append('<li class="spolja">%s</li>' % (f % (u, sr)))
    telo += '<section class="korisni-linkovi" aria-labelledby="linkovi"><h2 id="linkovi">Korisni linkovi</h2><ul>%s</ul></section>' % "".join(li)
    nap = ('<strong>Važno:</strong> tekst je informativan i ne zamenjuje uputstvo za lek ni savet lekara. Lek propisuje i terapiju vodi reumatolog. '
           'Dostupnost i način dobijanja leka u Srbiji proverite sa lekarom. Poslednja provera teksta: novembar 2026.')
    _par(nap, '<strong>Important:</strong> this text is for information only and does not replace the patient leaflet or your doctor\'s advice. '
              'The medicine is prescribed and the treatment managed by a rheumatologist. Check availability and access in Serbia with your doctor. Last reviewed: November 2026.')
    telo += '<div class="napomena"><p>%s</p></div>' % nap
    # izvor i stručna provera (isti obrazac kao na stranicama bolesti)
    izv = ('<strong>Izvori:</strong> sažetak karakteristika leka Evropske agencije za lekove (EPAR: <span data-notr>%s</span>) i uputstvo za lek '
           'iz registra Agencije za lekove i medicinska sredstva Srbije (u pretrazi upišite „%s“). Tekst je napisao ORS. Stručni pregled teksta: %s.')
    pregl = l.get("pregledao", "u pripremi")
    if l.get("bez_epar"):
        izv = ('<strong>Izvori:</strong> sažetak karakteristika leka proizvođača (<span data-notr>%s</span>) i uputstvo za lek '
               'iz registra Agencije za lekove i medicinska sredstva Srbije (u pretrazi upišite „%s“). Tekst je napisao ORS. Stručni pregled teksta: %s.')
        izv_sr = izv % (", ".join(l["brendovi"]), l["naziv"], pregl)
        _par(izv_sr, ('<strong>Sources:</strong> the manufacturer\'s summary of product characteristics (<span data-notr>%s</span>) and the patient leaflet '
                      'in the register of the Medicines and Medical Devices Agency of Serbia (search for “%s”). Written by ORS. Expert review: %s.')
             % (", ".join(l["brendovi"]), l["naziv"], {"u pripremi": "in progress"}.get(pregl, pregl)))
    else:
      izv_sr = izv % (l["epar"], l["naziv"], pregl)
      _par(izv_sr, ('<strong>Sources:</strong> the European Medicines Agency summary of product characteristics (EPAR: <span data-notr>%s</span>) and the patient leaflet '
                  'in the register of the Medicines and Medical Devices Agency of Serbia (search for “%s”). Written by ORS. Expert review: %s.')
         % (l["epar"], l["naziv"], {"u pripremi": "in progress"}.get(pregl, pregl)))
    telo += '<div class="napomena izvori"><p>%s</p></div>' % izv_sr
    LD_STRANE["lek-%s.html" % l["slug"]][0]["lastReviewed"] = "2026-11"
    toc = ""
    for x in l["sekcije"] + [{"id": "pitanja-lekaru", "naslov": ["Šta pitati lekara", "What to ask your doctor"]}, {"id": "linkovi", "naslov": ["Korisni linkovi", "Useful links"]}]:
        f = '<a href="#%s">%s</a>'
        _par(f % (x["id"], x["naslov"][0]), f % (x["id"], x["naslov"][1]))
        toc += "<li>%s</li>" % (f % (x["id"], x["naslov"][0]))
    slicni = ""
    for x in svi:
        if x["kat"] == l["kat"] and x["slug"] != l["slug"]:
            f = '<a href="lek-%s.html">%s <span data-notr>(%s)</span></a>'
            _par(f % (x["slug"], x["naziv"], x["brendovi"][0]), f % (x["slug"], x["naziv_en"], x["brendovi"][0]))
            slicni += "<li>%s</li>" % (f % (x["slug"], x["naziv"], x["brendovi"][0]))
    bocno = ('<aside class="bocno sidebar"><div class="okvir"><h2>Na ovoj stranici</h2><ul class="sadrzaj-stranice">%s</ul></div>'
             '<div class="okvir okvir-rezeda"><h2>Pitanje o terapiji?</h2><p>Helper može da vam pomogne oko postupka i prava, a o samom leku razgovarajte sa reumatologom.</p>'
             '<a class="tel" href="tel:+381603344692" data-notr>060 33 44 692</a></div>'
             '<div class="okvir"><h2>Slični lekovi</h2><ul>%s</ul><p><a href="lekovi.html">Svi lekovi i terapije</a></p></div></aside>') % (toc, slicni)
    _par("Slični lekovi", "Similar medicines")
    naslov = "%s (%s)" % (_veliko(l["naziv"]), brend)
    naslov_en = "%s (%s)" % (_veliko(l["naziv_en"]), brend)
    _par(naslov, naslov_en)
    _par(naslov + " | ORS", naslov_en + " | ORS")
    opis = "%s: kako deluje, kod kojih bolesti se koristi, kako se daje, neželjena dejstva i saveti za pacijente." % naslov
    _par(opis, "%s: how it works, what it is used for, how it is given, side effects and tips for patients." % naslov_en)
    meta = {"naslov": naslov, "opis": opis, "meni": "bolesti", "mrvice": [("Lekovi i terapije", "lekovi.html")], "uvod": _par(*l["ukratko"])}
    return meta, '<div class="wrap sadrzaj-raspored"><article class="tekst tekst-lek">%s</article>%s</div>' % (telo, bocno)


# ---------------------------------------------------------------- stranice iz podataka (pitanja.json, prava.json, recnik.json)
def _blokovi_html(blokovi):
    out, lista, q, tip_liste = "", [], None, "li"
    for vrsta, sr, en_ in list(blokovi) + [["kraj", "", ""]]:
        if vrsta != tip_liste and lista:
            out += ('<ol class="tacke-lista">%s</ol>' if tip_liste == "ol" else "<ul>%s</ul>") % "".join("<li>%s</li>" % x for x in lista)
            lista = []
        if vrsta == "kraj":
            continue
        _par(sr, en_)
        if vrsta in ("li", "ol"):
            tip_liste = vrsta
            lista.append(sr)
        elif vrsta == "q":
            q = sr
        elif vrsta == "a":
            out += '<details class="pitanje"><summary>%s</summary><div><p>%s</p></div></details>' % (q, sr)
        elif vrsta == "upoz":
            out += '<div class="napomena napomena-upozorenje"><p>%s</p></div>' % sr
        elif vrsta == "napomena":
            out += '<div class="napomena"><p>%s</p></div>' % sr
        elif vrsta == "h3":
            out += "<h3>%s</h3>" % sr
        else:
            out += "<p>%s</p>" % sr
    return out


def _meta_podataka(d, ime):
    naslov = _par(*d["naslov"])
    _par(naslov + " | ORS", d["naslov"][1] + " | ORS")
    mrvice = []
    for sr, en_, href in d.get("mrvice", []):
        _par(sr, en_)
        _par('<a href="%s">%s</a>' % (href, sr), '<a href="%s">%s</a>' % (href, en_))
        mrvice.append((sr, href))
    return {"naslov": naslov, "opis": _par(*d["opis"]), "uvod": _par(*d["uvod"]), "meni": d.get("meni", ""), "mrvice": mrvice}


BOCNO_HELPER = ('<div class="okvir okvir-rezeda"><h2>Niste našli odgovor?</h2><p>Pozovite helpera. Helper i sam živi sa reumatskom bolešću i zna kako sistem radi.</p>'
                '<a class="tel" href="tel:+381603344692" data-notr>060 33 44 692</a><a class="dugme dugme-rezeda dugme-mali" href="kontakt.html#podruznice">Helper u vašem gradu</a></div>')


def stranica_iz_podataka(d):
    _par("Niste našli odgovor?", "Didn't find an answer?")
    _par("Pozovite helpera. Helper i sam živi sa reumatskom bolešću i zna kako sistem radi.", "Call a helper. Helpers live with a rheumatic disease themselves and know how the system works.")
    _par('<a class="dugme dugme-rezeda dugme-mali" href="kontakt.html#podruznice">Helper u vašem gradu</a>', '<a class="dugme dugme-rezeda dugme-mali" href="kontakt.html#podruznice">A helper in your town</a>')
    if d["slug"] == "cesta-pitanja":
        pitanja = [(b[1], b2[1]) for sk in d["sekcije"] for b, b2 in zip(sk["blokovi"], sk["blokovi"][1:]) if b[0] == "q" and b2[0] == "a"]
        LD_STRANE["cesta-pitanja.html"] = [{"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": _bez_html(q), "acceptedAnswer": {"@type": "Answer", "text": _bez_html(a)}} for q, a in pitanja]}]
    telo, toc = "", ""
    if d.get("ukratko3"):
        _par(*d["ukratko3"])
        telo += '<section class="ukratko" aria-labelledby="ukratko-naslov"><h2 id="ukratko-naslov">Ukratko</h2><p>%s</p></section>' % d["ukratko3"][0]
    for s in d["sekcije"]:
        telo += '<h2 id="%s">%s</h2>%s' % (s["id"], _par(*s["naslov"]), _blokovi_html(s["blokovi"]))
        f = '<a href="#%s">%s</a>'
        _par(f % (s["id"], s["naslov"][0]), f % (s["id"], s["naslov"][1]))
        toc += "<li>%s</li>" % (f % (s["id"], s["naslov"][0]))
    bocno = '<aside class="bocno sidebar"><div class="okvir"><h2>Na ovoj stranici</h2><ul class="sadrzaj-stranice">%s</ul></div>%s</aside>' % (toc, BOCNO_HELPER)
    return _meta_podataka(d, d["slug"]), '<div class="wrap sadrzaj-raspored"><article class="tekst">%s</article>%s</div>' % (telo, bocno)


def stranica_recnika(d):
    telo = '<dl class="recnik">'
    for p in sorted(d["pojmovi"], key=lambda p: p["termin"][0].lower()):
        _par(*p["termin"])
        _par(*p["opis"])
        telo += '<div id="pojam-%s"><dt>%s</dt><dd>%s</dd></div>' % (p["id"], p["termin"][0], p["opis"][0])
    telo += "</dl>"
    nap = '<strong>Važno:</strong> objašnjenja su pojednostavljena. Šta neki nalaz znači baš za vas, pitajte svog reumatologa.'
    _par(nap, '<strong>Important:</strong> the explanations are simplified. Ask your rheumatologist what a result means for you.')
    telo += '<div class="napomena"><p>%s</p></div>' % nap
    return _meta_podataka(d, "recnik"), '<div class="wrap sadrzaj-raspored"><article class="tekst">%s</article><aside class="bocno sidebar">%s</aside></div>' % (telo, BOCNO_HELPER)


# ---------------------------------------------------------------- „Upravo sam dobio dijagnozu“ po bolesti
# Podaci: src/podaci/dijagnoza-koraci.json (srpski i engleski zajedno). NACRT: medicinski tekst čeka stručnu proveru.
def _sr_en(x):
    return (x["sr"], x["en"]) if isinstance(x, dict) else tuple(x)


def ucitaj_dijagnoze():
    put = os.path.join(SRC, "podaci", "dijagnoza-koraci.json")
    return json.load(open(put, encoding="utf-8"))["bolesti"] if os.path.exists(put) else []


def izbor_dijagnoze_html(bolesti, osim=None):
    """Lista linkova „Izaberite svoju bolest“ (na nova-dijagnoza.html i u bočnoj koloni stranica po bolesti)."""
    stavke = ""
    for b in bolesti:
        if b["slug"] == osim:
            continue
        sr, en_ = _sr_en(b["naziv"])
        _par(sr, en_)
        stavke += "<li>%s</li>" % _par('<a href="dijagnoza-%s.html">%s</a>' % (b["slug"], sr), '<a href="dijagnoza-%s.html">%s</a>' % (b["slug"], en_))
    return stavke


def stranica_dijagnoze(b, sve):
    naziv_sr, naziv_en = _sr_en(b["naziv"])
    naslov = _par("Prvi koraci: %s" % naziv_sr, "First steps: %s" % naziv_en)
    _par(naslov + " | ORS", "First steps: %s | ORS" % naziv_en)
    opis = _par("Upravo ste dobili dijagnozu %s? Prvi koraci, pitanja za lekara i kada se odmah javiti lekaru." % naziv_sr.split(" (")[0].lower(),
                "Just been diagnosed with %s? First steps, questions for your doctor and when to seek help straight away." % naziv_en.split(" (")[0].lower())
    uvod = _par(*_sr_en(b["uvod"]))
    tekst = '<h2 id="koraci">%s</h2><ol class="koraci">' % _par("Korak po korak", "Step by step")
    for k in b["koraci"]:
        tekst += "<li><h3>%s</h3><p>%s</p></li>" % (_par(*_sr_en(k["naslov"])), _par(*_sr_en(k["tekst"])))
    tekst += "</ol>"
    tekst += '<h2 id="pitanja">%s</h2><ul>%s</ul>' % (_par("Pitanja za lekara", "Questions for your doctor"),
                                                      "".join("<li>%s</li>" % _par(*_sr_en(q)) for q in b["pitanja"]))
    tekst += "<p>%s</p>" % _par('Ponesite ih na pregled uz listu <a href="priprema-za-pregled.html">Pripremite se za pregled</a>.',
                                 'Take them to your appointment with the <a href="priprema-za-pregled.html">Prepare for your appointment</a> checklist.')
    tekst += ('<div class="napomena napomena-upozorenje napomena-hitno" role="note"><h2 id="hitno">%s</h2><ul>%s</ul><p>%s</p></div>'
              % (_par("Odmah se javite lekaru ako primetite", "Contact a doctor straight away if you notice"),
                 "".join("<li>%s</li>" % _par(*_sr_en(h)) for h in b["hitno"]),
                 _par('Van radnog vremena pozovite hitnu pomoć na <a href="tel:194" data-notr>194</a>.',
                      'Outside working hours, call the emergency service on <a href="tel:194" data-notr>194</a>.')))
    tekst += '<h2 id="dalje">%s</h2><ul class="srodni">%s</ul>' % (_par("Pročitajte dalje", "Read more"), "".join(
        "<li>%s</li>" % _par('<a href="%s">%s</a>' % (l["href"], l["sr"]), '<a href="%s">%s</a>' % (l["href"], l["en"])) for l in b["linkovi"]))
    tekst += "<p>%s</p>" % _par('Opšti saveti za prve nedelje, osećanja i prava su u vodiču <a href="nova-dijagnoza.html">Tek ste dobili dijagnozu?</a>',
                                 'General advice for the first weeks, feelings and rights is in the guide <a href="nova-dijagnoza.html">Just been diagnosed?</a>')
    druge = '<div class="okvir"><h2>%s</h2><ul class="sadrzaj-stranice">%s</ul></div>' % (_par("Druge bolesti", "Other diseases"), izbor_dijagnoze_html(sve, osim=b["slug"]))
    meta = {"naslov": naslov, "opis": opis, "uvod": uvod, "meni": "bolesti",
            "mrvice": [("Reumatske bolesti", "bolesti.html"), ("Tek ste dobili dijagnozu?", "nova-dijagnoza.html")]}
    return meta, '<div class="wrap sadrzaj-raspored"><article class="tekst">%s</article><aside class="bocno sidebar">%s%s</aside></div>' % (tekst, BOCNO_HELPER, druge)


# Linkovi iz teksta ka rečniku: prvo pojavljivanje svakog pojma u <main>, posle prevoda (po jeziku)
RECNIK_OBRASCI = {}   # pismo -> [(regex, id)]
_PRESKOCI = {"a", "h1", "h2", "h3", "h4", "h5", "h6", "summary", "button", "dt", "script", "style", "title", "nav", "label", "option", "select", "figcaption", "strong"}


RECNIK_KRATKO = {}    # pismo -> {id: [pojam, objašnjenje]} za oblačić u tekstu (recnik-kratko.json)


def pripremi_recnik(d):
    for pismo, i in (("lat", 0), ("en", 1)):
        RECNIK_KRATKO[pismo] = {p["id"]: [p["termin"][i], re.sub(r"<[^>]+>", "", p["opis"][i])] for p in d["pojmovi"]}
    RECNIK_KRATKO["cir"] = {k: [u_cirilicu(t), u_cirilicu(o)] for k, (t, o) in RECNIK_KRATKO["lat"].items()}
    for pismo, i in (("lat", 0), ("en", 1)):
        RECNIK_OBRASCI[pismo] = [(re.compile(r"(?<![\w-])(%s)" % o), p["id"]) for p in d["pojmovi"] for o in p["osnove"][i]]
    RECNIK_OBRASCI["cir"] = [(re.compile(r"(?<![\w-])(%s)" % u_cirilicu_obrazac(o)), p["id"]) for p in d["pojmovi"] for o in p["osnove"][0]]


def u_cirilicu_obrazac(o):
    # prevede slova u regexu, a ostavi \w, \b, (?:...) i skraćenice velikim slovima (ostaju latinicom i u ćirilici)
    if re.fullmatch(r"[A-Z0-9\-]+(\\b)?", o) or re.match(r"[A-Z]{2,}", o):
        return o
    delovi = re.split(r"(\\[wb]|\(\?:|[()*+?|\[\]])", o)
    return "".join(d if re.fullmatch(r"\\[wb]|\(\?:|[()*+?|\[\]]", d or "x") else u_cirilicu(d) for d in delovi)


def poveži_recnik(s, pismo, ime):
    if ime == "recnik.html" or not RECNIK_OBRASCI.get(pismo):
        return s
    if not (ime.startswith(("bolest-", "lek-", "vodic-", "dijagnoza-")) or ime in ("lekovi.html", "nova-dijagnoza.html", "cesta-pitanja.html", "priprema-za-pregled.html", "bioloska-prva-godina.html")):
        return s
    a, b = s.find('<main id="sadrzaj">'), s.find("</main>")
    glavni = s[a:b]
    # ne diramo zaglavlje stranice (naslov, uvod) ni bočnu kolonu
    pocetak = glavni.find('<article class="tekst')
    kraj = glavni.find("<aside")
    if pocetak < 0:
        return s
    kraj = kraj if kraj > pocetak else len(glavni)
    deo = glavni[pocetak:kraj]
    iskorisceno, stek, out = set(), [], []
    for tok in re.split(r"(<[^>]+>)", deo):
        if tok.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", tok)
            if m:
                t = m.group(2).lower()
                if m.group(1):
                    if t in stek:
                        while stek and stek.pop() != t:
                            pass
                elif t in _PRESKOCI and not tok.endswith("/>"):
                    stek.append(t)
            out.append(tok)
            continue
        if any(t in _PRESKOCI for t in stek) or not tok.strip():
            out.append(tok)
            continue
        for rx, pid in RECNIK_OBRASCI[pismo]:
            if pid in iskorisceno:
                continue
            m = rx.search(tok)
            if m:
                tok = tok[:m.start(1)] + '<a class="pojam" href="recnik.html#pojam-%s" data-pojam="%s">%s</a>' % (pid, pid, m.group(1)) + tok[m.end(1):]
                iskorisceno.add(pid)
                break   # jedan pojam po tekstualnom čvoru, da ne bismo ulazili u upravo dodat link
        out.append(tok)
    return s[:a] + glavni[:pocetak] + "".join(out) + glavni[kraj:] + s[b:]


# ---------------------------------------------------------------- arhiva vesti
TEME = {  # slug: (naziv, kratak opis, grupa)
    "saveti": ("Saveti", "Praktični saveti za život sa reumatskom bolešću: ishrana, kretanje, lekovi, putovanja.", "pacijenti"),
    "psiholoski-kutak": ("Psihološki kutak", "Tekstovi o emocijama, stresu i podršci kada živite sa hroničnom bolešću.", "pacijenti"),
    "savetovaliste": ("Savetovalište", "Odgovori stručnjaka i obaveštenja o savetovalištu ORS-a.", "pacijenti"),
    "sistemska-skleroza": ("Sistemska skleroza", "Vesti i tekstovi Grupe za sistemsku sklerozu.", "pacijenti"),
    "brosure": ("Brošure", "Nove brošure i priručnici udruženja.", "pacijenti"),
    "vesti": ("Vesti", "Opšte vesti iz udruženja.", "udruzenje"),
    "obavestenja": ("Obaveštenja", "Obaveštenja za članove: termini, prijave, promene.", "udruzenje"),
    "aktivnosti": ("Aktivnosti ORS-a", "Predavanja, izleti, akcije i druženja.", "udruzenje"),
    "izvestaji": ("Izveštaji", "Izveštaji sa skupova i o radu udruženja.", "udruzenje"),
    "projekti": ("Projekti", "Projekti koje ORS vodi ili u kojima učestvuje.", "udruzenje"),
    "kongres": ("Kongres UReS/ORS", "Zajednički godišnji kongres reumatologa i pacijenata.", "udruzenje"),
    "stinova-nagrada": ("Stinova nagrada", "Priče sa EULAR-ovog konkursa „Stinova nagrada“.", "udruzenje"),
    "podruznica-nis": ("Podružnica Niš", "Aktivnosti podružnice u Nišu.", "udruzenje"),
    "podruznica-novi-sad": ("Podružnica Novi Sad", "Aktivnosti podružnice u Novom Sadu.", "udruzenje"),
    "eular": ("EULAR", "Evropska liga za borbu protiv reumatizma: kongresi i kampanje.", "evropa"),
    "eular-pare": ("EULAR PARE", "Mreža pacijentskih organizacija u okviru EULAR-a.", "evropa"),
    "agora": ("AGORA", "Savez udruženja reumatoloških pacijenata južne Evrope.", "evropa"),
    "enfa": ("ENFA", "Evropska mreža udruženja za fibromijalgiju.", "evropa"),
    "epis": ("EPIS", "Evropski skup o informisanju pacijenata.", "evropa"),
    "time2research": ("Time2Research", "Kampanja „Vreme je za istraživanja“.", "evropa"),
}
GRUPE_TEMA = [("pacijenti", "Za pacijente"), ("bolesti", "Po bolesti"), ("udruzenje", "Iz udruženja"), ("evropa", "Evropa i svet")]

# Teme po bolesti: dodaju se automatski tekstovima koji bolest pominju u naslovu ili bar dva puta u tekstu.
# slug teme = slug stranice o bolesti; sistemska-skleroza je i ranije postojala kao tema.
TEME_BOLESTI = {
    "reumatoidni-artritis": ("Reumatoidni artritis", "Rheumatoid arthritis", r"reumatoidn\w* artrit"),
    "lupus": ("Lupus", "Lupus", r"\blupus|\bSLE\b"),
    "sistemska-skleroza": ("Sistemska skleroza", "Systemic sclerosis", r"sklerodermi|sistemsk\w* skleroz"),
    "aksijalni-spondiloartritis": ("Spondiloartritis", "Spondyloarthritis", r"spondil|ankiloz|behterev|bechterew"),
    "psorijazni-artritis": ("Psorijazni artritis", "Psoriatic arthritis", r"psorija"),
    "fibromijalgija": ("Fibromijalgija", "Fibromyalgia", r"fibromijalg"),
    "osteoporoza": ("Osteoporoza", "Osteoporosis", r"osteoporoz"),
    "osteoartroza": ("Osteoartroza", "Osteoarthritis", r"osteoartroz|\bartroz"),
    "juvenilni-artritis": ("Juvenilni artritis", "Juvenile arthritis", r"juvenil|dečij\w* reumat|dec\w* obolel"),
    "sjogrenov-sindrom": ("Šegrenov sindrom", "Sjögren's syndrome", r"sj[oö]gren|šegren"),
    "giht": ("Giht", "Gout", r"\bgiht"),
    "polimijalgija-reumatika": ("Polimijalgija reumatika", "Polymyalgia rheumatica", r"polimijalg"),
    "vaskulitisi": ("Vaskulitisi", "Vasculitis", r"vaskulit"),
    "dermatomiozitis-polimiozitis": ("Miozitisi", "Myositis", r"miozit"),
}
for _t, (_n, _ne, _r) in TEME_BOLESTI.items():
    TEME[_t] = (_n, "Vesti, predavanja i tekstovi o temi: %s." % _n.lower().replace("lupus", "lupus"), "bolesti")
ARHIVA = []


EN_VESTI = set()   # id-jevi starih vesti koje su prevedene na engleski (src/prevodi/en-vesti.json)


def en_bez_neprevedenih(s):
    """Engleska verzija prikazuje samo prevedene stare vesti: ostale se uklanjaju iz lista, a brojevi se preračunaju."""
    if "data-vest=" not in s:
        return s
    ok = lambda m: int(m.group(1)) in EN_VESTI
    s = re.sub(r'<li\b[^>]*data-vest="(\d+)"[^>]*>.*?</li>', lambda m: m.group(0) if ok(m) else "", s, flags=re.S)
    s = re.sub(r'<a\b[^>]*data-vest="(\d+)"[^>]*>.*?</a>', lambda m: m.group(0) if ok(m) else "<span></span>", s, flags=re.S)
    # godine u arhivi: prazne se uklanjaju, broj se preračuna
    def godina(m):
        n = m.group(0).count('class="vest-kartica"')
        return re.sub(r'(<span class="ag-broj">)\d+', lambda x: x.group(1) + str(n), m.group(0)) if n else ""
    s = re.sub(r'<details class="arhiva-godina".*?</details>', godina, s, flags=re.S)
    s = re.sub(r'<div class="okvir"><h2>[^<]*</h2><ul class="srodni[^"]*"></ul>.*?</div>', "", s, flags=re.S)
    broj = {}
    for a in ARHIVA:
        if a["id"] in EN_VESTI:
            for t in a["teme"]:
                broj[t] = broj.get(t, 0) + 1
    s = re.sub(r'<li><a href="tema-([\w-]+)\.html"([^>]*)>([^<]*) <span>\d+</span></a></li>',
               lambda m: ('<li><a href="tema-%s.html"%s>%s <span>%d</span></a></li>' % (m.group(1), m.group(2), m.group(3), broj[m.group(1)])) if broj.get(m.group(1)) else "", s)
    s = re.sub(r'<div class="teme-grupa"><h3>[^<]*</h3><ul class="teme"></ul></div>', "", s)
    s = re.sub(r'<option value="([\w-]+)">([^<]*) \(\d+\)</option>',
               lambda m: ('<option value="%s">%s (%d)</option>' % (m.group(1), m.group(2), broj[m.group(1)])) if broj.get(m.group(1)) else "", s)
    s = re.sub(r'(href="tema-([\w-]+)\.html">Svi tekstovi iz teme [^<(]*\()\d+', lambda m: m.group(1) + str(broj.get(m.group(2), 0)), s)
    s = re.sub(r'(Svi tekstovi od 2015\. \()\d+', lambda m: m.group(1) + str(len(EN_VESTI)), s)
    n = s.count('class="vest-kartica"')
    s = re.sub(r'(<label for="trazi">Pretražite )\d+', lambda m: m.group(1) + str(n), s)
    if n == 0 and '<label for="trazi">' in s:  # tema bez prevedenih tekstova
        s = re.sub(r'<div class="pretraga"><div class="filter-polje filter-trazi">.*?Nema tekstova za ovu pretragu\.</p></div>', '<div class="napomena"><p>%s</p></div>' % SAMO_SRPSKI, s, count=1, flags=re.S)
    return s


SAMO_SRPSKI = 'Tekstovi iz ove teme za sada postoje samo na srpskom. <a href="../arhiva.html">Arhiva vesti na srpskom</a>'
_SAMO_SRPSKI_EN = 'Articles on this topic are available in Serbian only for now. <a href="../arhiva.html">News archive in Serbian</a>'


def dodaj_teme_bolesti(arhiva):
    for a in arhiva:
        tekst = re.sub(r"<[^>]+>", " ", a["html"])
        for t, (_n, _ne, r) in TEME_BOLESTI.items():
            if t in a["teme"]:
                continue
            if re.search(r, a["naslov"], re.I) or len(re.findall(r, tekst, re.I)) >= 2:
                a["teme"] = a["teme"] + [t]
# Dodatne teme za stare vesti po reči u naslovu (postojeće teme; tekst vesti se ne menja).
TEME_PO_NASLOVU = {
    "kongres": r"kongres\w*\s+ures|ures\s*/\s*ors|godišnj\w* kongres",
    "eular": r"\beular",
    "eular-pare": r"\bpare\b",
    "stinova-nagrada": r"stin\w* nagrad|stene|edgar",
    "agora": r"\bagora",
    "enfa": r"\benfa\b|lica fibromijalgije",
    "podruznica-nis": r"\bniš|\bnis\b",
    "podruznica-novi-sad": r"novi sad|novom sadu",
    "psiholoski-kutak": r"psiholo|psihoterap|anksioz|depresij",
    "brosure": r"brošur|vodič za|priručnik|informator",
    "savetovaliste": r"savetovališt",
    "izvestaji": r"^izveštaj|^izvestaj",
}


def dodaj_teme_po_naslovu(arhiva):
    for a in arhiva:
        for t, r in TEME_PO_NASLOVU.items():
            if t in TEME and t not in a["teme"] and re.search(r, a["naslov"], re.I):
                a["teme"] = a["teme"] + [t]


MESECI_GEN = ["januara", "februara", "marta", "aprila", "maja", "juna", "jula", "avgusta", "septembra", "oktobra", "novembra", "decembra"]
VEST_LINK = {}   # id -> link (popunjava napravi())


_VU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "podaci", "vesti-ukratko.json")
VESTI_UKRATKO = json.load(open(_VU, encoding="utf-8")) if os.path.exists(_VU) else {}
DANAS_GODINA = __import__('datetime').date.today().year


def lep_datum(iso):
    g, m, d = iso.split("-")
    return "%d. %s %s." % (int(d), MESECI_GEN[int(m) - 1], g)


def interni_link(link):
    m = re.search(r"ors\.rs/vesti/(\d+)", link or "")
    if m and int(m.group(1)) in VEST_LINK:
        return VEST_LINK[int(m.group(1))]
    if re.match(r"https?://(www\.)?ors\.rs/vesti/?$", link or ""):
        return "arhiva.html"
    return link


_alt_put = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "podaci", "slike-alt.json")
def _koren(p):
    """Putanja fotografije bez nastavka: ista slika se poznaje i kad je u podacima .jpg, a u repozitorijumu .webp."""
    return os.path.splitext(str(p or ""))[0].lstrip("/")


class _AltRecnik(dict):
    """Opisi fotografija. Prvo se traži tačna putanja; ako je nema, traži se ista putanja sa drugim nastavkom
    (.jpg u starim vestima, .webp u repozitorijumu), ali samo kad je takvo ime jedinstveno."""
    def __init__(self, d=()):
        super().__init__(dict(d))
        po_korenu = {}
        for k in self:
            po_korenu.setdefault(_koren(k), []).append(k)
        self._koren = {kk: v[0] for kk, v in po_korenu.items() if len(v) == 1}

    def _nadji(self, k):
        if dict.__contains__(self, k):
            return k
        return self._koren.get(_koren(k))

    def get(self, k, podr=None):
        n = self._nadji(k)
        return dict.__getitem__(self, n) if n is not None else podr

    def __getitem__(self, k):
        n = self._nadji(k)
        if n is None:
            raise KeyError(k)
        return dict.__getitem__(self, n)

    def __contains__(self, k):
        return self._nadji(k) is not None


SLIKE_ALT = _AltRecnik(iz_cms("slike-alt.json", json.load(open(_alt_put, encoding="utf-8")))) if os.path.exists(_alt_put) else {}   # CMS: Opisi fotografija


def razresi_arhivu(h):
    """Zameni oznake iz uvezenog sadržaja stvarnim adresama."""
    # opisi fotografija dopisani naknadno (src/podaci/slike-alt.json); tekst vesti se ne menja
    h = re.sub(r'(<img\b[^>]*src="\{\{ORS-SLIKA:([^}]+)\}\}"[^>]*?)\salt=""', lambda m: '%s alt="%s"' % (m.group(1), html.escape(SLIKE_ALT[m.group(2)], quote=True)) if m.group(2) in SLIKE_ALT else m.group(0), h)
    h = re.sub(r"\{\{ORS-SLIKA:([^}]+)\}\}", lambda m: slika(m.group(1)), h)
    h = re.sub(r"\{\{ORS-FAJL:([^}]+)\}\}", lambda m: fajl(m.group(1)), h)
    h = re.sub(r"\{\{VEST:(\d+)\}\}", lambda m: VEST_LINK.get(int(m.group(1)), "arhiva.html"), h)
    br = iter(range(1, 100))
    h = re.sub(r"(<table>.*?</table>)", lambda m: '<div class="tabela-omot" tabindex="0" role="region" aria-label="Tabela %d">%s</div>' % (next(br), m.group(1)), h, flags=re.S)
    # pristupačnost: naslovi bez preskakanja nivoa (h1 članka -> h2)
    if "<h3" in h and ("<h2" not in h or h.index("<h3") < h.index("<h2")):
        h = re.sub(r"<(/?)h3\b", r"<\1h2", h, count=2)
    # pristupačnost: podebljan pasus koji služi kao podnaslov postaje pravi naslov (reči ostaju iste)
    nivo = "h3" if "<h2" in h else "h2"

    def podnaslov(m):
        t = m.group(2).strip()
        if len(t) > 80 or t[-1] in ".!:;,?" or t.startswith(("P:", "-", "–")) or "@" in t or re.match(r"^\d", t):
            return m.group(0)
        n = nivo if "<h2" in h[:m.start()] else "h2"  # pre prvog h2 nema h3
        return "<%s>%s</%s>" % (n, m.group(2), n)
    h = re.sub(r"<p>\s*<(strong|b)>([^<]{3,90})</\1>\s*(?:&nbsp;|\s)*</p>", podnaslov, h)
    # pristupačnost: prazni naslovi i linkovi bez teksta iz starog sajta
    h = re.sub(r"<(h[1-6])[^>]*>(?:\s|&nbsp;|<br\s*/?>)*</\1>", "", h)
    h = re.sub(r"<a [^>]*>(?:\s|&nbsp;)*</a>", "", h)
    return h


_MF = "font-family:Inter,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;"
_MEJL_STIL = {
    "p": "margin:0 0 14px 0;" + _MF + "font-size:16px;line-height:25px;color:#2B2330;",
    "h2": "margin:22px 0 10px 0;" + _MF + "font-size:21px;line-height:28px;font-weight:800;color:#2B2330;",
    "h3": "margin:18px 0 8px 0;" + _MF + "font-size:18px;line-height:25px;font-weight:700;color:#2B2330;",
    "ul": "margin:0 0 14px 0;padding:0 0 0 22px;" + _MF + "font-size:16px;line-height:25px;color:#2B2330;",
    "ol": "margin:0 0 14px 0;padding:0 0 0 22px;" + _MF + "font-size:16px;line-height:25px;color:#2B2330;",
    "li": "margin:0 0 6px 0;",
    "blockquote": "margin:0 0 14px 0;padding:4px 0 4px 16px;border-left:4px solid #B8188A;",
    "a": "color:#B8188A;text-decoration:underline;",
    "td": "padding:6px 8px;border:1px solid #D1D9E0;" + _MF + "font-size:14px;line-height:20px;color:#2B2330;",
    "th": "padding:6px 8px;border:1px solid #D1D9E0;" + _MF + "font-size:14px;line-height:20px;color:#2B2330;text-align:left;",
}
_MEJL_KLASE = {"p": "tx", "h2": "tx", "h3": "tx", "ul": "tx", "ol": "tx", "td": "tx bd", "th": "tx bd", "a": "lnk"}


def mejl_slika(src, adresa):
    """Slika za mejl: JPEG do 1040 px (Outlook ne prikazuje WebP), static/ors-slike/_mejl/. src je adresa sa sajta."""
    m = re.match(r"(?:\{\{ROOT\}\}|%s)?static/ors-slike/([^?\"]+)" % re.escape(adresa), src)
    if not m:
        return src.replace("{{ROOT}}", adresa)
    izvor = os.path.join(STATIC, "ors-slike", unquote(m.group(1)))
    ime = "_mejl/" + os.path.splitext(m.group(1))[0] + ".jpg"
    cilj = os.path.join(STATIC, "ors-slike", unquote(ime))
    if not os.path.exists(cilj):
        try:
            from PIL import Image, ImageOps
            im = ImageOps.exif_transpose(Image.open(izvor)).convert("RGB")
            im.thumbnail((1040, 1040 * 3), Image.LANCZOS)
            os.makedirs(os.path.dirname(cilj), exist_ok=True)
            im.save(cilj, "JPEG", quality=80, optimize=True, progressive=True)
        except Exception:
            return src.replace("{{ROOT}}", adresa)
        os.makedirs(os.path.dirname(os.path.join(DIST, "static", "ors-slike", unquote(ime))), exist_ok=True)
    kopija = os.path.join(DIST, "static", "ors-slike", unquote(ime))
    if not os.path.exists(kopija):
        os.makedirs(os.path.dirname(kopija), exist_ok=True)
        shutil.copyfile(cilj, kopija)
    return adresa + "static/ors-slike/" + ime


def mejl_tekst(h, adresa):
    """HTML članka -> HTML za mejl: pune adrese, stilovi u samim oznakama, slike preko cele širine (520 px)."""
    h = razresi_arhivu(h)
    h = re.sub(r"<(script|style|iframe|form)\b.*?</\1>", "", h, flags=re.S | re.I)
    h = re.sub(r'<div class="tabela-omot"[^>]*>(.*?)</div>', r"\1", h, flags=re.S)
    h = h.replace("{{ROOT}}", adresa)
    # bilten je latinicom: linkovi ka stranicama vode na latiničnu verziju (lat/), slike i fajlovi su u korenu (static/)
    h = re.sub(r'(href|src)="(?!https?:|mailto:|tel:|#|\{\{)([^"]+)"', lambda m: '%s="%s%s%s"' % (
        m.group(1), adresa, "" if m.group(1) == "src" or m.group(2).startswith("static/") else PREFIKS["lat"], m.group(2)), h)
    h = re.sub(r'<img\b[^>]*?src="([^"]+)"[^>]*?(?:alt="([^"]*)")?[^>]*>', lambda m: '<img src="%s" width="520" alt="%s" class="fluid" style="width:100%%;max-width:520px;height:auto;border-radius:12px;margin:6px 0 14px 0;">' % (mejl_slika(m.group(1), adresa), m.group(2) or ""), h)
    h = re.sub(r"<table\b[^>]*>", '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;margin:0 0 14px 0;">', h)

    def stil(m):
        tag, atributi = m.group(1).lower(), m.group(2) or ""
        atributi = re.sub(r'\s(class|style)="[^"]*"', "", atributi)
        return '<%s%s class="%s" style="%s">' % (tag, atributi, _MEJL_KLASE.get(tag, ""), _MEJL_STIL[tag])
    h = re.sub(r"<(%s)(\s[^>]*)?>" % "|".join(_MEJL_STIL), stil, h)
    return h


def napravi_biltene(arhiva, dana=400):
    """dist/bilten/vest-<broj>.html: gotov HTML mejl za članke iz poslednjih ~13 meseci (CMS: „Bilten (HTML mejl)“).
    Šablon je src/sabloni/bilten.html; mejl šaljete programom po izboru (oznaku {{UNSUBSCRIBE_URL}} menja on)."""
    put = os.path.join(SRC, "sabloni", "bilten.html")
    if not os.path.exists(put):
        return
    sablon = re.sub(r"^\s*<!--.*?-->\s*", "", open(put, encoding="utf-8").read(), flags=re.S)
    from datetime import timedelta
    granica = (date.today() - timedelta(days=dana)).isoformat()
    a_ = BILTEN_ADRESA
    os.makedirs(os.path.join(DIST, "bilten"), exist_ok=True)
    for a in arhiva:
        if a["datum"] < granica:
            continue
        link = a_ + PREFIKS["lat"] + "vest-%d.html" % a["id"]
        sl = ""
        if a.get("slika"):
            src = mejl_slika(slika(raster_za(a["slika"])), a_)
            alt = html.escape(a.get("slika_opis") or SLIKE_ALT.get(a["slika"], ""), quote=True)
            sl = ('<div style="height:22px;line-height:22px;font-size:22px;">&nbsp;</div><a href="%s" target="_blank"><img src="%s" width="520" alt="%s" class="fluid" '
                  'style="width:100%%;max-width:520px;height:auto;border-radius:14px;"></a>' % (link, src, alt))
        g, m = a["datum"][:4], int(a["datum"][5:7])
        zamene = {
            "{{NASLOV_CIST}}": html.escape(_bez_html(a["naslov"]), quote=False), "{{PREDNASLOV}}": html.escape(_bez_html(a["izvod"])[:140], quote=False),
            "{{ADRESA}}": a_, "{{ADRESA_TEKST}}": re.sub(r"^https?://|/$", "", a_), "{{TEMA}}": TEME.get(a["teme"][0], ("Vesti",))[0],
            "{{DATUM}}": "%d. %s %s." % (int(a["datum"][8:10]), MESECI_GEN_SR[m - 1], g), "{{NASLOV}}": a["naslov"], "{{IZVOD}}": html.escape(a["izvod"], quote=False),
            "{{SLIKA}}": sl, "{{LINK}}": link, "{{TEKST}}": mejl_tekst(a["html"], a_),
        }
        h = sablon
        for k, v in zamene.items():
            h = h.replace(k, v)
        with open(os.path.join(DIST, "bilten", "vest-%d.html" % a["id"]), "w", encoding="utf-8") as f:
            f.write(h)


def napravi_mesecne_biltene(arhiva, broj_meseci=13):
    """dist/bilten/mesec-GGGG-MM.html: mesečni bilten (mejl) sa svim vestima tog meseca, sam se sastavlja iz arhive.
    Šalje ga .github/workflows/mesecni-bilten.yml (alati/bilten-mesec.py) prvog dana u mesecu, za prethodni mesec."""
    put = os.path.join(SRC, "sabloni", "bilten.html")
    if not os.path.exists(put):
        return
    sablon = re.sub(r"^\s*<!--.*?-->\s*", "", open(put, encoding="utf-8").read(), flags=re.S)
    a_ = BILTEN_ADRESA
    meseci = {}
    for a in arhiva:
        meseci.setdefault(a["datum"][:7], []).append(a)
    os.makedirs(os.path.join(DIST, "bilten"), exist_ok=True)
    f_ = "font-family:Inter,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;"
    for k in sorted(meseci, reverse=True)[:broj_meseci]:
        vesti = sorted(meseci[k], key=lambda a: a["datum"])
        g, m = int(k[:4]), int(k[5:])
        mesec = "%s %d." % (MESECI_NOM[m - 1], g)
        br = len(vesti)
        rec = "tekst" if br % 10 == 1 and br % 100 != 11 else ("teksta" if br % 10 in (2, 3, 4) and br % 100 not in (12, 13, 14) else "tekstova")
        prva = next((a for a in reversed(vesti) if a.get("slika")), None)
        sl = ""
        if prva:
            sl = ('<div style="height:22px;line-height:22px;font-size:22px;">&nbsp;</div><a href="%svest-%d.html" target="_blank"><img src="%s" width="520" alt="%s" class="fluid" '
                  'style="width:100%%;max-width:520px;height:auto;border-radius:14px;"></a>' % (
                      a_ + PREFIKS["lat"], prva["id"], mejl_slika(slika(raster_za(prva["slika"])), a_), html.escape(prva.get("slika_opis") or SLIKE_ALT.get(prva["slika"], ""), quote=True)))
        tekst = ""
        for a in reversed(vesti):
            link = a_ + PREFIKS["lat"] + "vest-%d.html" % a["id"]
            izvod = _bez_html(a.get("izvod", ""))
            izvod = izvod[:220].rsplit(" ", 1)[0] + "…" if len(izvod) > 220 else izvod
            tekst += ('<p class="tx2" style="margin:0 0 2px 0;%sfont-size:13px;line-height:18px;color:#5A5060;">%d. %s %d.</p>'
                      '<h2 class="tx" style="margin:0 0 6px 0;%sfont-size:20px;line-height:26px;font-weight:800;color:#2B2330;"><a href="%s" target="_blank" style="color:#2B2330;text-decoration:none;">%s</a></h2>'
                      '<p class="tx2" style="margin:0 0 6px 0;%sfont-size:16px;line-height:24px;color:#5A5060;">%s</p>'
                      '<p style="margin:0 0 24px 0;%sfont-size:15px;line-height:22px;"><a href="%s" target="_blank" style="color:#B8188A;font-weight:700;text-decoration:underline;">Pročitajte ceo tekst</a></p>') % (
                f_, int(a["datum"][8:10]), MESECI_GEN_SR[m - 1], g, f_, link, html.escape(_bez_html(a["naslov"]), quote=False), f_, html.escape(izvod, quote=False), f_, link)
        zamene = {
            "{{NASLOV_CIST}}": "Bilten ORS-a: %s" % mesec, "{{PREDNASLOV}}": "Vesti Udruženja obolelih od reumatskih bolesti Srbije iz %s %d.: %d %s." % (MESECI_GEN_SR[m - 1], g, br, rec),
            "{{ADRESA}}": a_, "{{ADRESA_TEKST}}": re.sub(r"^https?://|/$", "", a_), "{{TEMA}}": "Mesečni bilten",
            "{{DATUM}}": mesec, "{{NASLOV}}": "Šta je novo u udruženju: %s" % mesec,
            "{{IZVOD}}": "U %s %d. objavili smo %d %s. Ovde su ukratko, a ceo tekst je na sajtu." % (MESECI_LOK[m - 1], g, br, rec),
            "{{SLIKA}}": sl, "{{LINK}}": a_ + PREFIKS["lat"] + "bilten.html#m" + k, "{{TEKST}}": tekst,
        }
        h = sablon
        for x, v in zamene.items():
            h = h.replace(x, v)
        h = h.replace(">Pročitajte na sajtu<", ">Sve vesti meseca na sajtu<")
        with open(os.path.join(DIST, "bilten", "mesec-%s.html" % k), "w", encoding="utf-8") as f:
            f.write(h)


MESECI_LOK = ["januaru", "februaru", "martu", "aprilu", "maju", "junu", "julu", "avgustu", "septembru", "oktobru", "novembru", "decembru"]
MESECI_GEN_SR = ["januara", "februara", "marta", "aprila", "maja", "juna", "jula", "avgusta", "septembra", "oktobra", "novembra", "decembra"]


def oznake_tema(teme):
    return "".join('<a class="oznaka%s" href="tema-%s.html">%s</a>' % (" oznaka-roze" if TEME[t][2] == "udruzenje" else "", t, TEME[t][0])
                   for t in teme if t in TEME)


SLIKE_OPIS = {}


def naslovna_kartice(a):
    """Kad tekst nema svoju fotografiju: tipografska naslovna u bojama teme (umesto uvek istog logotipa)."""
    teme = [t for t in a.get("teme", []) if t in TEME]
    tema = next((t for t in teme if t != "vesti"), teme[0] if teme else "vesti")
    grupa = TEME.get(tema, ("", "", "udruzenje"))[2]
    try:
        n = int(a["id"])
    except (TypeError, ValueError):
        n = sum(map(ord, str(a.get("id", ""))))
    boja = {"pacijenti": 0, "udruzenje": 3, "evropa": 6}.get(grupa, 3) + n % 3
    return ('<span class="vk-bez-slike vk-naslovna vk-boja-%d vk-v-%d" aria-hidden="true"><span></span><span></span>'
            '<span class="vkn-tema">%s</span><span class="vkn-naslov">%s</span></span>'
            % (boja, n % 4, TEME.get(tema, ("Vesti",))[0], html.escape(a["naslov"], quote=False)))


def u_listi_slika(s, lista):
    """Tačna putanja, a za .webp (ispravljene putanje, vidi alati/slike-putanje.py) i ista putanja sa drugim nastavkom."""
    if s in lista:
        return True
    if not str(s).lower().endswith(".webp"):
        return False
    k = _koren(s)
    return any(_koren(x) == k for x in lista)


def slika_u_html(s, h):
    if s in h:
        return True
    return str(s).lower().endswith(".webp") and bool(re.search(re.escape(_koren(s)) + r"\.[A-Za-z0-9]+", h))


def slika_kartice(a):
    if not SLIKE_OPIS and os.path.exists(os.path.join(SRC, "podaci", "slike-opis.json")):
        SLIKE_OPIS.update(ucitaj("slike-opis.json"))
    s = a.get("slika")
    if not s or u_listi_slika(s, SLIKE_OPIS.get("logo", [])):
        return naslovna_kartice(a)
    m = mala_slika(s)
    klasa = "slika-znak" if je_znak(s) else "vk-grafika" if u_listi_slika(s, SLIKE_OPIS.get("grafika", [])) else ""
    lok = os.path.join(STATIC, unquote(m.replace("{{ROOT}}static/", ""))) if m.startswith("{{ROOT}}static/") else None
    if klasa and lok and os.path.exists(lok):
        try:
            from PIL import Image
            w, h = Image.open(lok).size
            if w < 600 or w / h > 2.4:  # mali logo ili uska traka: prikaži celu, ne seci
                klasa += " vk-cela"
        except Exception:
            pass
    return '<img%s src="%s" alt="" loading="lazy" decoding="async" width="800" height="500">' % (
        ' class="%s"' % klasa if klasa else "", m)


def stavka_arhive(a):
    sl = slika_kartice(a)
    return ('<li class="vest-kartica" data-vest="%d" data-god="%s" data-teme="%s"><a class="vk-slika" href="%s" tabindex="-1" aria-hidden="true">%s</a>'
            '<div class="vk-telo"><time datetime="%s">%s</time><h2><a href="%s">%s</a></h2><p data-en-izostavi>%s</p><div class="oznake">%s</div></div></li>'
            % (a["id"], a["datum"][:4], " ".join(a["teme"]), VEST_LINK[a["id"]], sl, a["datum"], lep_datum(a["datum"]), VEST_LINK[a["id"]],
               html.escape(a["naslov"], quote=False), html.escape(a["izvod"], quote=False), oznake_tema(a["teme"])))


def lista_arhive(clanci, po_godinama=True):
    if not po_godinama:
        return '<ul class="arhiva-lista">%s</ul>' % "".join(stavka_arhive(a) for a in clanci)
    out, godine = [], []
    for a in clanci:
        g = a["datum"][:4]
        if g not in godine:
            godine.append(g)
    for i, g in enumerate(godine):
        cl = [a for a in clanci if a["datum"][:4] == g]
        out.append('<details class="arhiva-godina" id="g%s"%s><summary><span class="ag-god">%s</span><span class="ag-broj">%d</span></summary><ul class="arhiva-lista">%s</ul></details>'
                   % (g, " open data-otvoreno" if i == 0 else "", g, len(cl), "".join(stavka_arhive(a) for a in cl)))
    return "".join(out)


def pretraga(broj, clanci=None):
    filt = ""
    if clanci:
        broj_t = {}
        for a in clanci:
            for t in a["teme"]:
                broj_t[t] = broj_t.get(t, 0) + 1
        if len(broj_t) > 1:
            opcije = "".join('<option value="%s">%s (%d)</option>' % (t, TEME[t][0], broj_t[t]) for t in TEME if broj_t.get(t))
            filt = ('<div class="filter-polje"><label for="tema-filter">Tema</label><select id="tema-filter" data-filter-tema>'
                    '<option value="">Sve teme</option>%s</select></div>') % opcije
        godine = sorted({a["datum"][:4] for a in clanci}, reverse=True)
        if len(godine) > 1:
            filt += ('<div class="filter-polje"><label for="godina-filter">Godina</label><select id="godina-filter" data-filter-godina>'
                     '<option value="">Sve godine</option>%s</select></div>') % "".join('<option value="%s">%s</option>' % (g, g) for g in godine)
    return ('<div class="pretraga"><div class="filter-polje filter-trazi"><label for="trazi">Pretražite %d tekstova</label>'
            '<input id="trazi" type="search" data-pretraga data-indeks-tekst="{{ROOT}}pretraga-tekst.json" placeholder="npr. lupus, ishrana, kongres" autocomplete="off" aria-describedby="trazi-pomoc"><p id="trazi-pomoc" class="pomoc">Traži u naslovima i u celom tekstu vesti.</p></div>%s'
            '<p class="pretraga-rezultat" aria-live="polite" hidden></p><p class="pretraga-nema" hidden>Nema tekstova za ovu pretragu.</p></div>') % (broj, filt)


def cipovi_tema(arhiva, aktivna=None):
    broj = {}
    for a in arhiva:
        for t in a["teme"]:
            broj[t] = broj.get(t, 0) + 1
    out = []
    for gk, gn in GRUPE_TEMA:
        stavke = "".join('<li><a href="tema-%s.html"%s>%s <span>%d</span></a></li>' % (t, ' aria-current="page"' if t == aktivna else "", v[0], broj.get(t, 0))
                         for t, v in TEME.items() if v[2] == gk and broj.get(t))
        out.append('<div class="teme-grupa"><h3>%s</h3><ul class="teme">%s</ul></div>' % (gn, stavke))
    return '<div class="teme-sve">%s</div>' % "".join(out)


YT_RE = re.compile(r'(?:youtube\.com/(?:watch\?(?:[^"\s<]*&(?:amp;)?)?v=|embed/|shorts/|live/)|youtu\.be/)([\w-]{11})')


def yt_plejeri(h, slika_videa="", naslov=""):
    """YouTube plejeri za sve video linkove u tekstu (bez duplikata).
    Plejer se učitava tek na klik (bez kolačića i zahteva ka Google-u pre toga); bez JS-a link vodi na YouTube.
    slika_videa: naša sličica (static/...) za prvi video; bez nje fasada je gradijent. Sličica je lokalna, pa ni ona ne zove Google."""
    ids = []
    for v in YT_RE.findall(h or ""):
        if v not in ids:
            ids.append(v)
    if not ids:
        return ""
    # naslov teksta samo za čitač ekrana i AI agente, da link nije samo „Pustite video“
    uz = ('<span class="vidljivo-samo-citacu">–</span><span class="vidljivo-samo-citacu">%s</span>' % naslov) if naslov else ""
    def poster(i):
        if i or not slika_videa:
            return ""
        return '<img class="yt-slika" src="%s" alt="" width="1920" height="1080" decoding="async">' % slika(slika_videa)
    return '<div class="yt-plejeri%s">%s</div>' % (" vise" if len(ids) > 1 else "", "".join(
        '<div class="yt-plejer"><a class="yt-fasada%s" data-yt="%s" href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener">%s'
        '<span class="yt-dugme" aria-hidden="true"></span><span class="yt-tekst">Pustite video</span>%s'
        '<span class="yt-izvor" aria-hidden="true" data-notr>YouTube</span></a></div>' % (" sa-slikom" if poster(i) else "", v, v, poster(i), uz)
        for i, v in enumerate(ids)))


_DIMENZIJE = {}


def _dimenzije(rel):
    if rel not in _DIMENZIJE:
        try:
            from PIL import Image
            with Image.open(os.path.join(STATIC, "ors-slike", unquote(rel))) as im:
                _DIMENZIJE[rel] = im.size
        except Exception:
            _DIMENZIJE[rel] = None
    return _DIMENZIJE[rel]


def odgovorne_slike(h):
    """Slike u člancima: širina i visina (bez skakanja teksta), srcset sa umanjenom kopijom od 800 px, lenjo učitavanje."""
    prva = [True]

    def zameni(m):
        tag = m.group(0)
        src = re.search(r'src="\{\{ROOT\}\}static/ors-slike/([^"]+)"', tag)
        if not src and re.search(r'src="https?://', tag) and "loading=" not in tag:   # slika sa drugog sajta: bar lenjo učitavanje
            return tag[:-1].rstrip("/").rstrip() + ' loading="lazy" decoding="async">'
        if not src or "_male/" in src.group(1) or "srcset=" in tag:
            return tag
        rel = src.group(1)
        dim = _dimenzije(rel)
        if not dim:
            return tag
        w, hh = dim
        dodatak = ""
        if "width=" not in tag:
            dodatak += ' width="%d" height="%d"' % (w, hh)
        if w > 1000:
            mala = mala_slika(rel)
            if "_male/" in mala:
                dodatak += ' srcset="%s 800w, {{ROOT}}static/ors-slike/%s %dw" sizes="(max-width: 860px) calc(100vw - 32px), 760px"' % (mala, rel, w)
        if "loading=" not in tag:
            dodatak += ' loading="eager" fetchpriority="high"' if prva[0] else ' loading="lazy"'
        if "decoding=" not in tag:
            dodatak += ' decoding="async"'
        prva[0] = False
        return tag[:-1].rstrip("/").rstrip() + dodatak + ">"
    return re.sub(r"<img\b[^>]*>", zameni, h)


def telo_clanka(a):
    h = razresi_arhivu(a["html"])
    sl = ""
    slika_kartice(a)  # učitava SLIKE_OPIS
    if a.get("slika") and not slika_u_html(a["slika"], a["html"]) and not u_listi_slika(a["slika"], SLIKE_OPIS.get("logo", [])):
        sl = '<img class="clanak-slika%s" src="%s" alt="%s" loading="lazy">' % (
            " slika-znak" if je_znak(a["slika"]) else "", slika(a["slika"]), html.escape(a.get("slika_opis") or SLIKE_ALT.get(a["slika"], ""), quote=True))
    nap = ""
    if a.get("slike_na_starom_sajtu"):
        nap = '<p class="napomena">Fotografije iz ovog teksta još nisu prenete na novi sajt.</p>'
    yt = yt_plejeri(a["html"], a.get("video_slika", ""), a["naslov"])
    if yt:
        sl = ""
    dok = ""
    if a.get("dokumenti"):   # dokumenti dodati u CMS-u (static/dokumenti/)
        dok = '<ul class="fajlovi">%s</ul>' % "".join(
            '<li><a href="%s"><span class="tip">%s</span>%s</a></li>' % (
                "{{ROOT}}" + d["fajl"].lstrip("/") if d["fajl"].startswith("/static/") else d["fajl"],
                os.path.splitext(d["fajl"])[1].lstrip(".").upper() or "PDF", html.escape(d.get("naziv") or os.path.basename(d["fajl"]), quote=False))
            for d in a["dokumenti"] if d.get("fajl"))
    return odgovorne_slike(sl.replace(' loading="lazy"', "") + yt + h + dok + nap)


ORS_ZNAK = ('<svg viewBox="0 0 64 64" aria-hidden="true" focusable="false"><circle cx="42" cy="32" r="20" fill="#B8188A"/>'
            '<circle cx="22" cy="32" r="22" fill="#fff"/><circle cx="22" cy="32" r="19" fill="#3AB89A"/></svg>')


AUTOR_PODRAZUMEVANO_ORS = True   # vesti bez upisanog autora prikazuju „ORS“ sa logom udruženja
AUTORI = {}   # src/podaci/autori/<ime-fajla>.json: autori koje urednik bira iz liste pri pisanju vesti


def autor_iz_liste(oznaka):
    if not AUTORI:
        for f in glob.glob(os.path.join(SRC, "podaci", "autori", "*.json")):
            AUTORI[os.path.splitext(os.path.basename(f))[0]] = json.load(open(f, encoding="utf-8"))
    return AUTORI.get(re.sub(r"\.json$", "", os.path.basename(str(oznaka or "").strip())), {})


def inicijali(ime):
    osobe = [o for o in re.split(r"\s+i\s+|,\s*", ime.strip()) if o]
    if len(osobe) > 1:   # više autora: prvo slovo imena prve dve osobe
        return "".join(inicijali(o)[0] for o in osobe[:2])
    reci = [r for r in re.split(r"[\s\-]+", re.sub(r"\b(dr|prof|mr|doc)\.?\s+", "", ime.strip(), flags=re.I)) if r[:1].isalpha()]
    return "".join(r[0].upper() for r in (reci[:1] + reci[-1:] if len(reci) > 1 else reci)) or "?"


def blok_autora(a):
    """Autor ispod naslova: okrugli avatar, ime i kratka uloga. Bez autora u CMS-u piše udruženje."""
    au = a.get("autor") or {}
    if not (au.get("ime") or "").strip() and a.get("autor_lista"):
        au = autor_iz_liste(a["autor_lista"])
    ime = (au.get("ime") or "").strip()
    if not ime and not AUTOR_PODRAZUMEVANO_ORS:
        return ""
    if not ime:
        uloga = _par("Udruženje obolelih od reumatskih bolesti Srbije", "Association of Rheumatic Disease Patients of Serbia")
        return ('<div class="autor"><span class="autor-avatar autor-znak">%s</span><div class="autor-tekst">'
                '<a class="autor-ime" href="o-nama.html">ORS</a><span class="autor-uloga">%s</span></div></div>' % (ORS_ZNAK, uloga))
    e = lambda t: html.escape(t, quote=True)
    sl = slika(au["slika"]) if au.get("slika") else ""
    avatar = ('<img class="autor-avatar" src="%s" alt="" width="44" height="44" loading="lazy" decoding="async">' % sl if sl
              else '<span class="autor-avatar autor-inicijali" aria-hidden="true">%s</span>' % e(inicijali(ime)))
    link = (au.get("link") or "").strip()
    ime_h = ('<a class="autor-ime" href="%s">%s</a>' % (e(link), e(ime))) if link else '<span class="autor-ime">%s</span>' % e(ime)
    uloga = (au.get("uloga") or "").strip()
    return '<div class="autor">%s<div class="autor-tekst">%s%s</div></div>' % (
        avatar, ime_h, ('<span class="autor-uloga">%s</span>' % e(uloga)) if uloga else "")


def stranica_clanka(a, arhiva, i):
    tema = a["teme"][0] if a["teme"] else None
    srodni = [x for x in arhiva if x["id"] != a["id"] and tema in x["teme"]][:5]
    nov = arhiva[i - 1] if i > 0 else None
    star = arhiva[i + 1] if i + 1 < len(arhiva) else None
    navig = '<nav class="clanak-nav" aria-label="Susedni tekstovi">%s%s</nav>' % (
        ('<a class="stariji" data-vest="%d" href="%s"><span>Stariji tekst</span>%s</a>' % (star["id"], VEST_LINK[star["id"]], html.escape(star["naslov"], quote=False))) if star else "<span></span>",
        ('<a class="noviji" data-vest="%d" href="%s"><span>Noviji tekst</span>%s</a>' % (nov["id"], VEST_LINK[nov["id"]], html.escape(nov["naslov"], quote=False))) if nov else "")
    bocno = '<aside class="bocno sidebar">'
    if srodni:
        bocno += '<div class="okvir"><h2>Još iz teme %s</h2><ul class="srodni">%s</ul><p><a href="tema-%s.html">Svi tekstovi</a></p></div>' % (
            TEME[tema][0], "".join('<li data-vest="%d"><a href="%s">%s</a><time datetime="%s">%s</time></li>' % (x["id"], VEST_LINK[x["id"]], html.escape(x["naslov"], quote=False), x["datum"], lep_datum(x["datum"])) for x in srodni), tema)
    bocno += ('<div class="okvir okvir-rezeda"><h2>Imate pitanje?</h2><p>Helper je osoba koja i sama živi sa reumatskom bolešću i zna kako je.</p>'
              '<a class="tel" href="tel:+381603344692" data-notr>060 33 44 692</a></div></aside>')
    stari = ""
    g = int(a["datum"][:4])
    if g <= DANAS_GODINA - 3:
        sr = ("Ovaj tekst je objavljen %d. godine. Podaci o lekovima, propisima, cenama i kontaktima su se u međuvremenu možda promenili. "
              "Za aktuelne informacije pogledajte <a href=\"lekovi.html\">lekove</a>, <a href=\"bolesti.html\">bolesti</a> ili pozovite helpera.") % g
        en_ = ("This article was published in %d. Information about medicines, regulations, prices and contacts may have changed since then. "
               "For current information see <a href=\"lekovi.html\">medicines</a>, <a href=\"bolesti.html\">conditions</a> or call a helper.") % g
        _par(sr, en_)
        stari = '<div class="napomena napomena-staro" role="note"><p>%s</p></div>' % sr
    uk = VESTI_UKRATKO.get(str(a["id"])) or ([a["ukratko"].strip(), ""] if (a.get("ukratko") or "").strip() else None)
    if uk:
        _par(*uk)
        stari += '<section class="ukratko" aria-labelledby="ukratko-naslov"><h2 id="ukratko-naslov">Ukratko</h2><p>%s</p></section>' % uk[0]
    telo = ('<div class="wrap sadrzaj-raspored"><article class="tekst clanak">%s<p class="clanak-meta dateline"><time datetime="%s">%s</time>%s</p>%s%s%s</article>%s</div>'
            % (blok_autora(a), a["datum"], lep_datum(a["datum"]), oznake_tema(a["teme"]), stari, telo_clanka(a) + (deli_html("vest-%d.html" % a["id"]) if a["id"] else ""), navig, bocno))
    # Opis za pretraživače: izvod, a ako je prekratak ili prazan (npr. „Kliknite ovde za download“), naslov teksta
    opis = a["izvod"] if len(_bez_html(a.get("izvod") or "")) >= 50 else a["naslov"]
    meta = {"naslov": html.escape(a["naslov"], quote=False), "opis": opis, "meni": "dogadjaji", "datum": a["datum"],
            "mrvice": [("Događaji i vesti", "dogadjaji.html"), ("Arhiva vesti", "arhiva.html")], "tip": "clanak"}
    if sum(1 for x in arhiva if x["naslov"].strip() == a["naslov"].strip()) > 1:   # isti naslov kod više tekstova: dodaj datum
        meta["seo_naslov"] = "%s (%s)" % (html.escape(a["naslov"], quote=False), lep_datum(a["datum"]))
    ime = "vest-%d.html" % a["id"]
    if a.get("slika"):
        meta["og_slika"] = og_slika_za(a["id"], a["slika"])
    au_ld = a.get("autor") if (a.get("autor") or {}).get("ime", "").strip() else (autor_iz_liste(a.get("autor_lista")) if a.get("autor_lista") else {})
    clanak_ld = {"@type": "NewsArticle", "headline": _bez_html(a["naslov"])[:110], "datePublished": a["datum"], "inLanguage": "sr-Latn",
                 "mainEntityOfPage": "%s/%s" % (SAJT_URL, ime),
                 "author": ({"@type": "Person", "name": au_ld["ime"].strip(), **({"jobTitle": au_ld["uloga"].strip()} if (au_ld.get("uloga") or "").strip() else {})}
                            if (au_ld.get("ime") or "").strip() else
                            {"@type": "NGO", "name": "Udruženje obolelih od reumatskih bolesti Srbije", "url": SAJT_URL + "/"}),
                 "publisher": {"@type": "NGO", "name": "Udruženje obolelih od reumatskih bolesti Srbije", "url": SAJT_URL + "/",
                               "logo": {"@type": "ImageObject", "url": SAJT_URL + "/static/img/icon-512.png"}}}
    if a.get("slika"):
        s = slika(raster_za(a["slika"]))
        if s:
            clanak_ld["image"] = s.replace("{{ROOT}}", SAJT_URL + "/") if not s.startswith("http") else s
    if len(_bez_html(opis)) >= 50:
        clanak_ld["description"] = _bez_html(opis)[:300]
    LD_STRANE[ime] = [clanak_ld]
    return meta, telo


# ---------------------------------------------------------------- Pregled pre čuvanja (CMS)
# Dve stranice samo za CMS (noindex, samo latinica): isti raspored kao prava vest i lista događaja,
# a static/js/cms-pregled.js u njih upisuje ono što urednik upravo kuca, pre čuvanja (poruka iz CMS-a).
# CMS ih otvara sa probne adrese (grana nacrt), jedine koja sme da se prikaže u okviru u CMS-u (objava.yml).
CMS_PREGLED_CLANKA = "cms-pregled-clanka.html"
CMS_PREGLED_DOGADJAJA = "cms-pregled-dogadjaja.html"
CMS_PREGLED_OZNAKA = "ORSPREGLED"


def _cms_pregled_podaci():
    """Teme, autori i opisi slika za skriptu pregleda (JSON u <script type="application/json">, ne izvršava se)."""
    autor_iz_liste("")   # učitava AUTORI
    podaci = {
        "teme": {k: [v[0], v[2] == "udruzenje"] for k, v in TEME.items()},
        "autori": {k: {x: a.get(x, "") for x in ("ime", "uloga", "slika", "link")} for k, a in AUTORI.items()},
        "alt": SLIKE_ALT,
        "meseci": MESECI_GEN,
        "meseci_kratko": MESECI_KRATKO,
    }
    return ('<script type="application/json" id="cms-pregled-podaci">%s</script>'
            % json.dumps(podaci, ensure_ascii=False).replace("</", "<\\/"))


def stranice_cms_pregleda(arhiva, ctx):
    o = CMS_PREGLED_OZNAKA
    lazni = {"id": 0, "naslov": o + "NASLOV", "datum": date.today().isoformat(), "teme": ["vesti"],
             "html": "<p>%sTELO</p>" % o, "izvod": "", "ukratko": o + "UKRATKO"}
    sacuvano = dict(LD_STRANE)
    meta, telo = stranica_clanka(lazni, [lazni] + arhiva, 0)
    LD_STRANE.clear()
    LD_STRANE.update(sacuvano)
    import hashlib
    with open(os.path.join(STATIC, "js", "cms-pregled.js"), "rb") as f:
        v = hashlib.sha1(f.read()).hexdigest()[:10]   # /static/js/* se kešira godinu dana
    skripta = '<script src="{{ROOT}}static/js/cms-pregled.js?v=%s" defer></script>' % v
    traka = ('<div class="cms-pregled-traka" role="note"><div class="wrap">Pregled iz CMS-a: ovako će izgledati posle čuvanja. '
             'Stranica još nije na sajtu.</div></div>')
    meta = dict(meta, noindex=True, seo_naslov=None, og_slika=None, mrvice=[("Događaji i vesti", "dogadjaji.html"), ("Arhiva vesti", "arhiva.html")])
    out = [(CMS_PREGLED_CLANKA, meta, traka + telo + _cms_pregled_podaci() + skripta)]
    telo_d = ('<div class="wrap sadrzaj-raspored"><div><h2>Kalendar</h2><div data-cms-dogadjaji>{{DOGADJAJI:SVE}}</div></div></div>')
    meta_d = {"naslov": "Događaji i vesti", "meni": "dogadjaji", "noindex": True, "opis": "Pregled događaja iz CMS-a.",
              "uvod": "Redovne aktivnosti, najavljeni skupovi i dani svesti koje obeležavamo svake godine."}
    out.append((CMS_PREGLED_DOGADJAJA, meta_d, traka + zameni_oznake(telo_d, ctx) + _cms_pregled_podaci() + skripta))
    return out


def stranica_godine(g, clanci):
    """Kompaktni način (za prototip): svi tekstovi godine kao kartice, ceo tekst se otvara u kartici."""
    delovi = []
    for a in clanci:
        sl = slika_kartice(a)
        telo = razresi_arhivu(a["html"])
        delovi.append('<li class="vest-kartica vest-siroka" id="v%d" data-god="%s" data-teme="%s"><div class="vk-slika">%s</div><div class="vk-telo">'
                      '<time datetime="%s">%s</time><h2>%s</h2><p data-en-izostavi>%s</p><div class="oznake">%s</div>'
                      '%s<details class="vk-ceo"><summary class="dugme dugme-obrub dugme-mali"><span class="vk-otvori">Pročitajte ceo tekst</span><span class="vk-zatvori">Zatvorite tekst</span></summary><div class="tekst clanak">%s</div></details></div></li>'
                      % (a["id"], g, " ".join(a["teme"]), sl, a["datum"], lep_datum(a["datum"]), html.escape(a["naslov"], quote=False),
                         html.escape(a["izvod"], quote=False), oznake_tema(a["teme"]), yt_plejeri(a["html"], a.get("video_slika", ""), a["naslov"]), telo))
    meta = {"naslov": "Vesti iz %s. godine" % g, "opis": "Svi tekstovi ORS-a objavljeni %s. godine." % g, "meni": "dogadjaji",
            "mrvice": [("Događaji i vesti", "dogadjaji.html"), ("Arhiva vesti", "arhiva.html")],
            "uvod": "%d tekstova, od najnovijeg ka najstarijem." % len(clanci)}
    return meta, '<div class="wrap" style="padding-top:28px;padding-bottom:64px">%s<ul class="arhiva-lista arhiva-siroka">%s</ul></div>' % (pretraga(len(clanci), clanci), "".join(delovi))


# ---------------------------------------------------------------- Slike za Instagram i Facebook
# Za svaku vest od MREZE_OD_GODINE: objava 4:5, priča 9:16 i Facebook 1200×630 u ORS stilu (slike_za_mreze.py),
# u dist/static/mreze/. Stranica za-mreze.html (noindex, nije u meniju) ih prikazuje sa gotovim tekstom za objavu.
# Slike se čuvaju u avif-kes/mreze/ (GitHub Actions ga pamti), pa se prave samo za nove ili izmenjene vesti.
MREZE_OD_GODINE = DANAS_GODINA - 2
MREZE_STRANICA = "za-mreze.html"
MREZE_VRSTE = [("instagram", "Instagram objava", "1080 × 1350"), ("prica", "Priča (Instagram, Facebook)", "1080 × 1920"),
               ("facebook", "Facebook objava", "1200 × 630")]


def _vesti_za_mreze(arhiva):
    return [a for a in arhiva if a.get("id") and int(a["datum"][:4]) >= MREZE_OD_GODINE]


def _podaci_za_mreze(a):
    foto = lokalna_slika(a["slika"]) if a.get("slika") else None
    return {"id": a["id"], "naslov": _bez_html(a["naslov"]), "datum": lep_datum(a["datum"]),
            "tema": TEME.get(a["teme"][0], ("Vesti",))[0] if a.get("teme") else "Vesti",
            "adresa": SAJT_URL.split("//", 1)[-1].replace("www.", ""), "foto": foto,
            "znak": bool(foto) and je_znak(a["slika"])}


def napravi_slike_za_mreze(arhiva):
    try:
        import slike_za_mreze
    except ImportError:   # nema Pillow-a
        return 0
    import hashlib
    izlaz = os.path.join(DIST, "static", "mreze")
    kes = os.path.join(AVIF_KES, "mreze")
    os.makedirs(izlaz, exist_ok=True)
    h_koda = hashlib.sha1()
    for p in [slike_za_mreze.__file__, slike_za_mreze.LOGO] + sorted(glob.glob(os.path.join(slike_za_mreze.FONTOVI, "*.ttf"))):
        with open(p, "rb") as f:
            h_koda.update(f.read())
    novih, koriste = 0, set()
    for a in _vesti_za_mreze(arhiva):
        v = _podaci_za_mreze(a)
        h = hashlib.sha1(h_koda.digest() + json.dumps(v, sort_keys=True).encode())
        if v["foto"]:
            st = os.stat(v["foto"])
            h.update(("%d-%d" % (st.st_size, int(st.st_mtime))).encode())
        mapa = os.path.join(kes, h.hexdigest()[:16])
        koriste.add(os.path.basename(mapa))
        imena = ["vest-%s-%s.jpg" % (a["id"], x) for x, _, _ in MREZE_VRSTE]
        if not all(os.path.exists(os.path.join(mapa, i)) for i in imena):
            try:
                slike_za_mreze.napravi(v, mapa)
                novih += 1
            except Exception as e:
                print("Slike za mreže: vest %s nije uspela (%s)" % (a["id"], e))
                continue
        for i in imena:
            shutil.copyfile(os.path.join(mapa, i), os.path.join(izlaz, i))
    for d in (os.listdir(kes) if os.path.isdir(kes) else []):   # izmenjene i stare vesti: kopije se brišu iz keša
        if d not in koriste:
            shutil.rmtree(os.path.join(kes, d), ignore_errors=True)
    return novih


def stranica_za_mreze(arhiva):
    """Spisak vesti sa gotovim slikama i tekstom za objavu (za onoga ko vodi društvene mreže udruženja)."""
    kartice = []
    for a in _vesti_za_mreze(arhiva):
        nas = _bez_html(a["naslov"])
        izv = _bez_html(a.get("izvod") or "")
        if izv.lower().startswith(nas.lower()[:40]) or len(izv) < 50:
            izv = ""
        link = "%s/vest-%d.html" % (SAJT_URL, a["id"])
        tekst = nas + ("\n\n" + izv if izv else "") + "\n\nPročitajte više: " + link
        slike = "".join(
            '<li><a href="{{ROOT}}static/mreze/vest-%d-%s.jpg" download>%s</a> <span class="tekst-prigusen">%s</span></li>' % (a["id"], x, opis, dim)
            for x, opis, dim in MREZE_VRSTE)
        kartice.append(
            '<li class="mreze-vest" data-notr><img src="{{ROOT}}static/mreze/vest-%d-instagram.jpg" width="216" height="270" loading="lazy" alt="">'
            '<div><h2 class="naslov-mali"><a href="vest-%d.html">%s</a></h2><p class="tekst-prigusen">%s</p>'
            '<ul class="mreze-preuzmi">%s</ul>'
            '<label for="mreze-tekst-%d">Tekst za objavu</label>'
            '<textarea id="mreze-tekst-%d" rows="5" readonly>%s</textarea>'
            '<button type="button" class="kopiraj" data-kopiraj="%s" data-gotovo="Kopirano">Kopirajte tekst</button></div></li>'
            % (a["id"], a["id"], html.escape(nas, quote=False), lep_datum(a["datum"]), slike, a["id"], a["id"],
               html.escape(tekst, quote=False), html.escape(tekst, quote=True)))
    telo = ('<div class="wrap mreze-strana"><div class="tekst"><p>Za svaku vest od %d. godine sajt sam pravi tri slike u ORS stilu: '
            'objavu za Instagram, priču i objavu za Facebook. Preuzmite sliku, kopirajte tekst i objavite. '
            'Slike se prave iznova pri svakoj objavi sajta, pa nova vest ovde stigne čim se objavi.</p>'
            '<p>Instagram ne pravi linkove u opisu objave, zato tamo napišite „link je u opisu profila“ ili podelite priču sa nalepnicom za link.</p></div>'
            '<ul class="mreze-spisak">%s</ul></div>' % (MREZE_OD_GODINE, "".join(kartice)))
    meta = {"naslov": "Slike za društvene mreže", "noindex": True, "opis": "Gotove slike i tekst za objavu vesti na Instagramu i Facebook-u.",
            "mrvice": [("Događaji i vesti", "dogadjaji.html")]}
    return MREZE_STRANICA, meta, telo


def stranica_teme(t, arhiva):
    cl = [a for a in arhiva if t in a["teme"]]
    naziv, opis, _ = TEME[t]
    telo = ('<div class="wrap sadrzaj-raspored"><div class="tekst-siri">%s%s</div><aside class="bocno sidebar"><div class="okvir"><h2>Teme</h2>%s</div>'
            '<div class="okvir"><h2>Cela arhiva</h2><p>Svi tekstovi od 2015. godine, po godinama.</p><a class="dugme dugme-obrub dugme-mali" href="arhiva.html">Arhiva vesti</a></div></aside></div>'
            % (pretraga(len(cl), cl), lista_arhive(cl, po_godinama=len(cl) > 25), cipovi_tema(arhiva, t)))
    meta = {"naslov": naziv, "opis": opis, "meni": "dogadjaji", "uvod": opis,
            "mrvice": [("Događaji i vesti", "dogadjaji.html"), ("Arhiva vesti", "arhiva.html")]}
    return meta, telo


def listici_html(bolesti):
    """Listići za čekaonice: jedna strana po bolesti, sa QR kodom ka stranici bolesti (alati/listici_qr.py)."""
    _par("Više o bolesti, lečenju i podršci", "More about the disease, treatment and support")
    _par("Skenirajte kod telefonom ili otvorite:", "Scan the code with your phone or open:")
    _par("Pitajte helpera, osobu koja i sama živi sa reumatskom bolešću:", "Ask a helper, someone who lives with a rheumatic disease themselves:")
    out = ""
    for b in bolesti:
        if not b.get("ukratko3"):
            continue
        out += ('<section class="listic" aria-labelledby="l-%s"><h2 id="l-%s">%s</h2><div class="listic-red"><div><p>%s</p>'
                '<p><strong>Pitajte helpera, osobu koja i sama živi sa reumatskom bolešću:</strong> <span data-notr>060 33 44 692</span></p></div>'
                '<div><p><strong>Više o bolesti, lečenju i podršci</strong></p><p>Skenirajte kod telefonom ili otvorite:</p>'
                '<img src="{{ROOT}}static/img/qr/bolest-%s.svg" alt="QR kod: %s/bolest-%s.html" width="140" height="140"><p data-notr>www.ors.rs/bolest-%s.html</p></div></div>'
                '<p class="listic-potpis">Udruženje obolelih od reumatskih bolesti Srbije (ORS)</p></section>') % (
            b["slug"], b["slug"], b["naziv"], b["ukratko3"][0], b["slug"], SAJT_URL, b["slug"], b["slug"])
    return out


def lista_tema_kratko(arhiva, t, n):
    cl = [a for a in arhiva if t in a["teme"]][:n]
    return ('<ul class="srodni srodni-siri">%s</ul><p><a href="tema-%s.html">Svi tekstovi iz teme %s (%d)</a></p>'
            % ("".join('<li data-vest="%d"><a href="%s">%s</a><time datetime="%s">%s</time></li>' % (x["id"], VEST_LINK[x["id"]], html.escape(x["naslov"], quote=False), x["datum"], lep_datum(x["datum"])) for x in cl),
               t, TEME[t][0], len([a for a in arhiva if t in a["teme"]])))


def lep_naziv_fajla(n):
    n = unquote(n)
    n = re.sub(r"\.[A-Za-z0-9]{2,4}$", "", n)
    n = re.sub(r"[_\-]+", " ", n).strip()
    return n[:1].upper() + n[1:]


def strane_za_pdf():
    """PDF → stranica na kojoj je tekst tog dokumenta (okvir „… u PDF-u“ u bočnoj koloni), za „Čitajte na sajtu“ u listi svih dokumenata."""
    mapa = {}
    for put in sorted(glob.glob(os.path.join(SRC, "podaci", "stranice", "*.json"))):
        d = json.load(open(put, encoding="utf-8"))
        for b in d.get("bocno", []):
            if b.get("_block") == "okvir" and "PDF" in (b.get("naslov") or ""):
                m = re.match(r"\{\{ORS-FAJL:([^}]+)\}\}", b.get("dugme_link") or "")
                if m:
                    mapa.setdefault(unquote(m.group(1)), os.path.basename(put)[:-5] + ".html")
    for put in sorted(glob.glob(os.path.join(SRC, "stranice", "*.html"))):
        m = re.search(r"<h2>[^<]*u PDF-u</h2>.*?href=\"\{\{ORS-FAJL:([^}]+)\}\}\"", open(put, encoding="utf-8").read(), re.S)
        if m:
            mapa.setdefault(unquote(m.group(1)), os.path.basename(put))
    return mapa


def lista_fajlova(fajlovi):
    if LOKALNI_FAJLOVI:  # dokumenti kojih nema ni na starom sajtu se ne nude
        fajlovi = [f for f in fajlovi if os.path.exists(os.path.join(STATIC, "ors-fajlovi", unquote(f["put"])))]
    # Ljudski naslovi po sadržaju dokumenta; null = duplikat ili logotip, ne prikazuje se
    naslovi = ucitaj("fajlovi-naslovi.json")
    strane = strane_za_pdf()
    lista = []
    for f in fajlovi:
        n = naslovi.get(f["put"], lep_naziv_fajla(f["naziv"]))
        if n:
            lista.append((n, f))
    grupe = {}
    for n, f in sorted(lista, key=lambda x: x[0].lower()):
        ext = (os.path.splitext(unquote(f["put"]))[1][1:] or "fajl").upper()
        gid = grupa_fajla(n, ext)
        if gid == "udruzenje":   # dokumenti o udruženju ostaju lista linkova, bez naslovnica
            li = '<li><a href="%s"><span class="tip">%s</span><span class="fajl-naslov">%s</span></a></li>' % (fajl(f["put"]), html.escape(ext), html.escape(n))
        else:   # kartica sa sličicom prve strane (alati/dokumenti-naslovne.py)
            li = kartica_materijala(html.escape(n), pdf=fajl(f["put"]), strana=strane.get(unquote(f["put"])), tip=html.escape(ext))
        grupe.setdefault(gid, []).append(li)
    delovi = ""
    for i, (gid, gnaslov) in enumerate(GRUPE_FAJLOVA):
        if gid not in grupe:
            continue
        otv = " open data-otvoreno" if not delovi else ""
        delovi += ('<details class="arhiva-godina fajlovi-grupa" id="dok-%s"%s><summary><span class="ag-god">%s</span><span class="ag-broj">%d</span></summary>'
                   '<ul class="%s">%s</ul></details>') % (gid, otv, gnaslov, len(grupe[gid]), "fajlovi fajlovi-svi" if gid == "udruzenje" else "materijali-kartice fajlovi-kartice", "".join(grupe[gid]))
    return ('<div class="pretraga pretraga-fajlovi"><label for="trazi-fajl">Pretražite %d dokumenata</label><input id="trazi-fajl" type="search" data-pretraga="fajlovi" placeholder="npr. biološki lekovi, banja, ishrana" autocomplete="off">'
            '<p class="pretraga-nema" hidden>Nema dokumenata za ovu pretragu.</p></div>%s') % (len(lista), delovi)


GRUPE_FAJLOVA = [
    ("bolesti", "Brošure i vodiči o bolestima"), ("lecenje", "Lekovi i lečenje"), ("ishrana", "Ishrana i vežbanje"),
    ("rad", "Rad, prava i rehabilitacija"), ("predavanja", "Stručna predavanja i radovi"), ("izvestaji", "Izveštaji i kongresi"),
    ("zagovaranje", "Deklaracije i zagovaranje"), ("udruzenje", "O udruženju"),
]


def grupa_fajla(n, ext):
    m = n.lower()
    if re.search(r"biografija|statut|osnivačk|deset godina|godišnji izveštaj|annual report|medijski izveštaj|media report|rts|svetski dan artritisa", m):
        return "udruzenje"
    if re.search(r"deklaracij|declaration|zagovaranj|samit|summit|edgar stene|transferability|anketa pare", m):
        return "zagovaranje"
    if re.search(r"program kongresa|izveštaj|konferencij|kongres|sastanak grupe|vebinar|welcome to serbia", m):
        return "izvestaji"
    if re.search(r"priručnik za (zaposlene|povratak|mlade)|radn[aeu] (sposobnost|produktivnost)|rehabilitacij|cenovnik|pravilnik", m):
        return "rad"
    if re.search(r"ishran|dijet|kalcijum|vežb|fizičk|kolagen|vitamin d", m) and ext in ("PDF", "DOC") or re.search(r"ishran|dijet|kalcijum|letak sa vežbama", m):
        return "ishrana"
    if ext in ("PPT", "PPTX") or re.search(r"naučni rad|komunikacij|optimizm|kvalitet života|porodičnog zdravlja|uticaj terapije|psihofizičk|predavanje", m):
        return "predavanja"
    if re.search(r"lek|metotreksat|biosimilar|glukokortikoid|imunizacij|vakcin|covid|t2t|terapij|praćenje|procena težine|hirurš", m):
        return "lecenje"
    return "bolesti"

# ---------------------------------------------------------------- izrada
META_RE = re.compile(r"^\s*<!--meta\s*(\{.*?\})\s*-->", re.S)


# ---------------------------------------------------------------- početna: lekovi, pitanja, preporuka meseca (65–72)
def izbor_leka(lekovi):
    _par("Izaberite lek", "Choose a medicine")
    opcije = "".join('<option value="lek-%s.html">%s</option>' % (l["slug"], l["naziv"]) for l in sorted(lekovi, key=lambda x: x["naziv"]))
    for l in lekovi:
        _par('<option value="lek-%s.html">%s</option>' % (l["slug"], l["naziv"]), '<option value="lek-%s.html">%s</option>' % (l["slug"], l.get("naziv_en") or l["naziv"]))
    return '<option value="">Izaberite lek</option>' + opcije


# „Moja bolest“ na naslovnoj: posetilac izabere bolest, a site.js otkrije njen okvir (izbor ostaje u pregledaču, ključ
# ors-bolest). Lekovi se čitaju iz odeljka „Kod kojih bolesti se koristi“ na stranici leka, pa spisak uvek prati te tekstove.
BOLEST_U_LEKU = {
    "reumatoidni-artritis": r"reumatoidnog artritisa",
    "lupus": r"lupus",
    "sistemska-skleroza": r"sistemske skleroze",
    "aksijalni-spondiloartritis": r"spondil",
    "psorijazni-artritis": r"(?<!juvenilnog )psorijaznog artritisa",
    "juvenilni-artritis": r"juvenilnog",
    "sjogrenov-sindrom": r"Šegrenov",
    "polimijalgija-reumatika": r"polimijalgij",
    "vaskulitisi": r"vaskulitis|arteritis",
    "dermatomiozitis-polimiozitis": r"bolesti mišića",
}


def lekovi_za_bolest(slug, lekovi):
    izraz = BOLEST_U_LEKU.get(slug)
    if not izraz:
        return []
    return sorted((l for l in lekovi if any(vrsta == "li" and re.search(izraz, sr) for sek in l["sekcije"] if sek["id"] == "bolesti"
                                            for vrsta, sr, _ in sek["blokovi"])), key=lambda l: l["naziv"])


def izbor_bolesti(bolesti):
    _par("Izaberite bolest", "Choose a condition")
    out = '<option value="">Izaberite bolest</option>'
    for b in bolesti:
        ime = b.get("kratko_ime", b["naziv"])
        _par(ime, b.get("kratko_en", b["naziv"]))
        out += '<option value="%s">%s</option>' % (b["slug"], ime)
    return out


def moja_bolest(ctx):
    for t in (("Vaš izbor", "Your choice"), ("Vodiči i saveti", "Guides and advice"), ("Lekovi", "Medicines"), ("Vesti o ovoj bolesti", "News on this condition"),
              ("Sve o ovoj bolesti", "All about this condition"), ("Sve vesti o bolesti", "All news on this condition"), ("Prvi koraci posle dijagnoze", "First steps after diagnosis"),
              ("Promenite izbor", "Change your choice"), ("Lek propisuje lekar. Ovo je spisak lekova o kojima pišemo.", "Medicines are prescribed by your doctor. This is a list of the ones we write about.")):
        _par(*t)
    out = ""
    dijagnoze = {b["slug"] for b in ucitaj_dijagnoze()}
    for b in ctx["bolesti"]:
        slug, ime = b["slug"], b.get("kratko_ime", b["naziv"])
        vodici = '<li><a href="bolest-%s.html">Sve o ovoj bolesti</a></li>' % slug
        if slug in dijagnoze:
            vodici += '<li><a href="dijagnoza-%s.html">Prvi koraci posle dijagnoze</a></li>' % slug
        for tekst, link in [(t, l) for t, l in b.get("materijali") or [] if re.fullmatch(r"(vodic|vezbe)-[\w-]+\.html", l)][:3]:
            vodici += '<li><a href="%s">%s</a></li>' % (link, tekst.replace(" (čitajte na sajtu)", ""))
        kolone = '<div><h4>Vodiči i saveti</h4><ul>%s</ul></div>' % vodici
        lekovi = lekovi_za_bolest(slug, ctx["lekovi"])
        for l in lekovi:
            _par(l["naziv"], l["naziv_en"])
        if lekovi:
            kolone += ('<div><h4>Lekovi</h4><ul class="mb-lekovi">%s</ul><p class="pomoc">Lek propisuje lekar. Ovo je spisak lekova o kojima pišemo.</p></div>'
                       % "".join('<li><a href="lek-%s.html">%s</a></li>' % (l["slug"], l["naziv"]) for l in lekovi))
        # samo tekstovi koji bolest imaju u naslovu (tema obuhvata i one koji je samo pominju), bez skoro istih naslova
        vesti = []
        for a in ctx["arhiva"]:
            if len(vesti) < 2 and slug in TEME_BOLESTI and re.search(TEME_BOLESTI[slug][2], a["naslov"], re.I) \
                    and not any(difflib.SequenceMatcher(None, a["naslov"].lower(), v["naslov"].lower()).ratio() > .85 for v in vesti):
                vesti.append(a)
        if any(slug in a.get("teme", []) for a in ctx["arhiva"]):
            kolone += '<div><h4>Vesti o ovoj bolesti</h4><ul>%s<li><a href="tema-%s.html">Sve vesti o bolesti</a></li></ul></div>' % (
                "".join('<li data-vest="%d"><a href="%s">%s</a></li>' % (a["id"], VEST_LINK.get(a["id"], "arhiva.html"), html.escape(a["naslov"], quote=False)) for a in vesti), slug)
        out += ('<section class="okvir moja-bolest" data-bolest="%s" aria-labelledby="mb-%s" hidden><div class="mb-zaglavlje"><div><p class="mb-oznaka">Vaš izbor</p>'
                '<h3 id="mb-%s" tabindex="-1">%s</h3></div><button type="button" class="dugme dugme-obrub dugme-mali" data-mb-promeni>Promenite izbor</button></div>'
                '<div class="mb-kolone">%s</div></section>') % (slug, slug, slug, ime, kolone)
    return out


def pocetna_pitanja(n=3):
    d = ucitaj("pitanja.json")
    pitanja = [(b, b2) for sk in d["sekcije"] for b, b2 in zip(sk["blokovi"], sk["blokovi"][1:]) if b[0] == "q" and b2[0] == "a"][:n]
    out = ""
    for q, a in pitanja:
        _par(q[1], q[2]); _par(a[1], a[2])
        out += '<details class="pitanje"><summary>%s</summary><div><p>%s</p></div></details>' % (q[1], a[1])
    return '<div class="pitanja-pocetna">%s</div>' % out


PREPORUKA_IDS = (809, 795, 774)   # samo noviji tekstovi sa „Ukratko“ (556 i 618 čekaju lekara)


def preporuka_meseca(arhiva):
    ids = [i for i in PREPORUKA_IDS if str(i) in VESTI_UKRATKO]
    if not ids:
        return ""
    import datetime
    i = ids[datetime.date.today().month % len(ids)]
    a = next((x for x in arhiva if x["id"] == i), None)
    if not a:
        return ""
    uk = VESTI_UKRATKO[str(i)]
    _par(*uk)
    _par("Pročitajte ceo tekst", "Read the full article")
    sl = mala_slika(a["slika"]) if a.get("slika") else ""
    slika_html = ('<img%s src="%s" alt="" width="640" height="400" loading="lazy" decoding="async">' % (' class="slika-znak"' if je_znak(sl) else "", sl)) if sl else '<span class="preporuka-motiv" aria-hidden="true"><span></span><span></span></span>'
    return ('<article class="preporuka"><div class="preporuka-slika">%s</div><div class="preporuka-telo"><p class="clanak-meta"><time datetime="%s">%s</time></p>'
            '<h3><a href="%s">%s</a></h3><p>%s</p><p><a class="dugme dugme-obrub dugme-mali" href="%s">Pročitajte ceo tekst</a></p></div></article>'
            % (slika_html, a["datum"], lep_datum(a["datum"]), VEST_LINK.get(i, "arhiva.html"), html.escape(a["naslov"], quote=False), uk[0], VEST_LINK.get(i, "arhiva.html")))


def zameni_oznake(s, ctx):
    if "{{LEKOVI:IZBOR}}" in s:
        s = s.replace("{{LEKOVI:IZBOR}}", izbor_leka(ctx["lekovi"]))
    if "{{MOJA-BOLEST}}" in s:
        s = s.replace("{{MOJA-BOLEST}}", moja_bolest(ctx)).replace("{{BOLESTI:IZBOR}}", izbor_bolesti(ctx["bolesti"]))
    if "{{PITANJA:3}}" in s:
        s = s.replace("{{PITANJA:3}}", pocetna_pitanja(3))
    if "{{PREPORUKA}}" in s:
        s = s.replace("{{PREPORUKA}}", preporuka_meseca(ctx["arhiva"]))
    s = s.replace("{{VESTI:3}}", kartice_vesti(ctx["vesti"][:3]))
    s = s.replace("{{VESTI:SVE}}", kartice_vesti(ctx["vesti"]))
    s = s.replace("{{DOGADJAJI:3}}", lista_dogadjaja(sorted(ctx["dogadjaji"], key=_red_dogadjaja)[:3], kratko=True))
    s = s.replace("{{DANI:3}}", vazni_datumi(3)).replace("{{DANI:SVE}}", vazni_datumi())
    if "{{DOGADJAJI:IZBOR}}" in s:
        s = s.replace("{{DOGADJAJI:IZBOR}}", izbor_dogadjaja(ctx["dogadjaji"]))
    s = s.replace("{{DOGADJAJI:SVE}}", kalendar_dogadjaja(ctx["dogadjaji"]) + pretplata_kalendar())
    s = s.replace("{{BOLESTI}}", lista_bolesti(ctx["bolesti"]))
    if "{{BOLESTI:PRICA}}" in s:
        s = s.replace("{{BOLESTI:PRICA}}", prica_bolesti(ctx["bolesti"]))
    if "{{SVETSKI-DAN:OVE-GODINE}}" in s:
        s = s.replace("{{SVETSKI-DAN:OVE-GODINE}}", svetski_dan_ove_godine(ctx))
    if "{{SVETSKI-DAN:GODINE}}" in s:
        s = s.replace("{{SVETSKI-DAN:GODINE}}", svetski_dan_godine())
    cipovi = ""
    for b in ctx["bolesti"]:
        ilu = re.sub(r'\s(role|aria-label)="[^"]*"', "", ILUSTRACIJE[b["slug"]]() if b["slug"] in ILUSTRACIJE else "").replace("<svg ", '<svg aria-hidden="true" focusable="false" ', 1)
        f = '<a href="bolest-%s.html">%s<span>%s</span></a>'
        _par(f % (b["slug"], ilu, b.get("kratko_ime", b["naziv"])), f % (b["slug"], ilu, b.get("kratko_en", b["naziv"])))
        cipovi += "<li>%s</li>" % (f % (b["slug"], ilu, b.get("kratko_ime", b["naziv"])))
    s = s.replace("{{BOLESTI:CIPOVI}}", '<ul class="bolesti-cipovi">%s</ul>' % cipovi)
    s = s.replace("{{MREZE}}", mreze_html("mreze mreze-velike"))
    s = s.replace("{{ORS-ZNAK}}", ZNAK)
    if "{{ISTAKNUTO}}" in s:
        s = s.replace("{{ISTAKNUTO}}", istaknuto_html(ctx["vesti"]))
    if "{{PRICE_CLANOVA}}" in s:
        s = s.replace("{{PRICE_CLANOVA}}", price_lista_html(ctx["price"]))
    if "{{PRICE_CLANOVA:OBRAZAC}}" in s:
        s = s.replace("{{PRICE_CLANOVA:OBRAZAC}}", price_obrazac())
    if "{{GALERIJA}}" in s:
        s = s.replace("{{GALERIJA}}", galerija_html())
    s = s.replace("{{LEKOVI:PREGLED}}", pregled_lekova(ctx["lekovi"]))
    for k, v in IKONE.items():
        s = s.replace("{{IKONA:%s}}" % k, v)
    s = kartice_materijala(s)
    s = naslovne_u_okviru(s)
    s = re.sub(r"\{\{SLIKA:([^}]+)\}\}", lambda m: slika(m.group(1)), s)
    s = re.sub(r"\{\{ORS-(SLIKA|FAJL):([^}]+)\}\}", lambda m: (slika if m.group(1) == "SLIKA" else fajl)(m.group(2)), s)
    a = ctx["arhiva"]
    s = s.replace("{{ARHIVA}}", lista_arhive(a))
    s = s.replace("{{ARHIVA:PRETRAGA}}", pretraga(len(a), a))
    s = s.replace("{{ARHIVA:BROJ}}", str(len(a)))
    s = s.replace("{{TEME}}", cipovi_tema(a))
    s = s.replace("{{LISTICI}}", listici_html(ctx["bolesti"]))
    s = re.sub(r"\{\{TEMA:([\w-]+):(\d+)\}\}", lambda m: lista_tema_kratko(a, m.group(1), int(m.group(2))), s)
    s = s.replace("{{FAJLOVI}}", lista_fajlova(ctx["fajlovi"]))
    s = re.sub(r"\{\{VEST:(\d+)\}\}", lambda m: VEST_LINK.get(int(m.group(1)), "arhiva.html"), s)
    return s


STARE_KATEGORIJE = {1: "eular", 2: "kongres", 4: "izvestaji", 7: "projekti", 10: "eular-pare", 11: "agora", 12: "enfa", 13: "stinova-nagrada",
                    15: "vesti", 16: "epis", 17: "saveti", 18: "sistemska-skleroza", 21: "time2research", 22: "psiholoski-kutak"}
STARE_STRANICE = {"O-nama": "o-nama.html", "Clanstvo": "clanstvo.html", "Predsednica": "o-nama.html", "Upravni-odbor": "o-nama.html",
                  "Nadzorni-odbor": "o-nama.html", "Osnivaci": "o-nama.html", "Podruznice": "kontakt.html", "Donatori": "o-nama.html",
                  "Partneri": "o-nama.html", "Kontakt": "kontakt.html", "Kurs-samopomoci": "podrska.html", "Vezbe": "podrska.html",
                  "Uticaj-drustveno-ekonomskih-faktora-na-zamor-anskioznost-i-depresiju": "projekti.html"}



TEMA_SKRIPTA = "(function(){try{var d=document.documentElement,c=d.classList;c.add('js');var g=function(k){return localStorage.getItem(k)},t=g('ors-tema'),v=g('ors-velicina');if(t==='tamna'||(!t&&window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches))d.setAttribute('data-tema','tamna');if(v===null&&g('ors-veci-tekst')==='1')v='1';if(v==='1')c.add('veci-tekst');if(v==='2')c.add('najveci-tekst');var o={'ors-disleksija':'disleksija','ors-kontrast':'visok-kontrast','ors-razmak':'razmak','ors-levo':'levo','ors-linkovi':'istaknuti-linkovi','ors-mirno':'mirno','ors-kursor':'veliki-kursor','ors-lenjir':'lenjir-ukljucen','ors-slike':'bez-slika','ors-citanje':'rezim-citanja'};for(var k in o)if(g(k)==='1')c.add(o[k]);if(c.contains('disleksija')){var f=document.createElement('link');f.rel='preload';f.as='font';f.type='font/woff2';f.crossOrigin='anonymous';f.href=(/\\/(lat|en)\\//.test(location.pathname)?'../':'')+'static/fonts/opendyslexic-latin-400-normal.woff2';document.head.appendChild(f)}try{var s=JSON.parse(g('ors-saglasnost'));if(!s||s.v!==1||!s.d||Date.now()-s.d>31536e6)c.add('kol-ceka')}catch(e){c.add('kol-ceka')}var w=g('ors-vid');if(w&&/^[a-z-]+$/.test(w))c.add('vid-'+w);var m=g('ors-mirno');if(m==='0')c.add('pokreti');else if(m===null&&window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)c.add('mirno');addEventListener('pagereveal',function(e){if(e.viewTransition&&c.contains('mirno'))e.viewTransition.skipTransition()})}catch(e){}})()"

# Prijava problema sa pristupačnošću (link u podnožju i u panelu Prikaz). Bez JavaScript-a link otvara mejl.
PRIJAVA_PROBLEMA = """<dialog class="prijava-prozor" id="prijava-prozor" aria-labelledby="pp-prijava-naslov">
  <form class="obrazac" method="dialog" novalidate data-prijava-problem-forma toolname="report_accessibility_problem" tooldescription="Report to ORS that something on the current page cannot be read or used (accessibility problem). The page address is sent automatically. Never include a diagnosis or other health data. The person must review and submit.">
    <h2 id="pp-prijava-naslov">Nešto ne možete da pročitate ili koristite?</h2>
    <p class="pomoc" id="pp-prijava-opis">Opišite šta ne radi. Adresa ove stranice se šalje sama. Ne upisujte dijagnozu ni druge podatke o zdravlju.</p>
    <div class="polje-red"><label for="pp-opis">Šta ne radi <span aria-hidden="true">*</span></label>
      <textarea class="polje" id="pp-opis" name="Opis" rows="4" required maxlength="2000" aria-describedby="pp-prijava-opis pp-g-opis"></textarea>
      <p class="greska" id="pp-g-opis" hidden>Opišite ukratko šta ne radi.</p></div>
    <div class="polje-red"><label for="pp-mejl">E-pošta za odgovor (nije obavezno)</label>
      <input class="polje" id="pp-mejl" name="E-pošta" type="email" autocomplete="email" aria-describedby="pp-g-mejl">
      <p class="greska" id="pp-g-mejl" hidden>Adresa e-pošte nije ispravna.</p></div>
    <div class="turnstile-mesto" data-turnstile-mesto></div>
    <p class="prijava-prozor-dugmad"><button type="submit" class="dugme dugme-roze">Pošaljite</button> <button type="button" class="dugme dugme-obrub" data-zatvori>Zatvorite</button></p>
    <p class="obrazac-status" role="status" tabindex="-1" hidden></p>
  </form>
</dialog>
"""


# Bezbednosna zaglavlja (Cloudflare Pages/Workers čitaju _headers; za Apache vidi bezbednost_htaccess)
def bilten_forma(pref, naslov_nivo=None):
    """Prijava na mesečni bilten (e-pošta + dugme). Šalje je site.js u CMS (ors-bilten, dvostruka potvrda mejlom);
    bez JavaScript-a ili bez OBRASCI_URL obrazac priprema mejl udruženju. pref razlikuje više obrazaca na istoj stranici."""
    return ('<form class="bilten-prijava" data-bilten action="mailto:udruzenje@ors.rs?subject=Prijava%20na%20bilten" method="post" enctype="text/plain" novalidate' + WEBMCP_BILTEN + '>'
            '<label class="bilten-oznaka" for="{p}-eposta">Vaša e-pošta</label>'
            '<div class="bilten-red"><input class="polje" id="{p}-eposta" name="eposta" type="email" autocomplete="email" inputmode="email" autocapitalize="off" spellcheck="false" maxlength="254" required aria-describedby="{p}-opis">'
            '<button type="submit" class="dugme dugme-roze bilten-dugme"><span class="bilten-dugme-tekst" data-stanje="mirno">Prijavite se</span>'
            '<span class="bilten-dugme-tekst" data-stanje="salje"><span class="ucitavanje ucitavanje-malo" aria-hidden="true"></span>Šaljemo…</span></button></div>'
            '<p class="greska" id="{p}-greska" aria-live="polite"><span data-greska="prazno" hidden>Upišite adresu e-pošte.</span><span data-greska="neispravno" hidden>Upišite ispravnu adresu e-pošte, na primer ime@primer.rs.</span></p>'
            '<p class="bilten-predlog" id="{p}-predlog" hidden><span id="{p}-predlog-tekst"><span>Da li ste mislili</span> <bdi data-predlog-adresa></bdi>?</span> <button type="button" class="bilten-predlog-dugme" aria-describedby="{p}-predlog-tekst" data-predlog-primeni>Ispravite adresu</button></p>'
            '<p class="bilten-opis" id="{p}-opis">Jednom mesečno, bez reklama. Poslaćemo vam mejl za potvrdu, a odjava je jednim klikom u svakom biltenu. <a href="privatnost.html#bilten">Kako čuvamo adresu</a></p>'
            '<div class="bilten-zamka" aria-hidden="true"><label for="{p}-web">Ne popunjavajte</label><input id="{p}-web" name="_web" tabindex="-1" autocomplete="off" toolparamdescription="Spam trap. Always leave empty."></div>'
            '<div class="turnstile-mesto" data-turnstile-mesto></div>'
            # poruke za plutajuće obaveštenje (site.js orsBaner); ovde su da bi ih build preveo na ćirilicu i engleski
            '<p hidden data-bilten-poruka="poslato"><strong>Proverite e-poštu.</strong> Poslali smo vam link za potvrdu. Bilten počinje da stiže tek kada kliknete na njega. Ako mejl ne stigne za nekoliko minuta, pogledajte i folder za neželjenu poštu.</p>'
            '<p hidden data-bilten-poruka="greska"><strong>Prijava nije uspela.</strong> Pokušajte ponovo za nekoliko minuta ili nam pišite na <a href="mailto:udruzenje@ors.rs">udruzenje@ors.rs</a>.</p>'
            '<p hidden data-bilten-poruka="mreza"><strong>Nema veze sa internetom.</strong> Proverite vezu i pokušajte ponovo. Adresa je ostala upisana.</p>'
            '<p hidden data-bilten-poruka="previse"><strong>Trenutno stiže previše prijava.</strong> Pokušajte ponovo za sat vremena ili nam pišite na <a href="mailto:udruzenje@ors.rs">udruzenje@ors.rs</a>.</p>'
            '<p hidden data-bilten-poruka="mejl-nije-poslat"><strong>Mejl za potvrdu nije poslat.</strong> Pokušajte ponovo za nekoliko minuta ili nam pišite na <a href="mailto:udruzenje@ors.rs">udruzenje@ors.rs</a>.</p>'
            '<p hidden data-bilten-poruka="zastita"><strong>Provera zaštite od robota nije uspela.</strong> Sačekajte trenutak i pokušajte ponovo.</p>'
            '<p hidden data-bilten-poruka="mejl">Trebalo bi da se otvori program za e-poštu sa porukom za prijavu. Ako se ne otvori, pišite na <a href="mailto:udruzenje@ors.rs">udruzenje@ors.rs</a>.</p>'
            '</form>').replace("{p}", pref)


BILTEN_PODNOZJE = """<section class="podnozje-bilten" aria-labelledby="bilten-podnozje-naslov">
    <div class="podnozje-bilten-tekst"><h2 id="bilten-podnozje-naslov">Mesečni bilten ORS-a</h2>
      <p>Vesti, događaji i novi materijali sa sajta, jednom mesečno na vašu e-poštu.</p></div>
    %s
  </section>""" % bilten_forma("bp")


def csp():
    """Content-Security-Policy: svaki spoljni izvor je naveden po imenu (bez džokera *.workers.dev ili celog https:).
    Spoljne skripte (Cloudflare analitika, Google Analytics posle pristanka, Turnstile) menjaju se bez najave na istoj
    adresi, pa za njih SRI (integrity) nije moguć: Cloudflare i Google to izričito ne podržavaju. Zato ih štiti
    spisak dozvoljenih adresa ovde. Inline stil ('unsafe-inline' u style-src) ostaje dok se style="" ne prebaci u CSS."""
    import hashlib, base64
    sha = base64.b64encode(hashlib.sha256(TEMA_SKRIPTA.encode("utf-8")).digest()).decode()
    cms = "https://ors-cms.stefanbaleksic.com https://cms.ors.rs"
    ga = "https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com"
    ts = "https://challenges.cloudflare.com"
    slike = " ".join(sorted({SAJT_URL, BILTEN_ADRESA.rstrip("/"), "https://www.ors.rs", "https://ors.rs",
                             "https://presscentar.uns.org.rs", "https://*.googleusercontent.com"}))
    pravila = [
        "default-src 'self'",
        "script-src 'self' 'sha256-%s' https://static.cloudflareinsights.com https://www.googletagmanager.com %s" % (sha, ts),
        "script-src-attr 'none'",
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data: blob: %s %s" % (slike, ga),
        "font-src 'self'",
        "connect-src 'self' https://cloudflareinsights.com https://ors-asistent.ors.workers.dev %s %s" % (cms, ga),
        "frame-src https://www.youtube-nocookie.com %s" % ts,
        "worker-src 'self'", "manifest-src 'self'", "media-src 'self'", "object-src 'none'", "base-uri 'self'",
        "form-action 'self' mailto:", "frame-ancestors 'none'", "upgrade-insecure-requests",
    ]
    if CSP_IZVESTAJI_URL:
        pravila += ["report-uri %s" % CSP_IZVESTAJI_URL, "report-to csp"]
    return "; ".join(pravila)


# Kontakt za prijavu bezbednosnih propusta (RFC 9116); promeniti kad udruženje dobije svoju adresu.
BEZBEDNOST_KONTAKT = "udruzenje@ors.rs"

ZAGLAVLJA = [
    ("Strict-Transport-Security", "max-age=31536000; includeSubDomains"),
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "strict-origin-when-cross-origin"),
    ("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()"),
    ("X-Frame-Options", "DENY"),
    ("Cross-Origin-Opener-Policy", "same-origin"),
    ("X-Permitted-Cross-Domain-Policies", "none"),
] + ([("Reporting-Endpoints", 'csp="%s"' % CSP_IZVESTAJI_URL)] if CSP_IZVESTAJI_URL else [])


def bezbednost_headers():
    z = ZAGLAVLJA + [("Content-Security-Policy", csp())]
    godina = "  Cache-Control: public, max-age=31536000, immutable\n"
    nedelja = "  Cache-Control: public, max-age=604800\n"
    mesec = "  Cache-Control: public, max-age=2592000, stale-while-revalidate=604800\n"   # slike imaju ?v=heš u adresi
    kes = ("\n/static/css/*\n" + godina + "/static/js/*\n" + godina + "/static/fonts/*\n" + godina +
           "/sw.js\n  Cache-Control: no-cache\n/static/img/*\n" + nedelja + "/static/ors-slike/*\n" + mesec +
           "/static/avif/*\n" + godina +   # ime AVIF kopije sadrži heš izvora
           "/static/kalendar/*\n  Cache-Control: public, max-age=86400\n  Content-Type: text/calendar; charset=utf-8\n")
    if not INDEKSIRANJE:   # probna adresa: pretraživači ne pamte nijedan fajl (i PDF-ove), vidi INDEKSIRANJE
        z = z + [("X-Robots-Tag", "noindex")]
    return "/*\n" + "".join("  %s: %s\n" % kv for kv in z) + kes


def bezbednost_htaccess():
    z = ZAGLAVLJA + [("Content-Security-Policy", csp())] + ([] if INDEKSIRANJE else [("X-Robots-Tag", "noindex")])
    return "\n<IfModule mod_headers.c>\n" + "".join('  Header always set %s "%s"\n' % (k, v.replace('"', '\\"')) for k, v in z) + "</IfModule>\n"

def preusmerenja():
    """Apache .htaccess: stare adrese sa ors.rs -> nove stranice (301)."""
    r = ["# Preusmerenja sa starog sajta (napravljeno automatski, ne menjati ručno)", "RewriteEngine On",
         "RewriteRule ^vesti/?$ /arhiva.html [R=301,L]",
         "RewriteRule ^files/?$ /materijali.html [R=301,L]",
         "RewriteRule ^lang/.*$ / [R=301,L]",
         "RewriteRule ^cir(/(.*))?$ /%s$2 [R=301,L]" % PREFIKS["cir"]]
    if not KOMPAKTNO:
        r.append("RewriteRule ^vesti/([0-9]+)(/.*)?$ /vest-$1.html [R=301,L]")
    for k, v in sorted(STARE_KATEGORIJE.items()):
        r.append("RewriteRule ^kategorija/%d(/.*)?$ /tema-%s.html [R=301,L,NC]" % (k, v))
    r.append("RewriteRule ^kategorija/.*$ /arhiva.html [R=301,L]")
    for k, v in STARE_STRANICE.items():
        r.append("RewriteRule ^stranica/%s/?$ /%s [R=301,L,NC]" % (k, v))
    r.append("# Folder storage/ (slike i dokumenti) sa starog servera treba zadržati na istoj adresi.")
    return "\n".join(r) + "\n"


def preusmerenja_cloudflare():
    """Cloudflare (_redirects): iste stare adrese kao u .htaccess, jer Cloudflare ne čita .htaccess."""
    r = ["# Preusmerenja sa starog sajta ors.rs (napravljeno automatski)", "/vesti /arhiva.html 301", "/vesti/ /arhiva.html 301",
         "/files /materijali.html 301", "/files/ /materijali.html 301", "/lang/* / 301",
         # ćirilica je do 8.12.2026 bila u /cir/ (QR kod na plakatu i letku za čekaonice, stari mejlovi biltena)
         "/cir /%s 301" % PREFIKS["cir"], "/cir/ /%s 301" % PREFIKS["cir"], "/cir/* /%s:splat 301" % PREFIKS["cir"]]
    if not KOMPAKTNO:
        r += ["/vesti/:id/* /vest-:id.html 301", "/vesti/:id /vest-:id.html 301"]
    for k, v in sorted(STARE_KATEGORIJE.items()):
        r += ["/kategorija/%d/* /tema-%s.html 301" % (k, v), "/kategorija/%d /tema-%s.html 301" % (k, v)]
    r.append("/kategorija/* /arhiva.html 301")
    for k, v in STARE_STRANICE.items():
        r.append("/stranica/%s /%s 301" % (k, v))
    return "\n".join(r) + "\n"


def _do(sa, na):
    """Relativni link sa početne strane pisma `sa` na početnu stranu pisma `na`."""
    return (koren_za(sa) + PREFIKS[na]) or "./"


HERO_JEZICI = {
    "lat": '<p class="hero-jezici">Sajt je dostupan i na <a href="%s" lang="sr-Cyrl">ћирилици</a> i <a href="%s" lang="en">in English</a>.</p>' % (_do("lat", "cir"), _do("lat", "en")),
    "cir": '<p class="hero-jezici">Сајт је доступан и на <a href="%s" lang="sr-Latn">latinici</a> и <a href="%s" lang="en">in English</a>.</p>' % (_do("cir", "lat"), _do("cir", "en")),
    "en": '<p class="hero-jezici">This site is also available in Serbian, in <a href="%s" lang="sr-Cyrl">Cyrillic</a> and <a href="%s" lang="sr-Latn">Latin</a> script.</p>' % (_do("en", "cir"), _do("en", "lat")),
}


def _tekst(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


_CIR_LAT = dict(zip("абвгдђежзијклљмнњопрстћуфхцчџш", ["a","b","v","g","d","dj","e","z","z","i","j","k","l","lj","m","n","nj","o","p","r","s","t","c","u","f","h","c","c","dz","s"]))


def normalizuj_pretragu(t):
    """Isto kao normalizuj() u site.js: mala slova, ćirilica u latinicu, bez kvačica."""
    t = "".join(_CIR_LAT.get(c, c) for c in t.lower())
    return t.replace("dž", "dz").replace("č", "c").replace("ć", "c").replace("š", "s").replace("ž", "z").replace("đ", "dj")


def reci_za_pretragu(s):
    """Pretraga punog teksta: jedinstvene reči (3+ slova) iz glavnog sadržaja stranice, normalizovane."""
    m = re.search(r'<article\b.*?</article>', s, re.S) or re.search(r'<main id="sadrzaj">(.*?)</main>', s, re.S)
    t = m.group(0) if m else s
    t = re.sub(r'<div class="napomena napomena-staro".*?</div>', " ", t, flags=re.S)
    t = re.sub(r'<p class="clanak-meta.*?</p>', " ", t, flags=re.S)
    t = re.sub(r"<(script|style|nav|aside)\b.*?</\1>", " ", t, flags=re.S)
    reci, vidjeno = [], set()
    for r in re.findall(r"\w{3,}", normalizuj_pretragu(_tekst(t))):
        if r not in vidjeno and not r.isdigit():
            vidjeno.add(r)
            reci.append(r)
    return " ".join(reci)


def stavka_pretrage(s, ime):
    """Jedan red indeksa za pretragu na početnoj: adresa, naslov, opis i podnaslovi stranice."""
    if ime in ("privatnost.html",):
        return None
    m = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    naslov = _tekst(m.group(1)) if m else _tekst(re.search(r"<title>(.*?)</title>", s, re.S).group(1)).replace(" | ORS", "")
    if ime == "index.html":
        return None
    opis = re.search(r'<meta name="description" content="([^"]*)"', s)
    h2 = [_tekst(x) for x in re.findall(r"<h2[^>]*>(.*?)</h2>", s, re.S)[:12]]
    h2 = [x for x in h2 if x not in ("Na ovoj stranici", "Imate pitanje?", "Korisni linkovi", "Pratite nas", "Za pacijente", "Podrška", "Udruženje",
                                     "Vesti i događaji", "Kontakt", "Da li smemo da merimo posete?")]
    d = (html.unescape(opis.group(1)) if opis else "")
    return {"u": ime, "t": naslov, "d": d[:220], "k": " · ".join(h2)[:300]}


MESECI_NOM = ["januar", "februar", "mart", "april", "maj", "jun", "jul", "avgust", "septembar", "oktobar", "novembar", "decembar"]
MESECI_NOM_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def stranica_biltena(arhiva, broj_meseci=12):
    """Mesečni bilten: vesti grupisane po mesecima (poslednjih 12 meseci sa vestima), uz RSS."""
    meseci = []
    for a in arhiva:
        k = a["datum"][:7]
        if not meseci or meseci[-1][0] != k:
            if len(meseci) == broj_meseci:
                break
            meseci.append((k, []))
        meseci[-1][1].append(a)
    _par("Pratite preko RSS-a", "Follow via RSS")
    _par("Bilten na e-poštu", "Newsletter by email")
    _par("Svakog prvog u mesecu šaljemo pregled svih vesti iz prethodnog meseca.", "On the first of every month we send a summary of all the news from the previous month (in Serbian).")
    _par("Svi meseci", "All months")
    _par("Mesečni bilten", "Monthly bulletin")
    sadrzaj, telo = [], ""
    for k, vesti in meseci:
        g, m = int(k[:4]), int(k[5:])
        naslov = "%s %d." % (MESECI_NOM[m - 1].capitalize(), g)
        _par(naslov, "%s %d" % (MESECI_NOM_EN[m - 1], g))
        br = len(vesti)
        _par("%d %s" % (br, "tekst" if br % 10 == 1 and br % 100 != 11 else ("teksta" if br % 10 in (2, 3, 4) and br % 100 not in (12, 13, 14) else "tekstova")),
             "%d %s" % (br, "article" if br == 1 else "articles"))
        sadrzaj.append('<li><a href="#m%s">%s</a></li>' % (k, naslov))
        telo += '<section class="bilten-mesec" aria-labelledby="m%s"><h2 id="m%s">%s</h2><p class="bilten-broj">%d %s</p><ul class="bilten-lista">' % (
            k, k, naslov, br, "tekst" if br % 10 == 1 and br % 100 != 11 else ("teksta" if br % 10 in (2, 3, 4) and br % 100 not in (12, 13, 14) else "tekstova"))
        for a in vesti:
            izvod = html.escape(a.get("izvod", "")[:200].rsplit(" ", 1)[0] + "…" if len(a.get("izvod", "")) > 200 else a.get("izvod", ""), quote=False)
            telo += ('<li data-vest="%d"><a href="%s">%s</a><time datetime="%s">%s</time><p>%s</p></li>'
                     % (a["id"], VEST_LINK[a["id"]], html.escape(a["naslov"], quote=False), a["datum"], lep_datum(a["datum"]), izvod))
        telo += "</ul></section>"
    bocno = ('<aside class="bocno sidebar"><div class="okvir okvir-bilten"><h2>Bilten na e-poštu</h2><p>Svakog prvog u mesecu šaljemo pregled svih vesti iz prethodnog meseca.</p>' + bilten_forma("bs").replace("%", "%%") + '</div>'
             '<div class="okvir"><h2>Na ovoj stranici</h2><ul class="sadrzaj-stranice">%s</ul></div>'
             '<div class="okvir"><h2>Pratite preko RSS-a</h2><p>Novi tekstovi stižu sami u vaš čitač vesti (npr. Feedly, Inoreader ili aplikaciju za podkaste i vesti na telefonu).</p>'
             '<a class="dugme dugme-obrub dugme-mali" href="rss.xml">RSS izvor</a></div>'
             '<div class="okvir"><h2>Sve vesti</h2><p><a href="arhiva.html">Arhiva vesti po godinama i temama</a></p></div></aside>') % "".join(sadrzaj)
    _par("Novi tekstovi stižu sami u vaš čitač vesti (npr. Feedly, Inoreader ili aplikaciju za podkaste i vesti na telefonu).",
         "New articles arrive automatically in your feed reader (e.g. Feedly, Inoreader or a news app on your phone).")
    _par("RSS izvor", "RSS feed")
    _par("Sve vesti", "All news")
    _par('<a href="arhiva.html">Arhiva vesti po godinama i temama</a>', '<a href="arhiva.html">News archive by year and topic</a>')
    _par("Arhiva vesti po godinama i temama", "News archive by year and topic")
    meta = {"naslov": "Mesečni bilten", "meni": "dogadjaji", "mrvice": [("Događaji i vesti", "dogadjaji.html")],
            "opis": "Pregled vesti Udruženja obolelih od reumatskih bolesti Srbije po mesecima, za poslednjih godinu dana. Pratite i preko RSS-a.",
            "uvod": "Sve što je udruženje objavilo, mesec po mesec. Ako ne stignete da pratite sajt, ovde za par minuta vidite šta je novo, a možete i da se prijavite da vam bilten stiže na e-poštu."}
    _par(meta["opis"], "News from the Association of People with Rheumatic Diseases of Serbia, month by month, for the past year. Also available via RSS.")
    _par(meta["uvod"], "Everything the association has published, month by month. If you can't follow the site regularly, see what's new here in a couple of minutes, or subscribe to receive the newsletter by email.")
    return meta, '<div class="wrap sadrzaj-raspored"><div class="tekst bilten">%s</div>%s</div>' % (telo, bocno)


def stranica_novo(arhiva, broj_meseci=12):
    """„Novo na sajtu“: izmene na sajtu (src/podaci/novo-na-sajtu.json, CMS) i nove vesti, po mesecima."""
    izmene = ucitaj("novo-na-sajtu.json")
    po_mesecu = {}
    for x in izmene:
        po_mesecu.setdefault(x["datum"][:7], ([], []))[0].append(x)
        _par(x["naslov"], x.get("naslov_en", ""))
        _par(x.get("opis", ""), x.get("opis_en", ""))
    for a in arhiva:
        po_mesecu.setdefault(a["datum"][:7], ([], []))[1].append(a)
    for t in (("Izmene na sajtu", "Changes to the website"), ("Nove vesti", "New articles"), ("Ceo mesec u biltenu", "The whole month in the bulletin"),
              ("Na ovoj stranici", "On this page"), ("Pratite preko RSS-a", "Follow via RSS"), ("RSS izvor", "RSS feed"),
              ("Novi tekstovi stižu sami u vaš čitač vesti (npr. Feedly, Inoreader ili aplikaciju za podkaste i vesti na telefonu).",
               "New articles arrive automatically in your feed reader (e.g. Feedly, Inoreader or a news app on your phone)."),
              ("Novo na sajtu", "What's new on the website"), ("Pogledajte", "Take a look")):
        _par(*t)
    sadrzaj, telo = [], ""
    for k in sorted(po_mesecu, reverse=True)[:broj_meseci]:
        izm, vesti = po_mesecu[k]
        g, m = int(k[:4]), int(k[5:])
        naslov = "%s %d." % (MESECI_NOM[m - 1].capitalize(), g)
        _par(naslov, "%s %d" % (MESECI_NOM_EN[m - 1], g))
        sadrzaj.append('<li><a href="#n%s">%s</a></li>' % (k, naslov))
        telo += '<section class="bilten-mesec" aria-labelledby="n%s"><h2 id="n%s">%s</h2>' % (k, k, naslov)
        if izm:
            telo += '<h3>Izmene na sajtu</h3><ul class="bilten-lista">'
            for x in izm:
                link = (' <a href="%s">Pogledajte</a>' % x["link"]) if x.get("link") else ""
                telo += '<li><strong>%s</strong><time datetime="%s">%s</time><p>%s</p>%s</li>' % (
                    html.escape(x["naslov"], quote=False), x["datum"], lep_datum(x["datum"]), html.escape(x.get("opis", ""), quote=False), link)
            telo += "</ul>"
        if vesti:
            telo += '<h3>Nove vesti</h3><ul class="bilten-lista">'
            for a in vesti:
                telo += '<li data-vest="%d"><a href="%s">%s</a><time datetime="%s">%s</time></li>' % (
                    a["id"], VEST_LINK[a["id"]], html.escape(a["naslov"], quote=False), a["datum"], lep_datum(a["datum"]))
            telo += '</ul><p><a href="bilten.html#m%s">Ceo mesec u biltenu</a></p>' % k
        telo += "</section>"
    bocno = ('<aside class="bocno sidebar"><div class="okvir"><h2>Na ovoj stranici</h2><ul class="sadrzaj-stranice">%s</ul></div>'
             '<div class="okvir"><h2>Pratite preko RSS-a</h2><p>Novi tekstovi stižu sami u vaš čitač vesti (npr. Feedly, Inoreader ili aplikaciju za podkaste i vesti na telefonu).</p>'
             '<a class="dugme dugme-obrub dugme-mali" href="rss.xml">RSS izvor</a></div></aside>') % "".join(sadrzaj)
    meta = {"naslov": "Novo na sajtu", "meni": "dogadjaji", "mrvice": [("Događaji i vesti", "dogadjaji.html")],
            "opis": "Šta je novo na sajtu Udruženja obolelih od reumatskih bolesti Srbije: nove stranice, mogućnosti i vesti, mesec po mesec.",
            "uvod": "Nove stranice, nove mogućnosti i nove vesti, mesec po mesec."}
    _par(meta["opis"], "What's new on the website of the Association of People with Rheumatic Diseases of Serbia: new pages, features and news, month by month.")
    _par(meta["uvod"], "New pages, new features and new articles, month by month.")
    return meta, '<div class="wrap sadrzaj-raspored"><div class="tekst bilten">%s</div>%s</div>' % (telo, bocno)


# ---------------------------------------------------------------- priče članova
# Priče stižu preko obrasca na price-clanova.html u CMS (Prijave sa sajta, vrsta „Priča za sajt“, samo uz izričitu
# saglasnost). Urednik objavljuje priču u src/podaci/price-clanova.json (CMS: Podrška › Priče članova).
# Priča bez datuma saglasnosti ili označena kao povučena NE izlazi na sajt.
PRICE_POTPIS = ("Imenom i prezimenom", "Samo imenom", "Inicijalima", "Bez imena")
_PRICE_POTPIS_EN = ("With my full name", "First name only", "Initials only", "Without a name")


def _prica_adresa(p):
    s = (p.get("adresa") or p["naslov"]).lower()
    for a, b in (("č", "c"), ("ć", "c"), ("š", "s"), ("ž", "z"), ("đ", "dj")):
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60].strip("-")
    return "prica-%s.html" % (s or "clana")


def ucitaj_price():
    put = os.path.join(SRC, "podaci", "price-clanova.json")
    if not os.path.exists(put):
        return []
    price, adrese = [], set()
    for p in json.load(open(put, encoding="utf-8")):
        if not p.get("naslov") or not p.get("tekst"):
            continue
        if not p.get("saglasnost") or p.get("povucena"):
            print("Priča „%s“ nije objavljena: %s." % (p["naslov"], "saglasnost je povučena" if p.get("povucena") else "nema datuma saglasnosti"))
            continue
        p = dict(p, stranica=_prica_adresa(p))
        if p["stranica"] in adrese:
            raise SystemExit("Dve priče imaju istu adresu (%s): upišite polje „Adresa“ u jednoj od njih." % p["stranica"])
        adrese.add(p["stranica"])
        p.setdefault("datum", p["saglasnost"])
        price.append(p)
    return sorted(price, key=lambda p: p.get("datum", ""), reverse=True)


def _prica_potpis(p):
    delovi = [x for x in (p.get("potpis") or "", p.get("grad") or "") if x.strip()]
    return ", ".join(delovi) if delovi else "Član ORS-a"


def _prica_par(p):
    _par(p["naslov"], p.get("naslov_en", ""))
    _par(p.get("izvod", ""), p.get("izvod_en", ""))
    if p.get("bolest") and p.get("bolest_en"):
        _par(p["bolest"], p["bolest_en"])


def price_lista_html(price):
    """Kartice priča ili, dok priča nema, prazno stanje sa pozivom da član pošalje svoju."""
    if not price:
        for t in (("Prve priče stižu uskoro", "The first stories are coming soon"),
                  ("Članovi udruženja nam upravo šalju svoja iskustva. Vaša priča može da bude među prvima.",
                   "Members of the association are sending us their experiences right now. Your story could be among the first."),
                  ("Pošaljite svoju priču", "Send your story")):
            _par(*t)
        return ('<div class="prazno prazno-okvir price-prazno"><span class="ikonica">%s</span><p class="prazno-naslov">Prve priče stižu uskoro</p>'
                '<p>Članovi udruženja nam upravo šalju svoja iskustva. Vaša priča može da bude među prvima.</p>'
                '<p class="prazno-akcija"><a class="dugme dugme-roze" href="#posaljite">Pošaljite svoju priču</a></p></div>') % OCTICONS["razgovor"]
    out = []
    for p in price:
        _prica_par(p)
        meta = " · ".join(html.escape(x, quote=False) for x in (_prica_potpis(p), p.get("bolest") or "") if x)
        out.append('<li><a class="kartica-veza price-kartica" href="%s"><span class="kartica-veza-naslov">%s</span>'
                   '<span class="kartica-veza-opis">%s</span><span class="price-potpis">%s</span></a></li>'
                   % (p["stranica"], html.escape(p["naslov"], quote=False), html.escape(p.get("izvod", ""), quote=False), meta))
    return '<ul class="kartice-veza price-lista">%s</ul>' % "".join(out)


def price_obrazac():
    """Obrazac za slanje priče. site.js ga šalje u CMS (Prijave sa sajta, vrsta „prica“) uz tekst saglasnosti kako ga je
    osoba videla; bez JavaScript-a ili ako slanje ne uspe, priprema mejl udruženju."""
    opcije = "".join("<option>%s</option>" % o for o in PRICE_POTPIS)
    for sr, en_ in zip(PRICE_POTPIS, _PRICE_POTPIS_EN):
        _par(sr, en_)
    return """<form class="obrazac price-obrazac" id="prica-forma" action="mailto:udruzenje@ors.rs?subject=Pri%C4%8Da%20za%20sajt" method="post" enctype="text/plain" novalidate data-prica toolname="submit_member_story" tooldescription="Send ORS a personal story about living with a rheumatic disease, for possible publication on the website with explicit consent. Only the person themselves may write and submit it.">
  <div class="greske-sazetak" id="pc-greske" tabindex="-1" hidden>
    <h3>Priča još nije spremna za slanje</h3>
    <p>Ispravite sledeća polja:</p>
    <ul></ul>
  </div>
  <fieldset class="price-grupa"><legend>Vaša priča</legend>
  <div class="polje-red"><label for="pc-naslov">Naslov (nije obavezno)</label>
    <input class="polje" id="pc-naslov" name="naslov" maxlength="120" aria-describedby="pc-o-naslov">
    <p class="pomoc" id="pc-o-naslov">Ako ga ne upišete, predložićemo ga mi.</p></div>
  <div class="polje-red"><label for="pc-tekst">Priča <span aria-hidden="true">*</span></label>
    <textarea class="polje" id="pc-tekst" name="prica" rows="12" maxlength="8000" required aria-describedby="pc-o-tekst pc-g-tekst"></textarea>
    <p class="pomoc" id="pc-o-tekst">Pišite kako vam je prirodno. Ne upisujte imena lekara, drugih pacijenata ni članova porodice bez njihove dozvole. Najviše oko 1.200 reči.</p>
    <p class="greska" id="pc-g-tekst" hidden>Napišite svoju priču.</p></div>
  <div class="polje-red"><label for="pc-bolest">Bolest (nije obavezno)</label>
    <input class="polje" id="pc-bolest" name="bolest" aria-describedby="pc-o-bolest">
    <p class="pomoc" id="pc-o-bolest">Objavljuje se uz priču, da je lakše nađu ljudi sa istom dijagnozom.</p></div>
  </fieldset>
  <fieldset class="price-grupa"><legend>Kako da potpišemo priču</legend>
  <div class="polje-red"><label for="pc-potpis">Potpis uz priču</label>
    <select class="polje" id="pc-potpis" name="potpis">{OPCIJE}</select></div>
  <div class="polje-red"><label for="pc-grad">Grad (nije obavezno)</label>
    <input class="polje" id="pc-grad" name="grad" autocomplete="address-level2" aria-describedby="pc-o-grad">
    <p class="pomoc" id="pc-o-grad">Objavljuje se uz potpis, ako ga upišete.</p></div>
  </fieldset>
  <fieldset class="price-grupa"><legend>Kako da vas kontaktiramo</legend>
  <p class="pomoc" id="pc-o-kontakt">Ovo ne objavljujemo. Treba nam da vam pošaljemo priču na proveru pre objave.</p>
  <div class="polje-red"><label for="pc-ime">Ime i prezime <span aria-hidden="true">*</span></label>
    <input class="polje" id="pc-ime" name="ime" autocomplete="name" required aria-describedby="pc-o-kontakt pc-g-ime">
    <p class="greska" id="pc-g-ime" hidden>Upišite ime i prezime.</p></div>
  <div class="polje-dva">
    <div class="polje-red"><label for="pc-mejl">E-pošta</label>
      <input class="polje" id="pc-mejl" name="eposta" type="email" autocomplete="email" aria-describedby="pc-g-kontakt pc-g-mejl">
      <p class="greska" id="pc-g-mejl" hidden>Adresa e-pošte nije ispravna.</p></div>
    <div class="polje-red"><label for="pc-tel">Telefon</label>
      <input class="polje" id="pc-tel" name="telefon" type="tel" autocomplete="tel" inputmode="tel" aria-describedby="pc-g-kontakt"></div>
  </div>
  <p class="greska" id="pc-g-kontakt" hidden>Upišite e-poštu ili telefon, da bismo mogli da vam pošaljemo priču na proveru.</p>
  </fieldset>
  <div class="polje-red polje-potvrda"><input type="checkbox" id="pc-saglasnost" name="saglasnost" required aria-describedby="pc-g-saglasnost">
    <label for="pc-saglasnost">Saglasan sam, odnosno saglasna sam, da ORS objavi ovu priču na svom sajtu, latinicom, ćirilicom i u prevodu na engleski, potpisanu kako sam izabrao ili izabrala, zajedno sa podacima o mom zdravlju koje sam u njoj naveo ili navela. Ako priču skrati ili uredi, ORS će mi pre objave poslati konačnu verziju. Saglasnost mogu da povučem u svakom trenutku porukom na udruzenje@ors.rs, i tada se priča uklanja sa sajta. Imam najmanje 15 godina, ili priču šaljem kao roditelj ili staratelj. Pročitao sam, odnosno pročitala sam <a href="privatnost.html#price">obaveštenje o privatnosti</a>. <span aria-hidden="true">*</span></label>
    <p class="greska" id="pc-g-saglasnost" hidden>Bez vaše saglasnosti ne možemo da objavimo priču.</p></div>
  <div class="polje-red polje-potvrda"><input type="checkbox" id="pc-deljenje" name="deljenje">
    <label for="pc-deljenje">Priča može da se podeli i u mesečnom biltenu i na društvenim mrežama ORS-a (nije obavezno).</label></div>
  <div class="bilten-zamka" aria-hidden="true"><label for="pc-web">Ne popunjavajte</label><input id="pc-web" name="_web" tabindex="-1" autocomplete="off" toolparamdescription="Spam trap. Always leave empty."></div>
  <div class="turnstile-mesto" data-turnstile-mesto></div>
  <p><button type="submit" class="dugme dugme-roze">Pošaljite priču</button></p>
  <div class="obrazac-status" role="status" tabindex="-1" hidden></div>
  <p hidden data-prica-poruka="poslato"><strong>Hvala vam što ste podelili svoju priču.</strong> Pročitaćemo je i javiti vam se pre objave. Ako se predomislite, pišite nam na <a href="mailto:udruzenje@ors.rs">udruzenje@ors.rs</a>.</p>
  <p hidden data-prica-poruka="mejl"><strong>Poruka je pripremljena.</strong> Trebalo bi da se otvori program za e-poštu sa vašom pričom. Ako se ne otvori, kopirajte tekst priče i pošaljite ga na <a href="mailto:udruzenje@ors.rs">udruzenje@ors.rs</a>.</p>
</form>""".replace("{OPCIJE}", opcije)


def stranica_price(p, sve):
    """Posebna stranica za svaku priču, sa linkovima ka drugim pričama i pozivom da i čitalac pošalje svoju."""
    _prica_par(p)
    potpis = html.escape(_prica_potpis(p), quote=False)
    meta_red = '<p class="price-meta"><span class="price-potpis">%s</span>%s<time datetime="%s">%s</time></p>' % (
        potpis, (' <span class="oznaka">%s</span> ' % html.escape(p["bolest"], quote=False)) if p.get("bolest") else " ", p["datum"], lep_datum(p["datum"]))
    druge = [x for x in sve if x is not p][:4]
    for t in (("Još priča", "More stories"), ("Sve priče članova", "All members' stories"), ("Imate svoju priču?", "Have a story of your own?"),
              ("Vaše iskustvo može da pomogne nekome ko je tek dobio dijagnozu.", "Your experience could help someone who has just been diagnosed."),
              ("Pošaljite svoju priču", "Send your story"), ("Član ORS-a", "ORS member")):
        _par(*t)
    lista = ""
    if druge:
        lista = '<h2 class="mt">Još priča</h2><ul class="kartice-veza price-lista">%s</ul>' % "".join(
            '<li><a class="kartica-veza price-kartica" href="%s"><span class="kartica-veza-naslov">%s</span><span class="kartica-veza-opis">%s</span></a></li>'
            % (x["stranica"], html.escape(x["naslov"], quote=False), html.escape(x.get("izvod", ""), quote=False)) for x in druge)
    telo = ('<div class="wrap sadrzaj-raspored"><article class="tekst prica-clana">%s%s%s</article>'
            '<aside class="bocno"><div class="okvir okvir-roze"><h2>Imate svoju priču?</h2><p>Vaše iskustvo može da pomogne nekome ko je tek dobio dijagnozu.</p>'
            '<a class="dugme dugme-roze dugme-mali" href="price-clanova.html#posaljite">Pošaljite svoju priču</a></div>'
            '<div class="okvir"><h2>Sve priče članova</h2><p><a href="price-clanova.html">Sve priče članova</a></p></div></aside></div>') % (
        meta_red, p["tekst"].strip(), lista)
    meta = {"naslov": p["naslov"], "meni": "podrska", "mrvice": [("Podrška", "podrska.html"), ("Priče članova", "price-clanova.html")],
            "opis": (p.get("izvod") or "Priča člana Udruženja obolelih od reumatskih bolesti Srbije.")[:160], "uvod": html.escape(p.get("izvod", ""), quote=False)}
    if p.get("izvod_en"):
        _par(meta["opis"], p["izvod_en"][:160])
    return meta, telo


def napravi_rss(arhiva, pismo="lat", broj=30, en=None):
    """RSS 2.0 izvor sa poslednjih 30 vesti: latinica, ćirilica i engleski (samo prevedene vesti, prevodilac `en`)."""
    from email.utils import format_datetime
    from datetime import datetime, timezone
    pre = PREFIKS[pismo]
    naslov_k = "ORS: vesti udruženja"
    stavke, n_st = "", 0
    for a in arhiva:
        if n_st == broj:
            break
        url = "%s/%s%s" % (SAJT_URL, pre, VEST_LINK[a["id"]])
        dt = datetime.strptime(a["datum"], "%Y-%m-%d").replace(hour=9, tzinfo=timezone.utc)
        n, iz = a["naslov"], a.get("izvod", "")
        if pismo == "cir":
            n, iz = prevedi_html(n), prevedi_html(iz)
        elif pismo == "en":
            if a["id"] not in EN_VESTI:
                continue
            n, ok = en._prevedi(html.escape(n, quote=False), "rss.xml")
            if not ok:
                continue
            n = html.unescape(n)
            iz_en, ok = en._prevedi(html.escape(iz, quote=False), "rss.xml") if iz else ("", True)
            iz = html.unescape(iz_en) if ok else ""
        n_st += 1
        stavke += "<item><title>%s</title><link>%s</link><guid isPermaLink=\"true\">%s</guid><pubDate>%s</pubDate><description>%s</description></item>" % (
            html.escape(n), url, url, format_datetime(dt), html.escape(iz))
    opis = "Vesti Udruženja obolelih od reumatskih bolesti Srbije"
    if pismo == "cir":
        naslov_k, opis = prevedi_html(naslov_k), prevedi_html(opis)
    elif pismo == "en":
        naslov_k, opis = "ORS: association news", "News from the Association of People with Rheumatic Diseases of Serbia"
    x = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
         '<title>%s</title><link>%s/%s</link><description>%s</description><language>%s</language>'
         '<atom:link href="%s/%srss.xml" rel="self" type="application/rss+xml"/>%s</channel></rss>') % (
        html.escape(naslov_k), SAJT_URL, pre, html.escape(opis), {"lat": "sr-Latn", "cir": "sr-Cyrl", "en": "en"}[pismo], SAJT_URL, pre, stavke)
    with open(os.path.join(DIST, PREFIKS[pismo], "rss.xml"), "w", encoding="utf-8") as f:
        f.write(x)


MESECI_KRATKO = ["Jan", "Feb", "Mar", "Apr", "Maj", "Jun", "Jul", "Avg", "Sep", "Okt", "Nov", "Dec"]


def dopuni_godisnje_ics(dogadjaji):
    """Svaki događaj sa tačnim terminom dobija ime .ics fajla (static/kalendar/<ime>.ics): nedeljni ga imaju
    u CMS-u, a godišnji dani (npr. 12. oktobar) i događaji sa datumom dobijaju ga ovde, iz naslova."""
    for d in dogadjaji:
        if (d.get("ics") or {}).get("ime") or not d.get("datum"):
            continue
        naslov = re.sub(r"<[^>]+>", "", d["naslov"])
        ime = re.sub(r"[^a-z0-9]+", "-", prevedi_ascii(naslov.lower())).strip("-")
        if not d.get("svake_godine"):
            ime += "-" + d["datum"][:4]
        d["ics"] = dict(d.get("ics") or {}, ime=ime)


def prevedi_ascii(t):
    for a, b in (("č", "c"), ("ć", "c"), ("š", "s"), ("ž", "z"), ("đ", "dj")):
        t = t.replace(a, b)
    return t


def _ics_red(r):
    """Prelomi red .ics fajla na 75 bajtova (RFC 5545)."""
    b, out = r.encode("utf-8"), []
    while len(b) > 75:
        i = 75 if not out else 74
        while (b[i] & 0xC0) == 0x80:
            i -= 1
        out.append(b[:i].decode("utf-8"))
        b = b[i:]
    out.append(b.decode("utf-8"))
    return "\r\n ".join(out)


ICS_ZAGLAVLJE = ["VERSION:2.0", "PRODID:-//ORS//Kalendar//SR", "CALSCALE:GREGORIAN", "METHOD:PUBLISH"]
ICS_VREMENSKA_ZONA = ["BEGIN:VTIMEZONE", "TZID:Europe/Belgrade",
                      "BEGIN:DAYLIGHT", "TZOFFSETFROM:+0100", "TZOFFSETTO:+0200", "TZNAME:CEST", "DTSTART:19700329T020000",
                      "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU", "END:DAYLIGHT",
                      "BEGIN:STANDARD", "TZOFFSETFROM:+0200", "TZOFFSETTO:+0100", "TZNAME:CET", "DTSTART:19701025T030000",
                      "RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU", "END:STANDARD", "END:VTIMEZONE"]


def _ics_tekst(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", t or ""))).replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").strip()


def kal_termin(d, od=None):
    """Termin događaja za kalendar, ili None ako nema tačan termin (samo godina, dežurstvo bez satnice, prošao).
    Vraća: ime, naslov, mesto, opis, pocetak/kraj (date ili (date, "HHMM")), rrule, podsetnik (ISO trajanje pre početka).
    od = od kog dana tražiti prvi termin (podrazumevano danas)."""
    k = d.get("ics") or {}
    if not k.get("ime"):
        return None
    od = od or date.today()
    naslov = re.sub(r"<[^>]+>", "", k.get("naslov") or d["naslov"]).strip()
    opis = " ".join(x if x.rstrip()[-1:] in ".!?" else x.rstrip() + "." for x in (d.get("kada", ""), k.get("opis") or d.get("opis", "")) if x and x.strip())
    t = {"ime": k["ime"], "naslov": naslov, "mesto": k.get("mesto", ""), "opis": _bez_html(opis)}
    if k.get("dani") and k.get("od"):
        dani = [DANI_ICS.index(x.strip()) for x in k["dani"].split(",") if x.strip() in DANI_ICS]
        dan = min(date.fromordinal(od.toordinal() + (x - od.weekday()) % 7) for x in dani)
        t.update(pocetak=(dan, k["od"]), kraj=(dan, k.get("do") or k["od"]), rrule="FREQ=WEEKLY;BYDAY=%s" % k["dani"], podsetnik="-PT1H")
    elif d.get("datum") and d.get("svake_godine"):
        _, m, dn = (int(x) for x in d["datum"][:10].split("-"))
        god = od.year + (1 if (m, dn) < (od.month, od.day) else 0)
        dan = date(god, m, dn)
        t.update(pocetak=dan, kraj=date.fromordinal(dan.toordinal() + 1), rrule="FREQ=YEARLY", podsetnik="-PT15H")
    elif d.get("datum"):
        dan = date.fromisoformat(d["datum"][:10])
        if dan < date.today():
            return None
        if k.get("od"):
            t.update(pocetak=(dan, k["od"]), kraj=(dan, k.get("do") or k["od"]), podsetnik="-P1D")
        else:
            t.update(pocetak=dan, kraj=date.fromordinal(dan.toordinal() + 1), podsetnik="-PT15H")
    else:
        return None
    return t


def _ics_vreme(t):
    """DTSTART/DTEND (i RRULE) za termin: ceo dan ili sa satnicom u vremenskoj zoni Beograda."""
    out = []
    for oznaka, v in (("DTSTART", t["pocetak"]), ("DTEND", t["kraj"])):
        if isinstance(v, tuple):
            out.append("%s;TZID=Europe/Belgrade:%sT%s00" % (oznaka, v[0].strftime("%Y%m%d"), v[1]))
        else:
            out.append("%s;VALUE=DATE:%s" % (oznaka, v.strftime("%Y%m%d")))
    if t.get("rrule"):
        out.append("RRULE:" + t["rrule"])
    return out


def _ics_dogadjaj(t, stamp, podsetnik=True):
    r = ["BEGIN:VEVENT", "UID:%s@ors.rs" % t["ime"], stamp] + _ics_vreme(t) + ["SUMMARY:%s" % _ics_tekst(t["naslov"])]
    if t["mesto"]:
        r.append("LOCATION:%s" % _ics_tekst(t["mesto"]))
    if t["opis"]:
        r.append("DESCRIPTION:%s" % _ics_tekst(t["opis"]))
    r.append("URL:%s/dogadjaji.html" % SAJT_URL)
    if podsetnik and t.get("podsetnik"):
        r += ["BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:%s" % _ics_tekst(t["naslov"]), "TRIGGER:%s" % t["podsetnik"], "END:VALARM"]
    return r + ["END:VEVENT"]


def _ics_pisi(ime, redovi):
    fasc = os.path.join(DIST, "static", "kalendar")
    os.makedirs(fasc, exist_ok=True)
    with open(os.path.join(fasc, ime), "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(_ics_red(x) for x in redovi) + "\r\n")


def google_kal_link(t):
    """Gotov unos za Google kalendar (korisnik samo klikne Sačuvaj)."""
    from urllib.parse import urlencode
    def f(v):
        return "%sT%s00" % (v[0].strftime("%Y%m%d"), v[1]) if isinstance(v, tuple) else v.strftime("%Y%m%d")
    p = [("action", "TEMPLATE"), ("text", t["naslov"]), ("dates", "%s/%s" % (f(t["pocetak"]), f(t["kraj"])))]
    if isinstance(t["pocetak"], tuple):
        p.append(("ctz", "Europe/Belgrade"))
    p.append(("details", (t["opis"] + "\n\n" if t["opis"] else "") + SAJT_URL + "/dogadjaji.html"))
    if t["mesto"]:
        p.append(("location", t["mesto"]))
    if t.get("rrule"):
        p.append(("recur", "RRULE:" + t["rrule"]))
    return "https://calendar.google.com/calendar/render?" + urlencode(p)


def napravi_kalendar_sve(dogadjaji):
    """static/kalendar/ors.ics: svi događaji u jednom kalendaru za pretplatu (nedeljni, godišnji i oni sa tačnim datumom).
    Bez podsetnika: pretplatnik ne želi obaveštenje pred svaki čas joge; podsetnik ima fajl pojedinačnog događaja."""
    danas = date.today()
    stamp = "DTSTAMP:%sT000000Z" % danas.strftime("%Y%m%d")
    r = ["BEGIN:VCALENDAR"] + ICS_ZAGLAVLJE + ["X-WR-CALNAME:ORS: događaji udruženja", "X-WR-TIMEZONE:Europe/Belgrade",
         "X-WR-CALDESC:Događaji Udruženja obolelih od reumatskih bolesti Srbije", "REFRESH-INTERVAL;VALUE=DURATION:P1D",
         "X-PUBLISHED-TTL:P1D"] + ICS_VREMENSKA_ZONA
    n = 0
    for d in dogadjaji:
        # nedeljni od pre 4 nedelje, godišnji od prošle godine, da kalendar ne bude prazan posle datuma
        t = kal_termin(d, date.fromordinal(danas.toordinal() - (28 if d.get("dani") else 366)))
        if t:
            r += _ics_dogadjaj(t, stamp, podsetnik=False)
            n += 1
    _ics_pisi("ors.ics", r + ["END:VCALENDAR"])
    return n


def napravi_kalendar(dogadjaji):
    """static/kalendar/<ime>.ics za svaki događaj sa tačnim terminom, sa podsetnikom (VALARM)."""
    stamp = "DTSTAMP:%sT000000Z" % date.today().strftime("%Y%m%d")
    for d in dogadjaji:
        t = kal_termin(d)
        if t:
            zona = ICS_VREMENSKA_ZONA if isinstance(t["pocetak"], tuple) else []
            _ics_pisi(t["ime"] + ".ics", ["BEGIN:VCALENDAR"] + ICS_ZAGLAVLJE + zona + _ics_dogadjaj(t, stamp) + ["END:VCALENDAR"])


def _min_css(c):
    c = re.sub(r"/\*.*?\*/", "", c, flags=re.S)
    c = re.sub(r"\s+", " ", c)
    c = re.sub(r"\s*([{};,>])\s*", r"\1", c)
    c = re.sub(r"\s*:\s*(?=[^{}]*;)", ":", c)
    return c.replace(";}", "}").strip()


def _min_js(j):
    """Umanjuje JS: rjsmin ako je instaliran (pip install rjsmin, kao u workflow-ima), inače samo skida prazne redove i // komentare."""
    try:
        import rjsmin
        return rjsmin.jsmin(j)
    except ImportError:
        pass
    out = []
    for r in j.split("\n"):
        t = r.strip()
        if not t or t.startswith("//"):
            continue
        out.append(t)
    return "\n".join(out)


def napravi_sw(strane):
    """Service worker za rad bez interneta: unapred čuva stranice o bolestima i lekovima, ostalo čuva dok ih posetilac otvara."""
    import hashlib
    unapred = ["./", "offline.html", "static/css/style.css?v=" + VERZIJA["css"], "static/js/site.js?v=" + VERZIJA["js"],
               "static/img/favicon.svg", "static/img/icon-192.png"]
    stranice = [i for i, m, _ in strane if i.startswith(("bolest-", "lek-", "dijagnoza-")) or i in (
        "bolesti.html", "lekovi.html", "cesta-pitanja.html", "recnik.html", "nova-dijagnoza.html", "priprema-za-pregled.html", "dnevnik-simptoma.html", "kontakt.html")]
    unapred += stranice
    if CSS_STRANICE:   # stilovi stranica koje rade bez interneta (css_po_stranicama)
        unapred.append("static/css/osnova.css?v=" + VERZIJA["osnova"])
        unapred += sorted({"static/css/" + CSS_STRANICE[i] for i in ["index.html", "offline.html"] + stranice if i in CSS_STRANICE})
    verzija = hashlib.sha1(("|".join(unapred) + VERZIJA["css"] + VERZIJA["js"] + date.today().isoformat()).encode()).hexdigest()[:10]
    sw = """// Napravljeno automatski (build.py). Rad bez interneta za sajt ORS.
const KES = 'ors-%(v)s';
const UNAPRED = %(lista)s;
self.addEventListener('install', e => {
  e.waitUntil(caches.open(KES).then(c => c.addAll(UNAPRED)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('ors-') && x !== KES).map(x => caches.delete(x))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== self.location.origin) return;
  if (r.mode === 'navigate') {
    // stranice: prvo mreža (da tekst bude svež), pa sačuvana kopija, pa stranica „Niste povezani“
    e.respondWith(fetch(r).then(o => { const k = o.clone(); if (o.ok) caches.open(KES).then(c => c.put(r, k)); return o; })
      .catch(() => caches.match(r).then(m => m || caches.match('offline.html'))));
    return;
  }
  // CSS, JS i slike: prvo sačuvana kopija
  e.respondWith(caches.match(r).then(m => m || fetch(r).then(o => {
    if (o.ok && /\\/static\\//.test(r.url)) { const k = o.clone(); caches.open(KES).then(c => c.put(r, k)); }
    return o;
  })));
});
""" % {"v": verzija, "lista": json.dumps(unapred)}
    with open(os.path.join(DIST, "sw.js"), "w", encoding="utf-8") as f:
        f.write(sw)


def _tokeni_van_css():
    """Tokeni koje koriste HTML i JS (inline style, SVG), da ih čišćenje ne izbaci."""
    nadjeni = set()
    izvori = [os.path.join(KOREN, f) for f in ("build.py", "blokovi.py", "ilustracije.py")]
    for d in (os.path.join(KOREN, "src"), os.path.join(STATIC, "js")):
        for kor, _, fajlovi in os.walk(d):
            izvori += [os.path.join(kor, f) for f in fajlovi if f.endswith((".html", ".json", ".js", ".txt"))]
    for put in izvori:
        if os.path.exists(put):
            nadjeni.update(re.findall(r"var\(\s*(--[\w-]+)", open(put, encoding="utf-8").read()))
    return nadjeni


def _bez_nekoriscenih_tokena(css):
    """Primer primitives definiše stotine tokena. Ostaju samo oni koje neko pravilo, drugi korišćeni token ili HTML/JS stvarno koristi."""
    deklaracija = re.compile(r"(?<![\w-])(--[\w-]+)\s*:([^;{}]*)(;|(?=}))")
    vrednosti = {}
    for m in deklaracija.finditer(css):
        vrednosti.setdefault(m.group(1), []).append(m.group(2))
    van_tokena = deklaracija.sub("", css)
    potrebni = set(re.findall(r"var\(\s*(--[\w-]+)", van_tokena)) | _tokeni_van_css()
    novi = set(potrebni)
    while novi:
        dalje = set()
        for t in novi:
            for v in vrednosti.get(t, []):
                dalje.update(re.findall(r"var\(\s*(--[\w-]+)", v))
        novi = dalje - potrebni
        potrebni |= novi
    css = deklaracija.sub(lambda m: m.group(0) if m.group(1) in potrebni else "", css)
    return re.sub(r"[^{}]+\{\s*\}", "", css)  # prazni blokovi


def spoji_css(put):
    """Vrati CSS fajla sa razrešenim @import "..." redovima (redosled iz static/css/main.css)."""
    css = open(put, encoding="utf-8").read()
    return re.sub(r'@import\s+"([^"]+)";', lambda m: spoji_css(os.path.join(os.path.dirname(put), m.group(1))), css)


PODELA_CSS = PODELA          # iz css_po_stranici.py
CSS_DELOVI = {}
CSS_STRANICE = {}            # putanja stranice u dist (npr. "lat/index.html") -> "s-<heš>.css"


def css_po_stranicama():
    """Svaka stranica umesto style.css dobija osnova.css + s-<heš>.css sa pravilima koja na njoj mogu da pogode
    (vidi css_po_stranici.py). ORS_CEO_CSS=1 isključuje (sve stranice ostaju na style.css)."""
    if os.environ.get("ORS_CEO_CSS") == "1":
        return
    bezbedne = {"js"} | reci_iz_skripte(TEMA_SKRIPTA)
    for put in (os.path.join(STATIC, "js", "site.js"), os.path.join(STATIC, "js", "cms-pregled.js")):
        bezbedne |= reci_iz_skripte(open(put, encoding="utf-8").read())
    for koren, dirs, fajlovi in os.walk(DIST):
        if os.path.relpath(koren, DIST).split(os.sep)[0] == "static":
            dirs[:] = []
            continue
        for ime in fajlovi:
            if ime.endswith(".json"):   # skripte iz JSON-a (pretraga…) ubacuju HTML sa klasama
                bezbedne |= klase_iz_teksta(open(os.path.join(koren, ime), encoding="utf-8", errors="ignore").read())
    p = CssPoStranici(CSS_DELOVI["ostatak"], bezbedne)
    stari = re.compile(r'<link rel="stylesheet" href="((?:\.\./)*)static/css/style\.css\?v=%s">' % VERZIJA["css"])
    for koren, dirs, fajlovi in os.walk(DIST):
        if os.path.relpath(koren, DIST).split(os.sep)[0] == "static":
            dirs[:] = []
            continue
        for ime in fajlovi:
            if not ime.endswith(".html"):
                continue
            put = os.path.join(koren, ime)
            with open(put, encoding="utf-8") as f:
                s = f.read()
            m = stari.search(s)
            if not m or "cms-pregled.js" in s:   # CMS pregled dobija sadržaj tek u pregledaču: ceo style.css
                continue
            fajl = p.za_stranicu(s)
            rel = os.path.relpath(put, DIST).replace(os.sep, "/")
            CSS_STRANICE[rel] = fajl
            novo = ('<link rel="stylesheet" href="%sstatic/css/osnova.css?v=%s">\n<link rel="stylesheet" href="%sstatic/css/%s">'
                    % (m.group(1), VERZIJA["osnova"], m.group(1), fajl))
            with open(put, "w", encoding="utf-8") as f:
                f.write(s[:m.start()] + novo + s[m.end():])
    p.zapisi(os.path.join(DIST, "static", "css"))
    ukupno = len(CSS_DELOVI["osnova"]) + len(CSS_DELOVI["ostatak"])
    vel = sorted(len(c) for c in p.fajlovi.values())
    print("CSS po stranici: %d stranica, %d različitih fajlova, ostatak %d–%d KB umesto %d KB (osnova %d KB)" % (
        len(CSS_STRANICE), len(p.fajlovi), vel[0] // 1024, vel[-1] // 1024, len(CSS_DELOVI["ostatak"]) // 1024, len(CSS_DELOVI["osnova"]) // 1024)
          if vel else "CSS po stranici: nijedna stranica (ceo style.css, %d KB)" % (ukupno // 1024))


def pripremi_statiku():
    """Spaja sve CSS fajlove iz static/css/main.css u jedan umanjen style.css, umanjuje site.js i računa verzije za keš."""
    import hashlib
    css_d = os.path.join(DIST, "static", "css")
    # oznaka posle layout-a deli style.css na osnovu (ista za sve stranice) i ostatak koji se filtrira po stranici
    # (css_po_stranici.py, poziva se iz css_po_stranicama() kad su sve stranice napisane)
    glavni = os.path.join(STATIC, "css", "main.css")
    izvor = open(glavni, encoding="utf-8").read()
    posle = '@import "layout/layout.css";'
    if izvor.count(posle) != 1:
        raise SystemExit("main.css: ne nalazim tačno jedan red " + posle)
    izvor = izvor.replace(posle, posle + "\n" + PODELA_CSS)
    spojeno = re.sub(r'@import\s+"([^"]+)";', lambda m: spoji_css(os.path.join(os.path.dirname(glavni), m.group(1))), izvor)
    css_p = _min_css(_bez_nekoriscenih_tokena(spojeno))
    if css_p.count(PODELA_CSS) != 1:
        raise SystemExit("CSS podela: oznaka %s se izgubila pri umanjivanju" % PODELA_CSS)
    css = css_p.replace(PODELA_CSS, "")
    CSS_DELOVI["osnova"], CSS_DELOVI["ostatak"] = css_p.split(PODELA_CSS)
    # izvorni delovi su spojeni u style.css, pa ne idu na server
    shutil.rmtree(css_d, ignore_errors=True)
    os.makedirs(css_d)
    with open(os.path.join(css_d, "style.css"), "w", encoding="utf-8") as f:
        f.write(css)
    js_p = os.path.join(DIST, "static", "js", "site.js")
    js = _min_js(open(js_p, encoding="utf-8").read())
    with open(js_p, "w", encoding="utf-8") as f:
        f.write(js)
    VERZIJA["css"] = hashlib.sha1(css.encode()).hexdigest()[:8]
    VERZIJA["osnova"] = hashlib.sha1(CSS_DELOVI["osnova"].encode()).hexdigest()[:8]
    with open(os.path.join(css_d, "osnova.css"), "w", encoding="utf-8") as f:
        f.write(CSS_DELOVI["osnova"])
    VERZIJA["js"] = hashlib.sha1(js.encode()).hexdigest()[:8]


def napravi():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    for pre in PREFIKS.values():
        if pre:
            os.makedirs(os.path.join(DIST, pre))
    shutil.copytree(STATIC, os.path.join(DIST, "static"), ignore=shutil.ignore_patterns("ocr-zamene"))
    ctx = {"vesti": ucitaj("vesti.json"), "dogadjaji": ucitaj("dogadjaji.json"), "bolesti": ucitaj("bolesti.json"),
           "arhiva": ucitaj_clanke(), "fajlovi": ucitaj("fajlovi.json"), "lekovi": ucitaj("lekovi.json"),
           "price": ucitaj_price()}
    pripremi_statiku()
    arhiva = ctx["arhiva"]
    arhiva.sort(key=lambda a: (a["datum"], a["id"]), reverse=True)
    dodaj_teme_bolesti(arhiva)
    dodaj_teme_po_naslovu(arhiva)
    dopuni_godisnje_ics(ctx["dogadjaji"])
    LD_STRANE["dogadjaji.html"] = dogadjaji_ld(ctx["dogadjaji"])
    _ev = os.path.join(SRC, "prevodi", "en-vesti.json")
    EN_VESTI.update(json.load(open(_ev, encoding="utf-8")) if os.path.exists(_ev) else [])
    ARHIVA[:] = arhiva
    ctx["vesti"] = istaknuti_clanci(arhiva) + ctx["vesti"]
    for _t, (_n, _ne, _r) in TEME_BOLESTI.items():
        _par(_n, _ne)
        _par(TEME[_t][1], "News, lectures and articles about %s." % _ne.lower())
    _par("Po bolesti", "By disease")
    _par("Ukratko", "In short")
    _par("Čitaj naglas", "Read aloud")
    _par("Zaustavi čitanje", "Stop reading")
    _par("Udruženje obolelih od reumatskih bolesti Srbije (ORS)", "Association of People with Rheumatic Diseases of Serbia (ORS)")
    _par(SAMO_SRPSKI, _SAMO_SRPSKI_EN)
    for a in arhiva:
        VEST_LINK[a["id"]] = ("arhiva-%s.html#v%d" % (a["datum"][:4], a["id"])) if KOMPAKTNO else ("vest-%d.html" % a["id"])
    strane = []
    # obične stranice: ručno pisan HTML (src/stranice/*.html) ili blokovi iz CMS-a (src/podaci/stranice/*.json)
    blok_dir = os.path.join(SRC, "podaci", "stranice")
    iz_blokova = {f[:-5] + ".html" for f in os.listdir(blok_dir) if f.endswith(".json")} if os.path.isdir(blok_dir) else set()
    html_strane = {f for f in os.listdir(os.path.join(SRC, "stranice")) if f.endswith(".html")}
    if iz_blokova & html_strane:
        raise SystemExit("Stranica postoji i kao HTML i kao blokovi: " + ", ".join(sorted(iz_blokova & html_strane)))
    for ime in sorted(iz_blokova | html_strane):
        if ime in iz_blokova:
            meta, telo = stranica_iz_blokova(json.load(open(os.path.join(blok_dir, ime[:-5] + ".json"), encoding="utf-8")))
            strane.append((ime, meta, zameni_oznake(telo, ctx)))
            continue
        with open(os.path.join(SRC, "stranice", ime), encoding="utf-8") as f:
            s = f.read()
        m = META_RE.match(s)
        if not m:
            raise SystemExit("Nedostaje <!--meta {...} --> na početku fajla " + ime)
        strane.append((ime, json.loads(m.group(1)), zameni_oznake(s[m.end():], ctx)))
    TEKSTOVI_BOLESTI.update(ucitaj_tekstove_bolesti())
    for l in ctx["lekovi"]:
        meta, telo = stranica_leka(l, ctx["lekovi"])
        strane.append(("lek-%s.html" % l["slug"], meta, telo))
    for ime_p in ("pitanja.json", "prava.json"):
        d = ucitaj(ime_p)
        meta, telo = stranica_iz_podataka(d)
        strane.append((d["slug"] + ".html", meta, telo))
    rec = ucitaj("recnik.json")
    pripremi_recnik(rec)
    meta, telo = stranica_recnika(rec)
    strane.append(("recnik.html", meta, telo))
    dijagnoze = ucitaj_dijagnoze()
    for b in dijagnoze:
        meta, telo = stranica_dijagnoze(b, dijagnoze)
        strane.append(("dijagnoza-%s.html" % b["slug"], meta, telo))
    for b in ctx["bolesti"]:
        meta, telo = stranica_bolesti(b)
        strane.append(("bolest-%s.html" % b["slug"], meta, telo))
    meta, telo = stranica_biltena(arhiva)
    strane.append(("bilten.html", meta, telo))
    meta, telo = stranica_novo(arhiva)
    strane.append(("novo-na-sajtu.html", meta, telo))
    for p in ctx["price"]:
        meta, telo = stranica_price(p, ctx["price"])
        strane.append((p["stranica"], meta, telo))
    if KOMPAKTNO:
        for g in sorted({a["datum"][:4] for a in arhiva}, reverse=True):
            meta, telo = stranica_godine(g, [a for a in arhiva if a["datum"][:4] == g])
            strane.append(("arhiva-%s.html" % g, meta, telo))
    else:
        for i, a in enumerate(arhiva):
            meta, telo = stranica_clanka(a, arhiva, i)
            strane.append(("vest-%d.html" % a["id"], meta, telo))
    if not KOMPAKTNO:
        strane.extend(stranice_cms_pregleda(arhiva, ctx))
        strane.append(stranica_za_mreze(arhiva))
    for t in TEME:
        if any(t in a["teme"] for a in arhiva):
            meta, telo = stranica_teme(t, arhiva)
            strane.append(("tema-%s.html" % t, meta, telo))
    strane.extend(stranice_galerije())
    en = PrevodilacEn(os.path.join(SRC, "prevodi", "en.json"), os.path.join(SRC, "prevodi", "en-nedostaje.json"))
    _par(MED_NAPOMENA, MED_NAPOMENA_EN)
    meni_html(""), mreze_html(), deli_html("vest-0.html"), deli_html("vodic-0.html"), predlozi_pretrage()  # registruju engleske parove pre učitavanja rečnika
    _par(IKONA_PRISTUPACNOST + "<span>Prikaz i pristupačnost</span>", IKONA_PRISTUPACNOST + "<span>Display and accessibility</span>")
    for p_ in PREFIKS:
        jezik_meni(p_, {q: PREFIKS[q] for q in PREFIKS})
    for sr, en_ in EN_PAROVI:  # prevodi koji stoje uz srpski tekst (bolesti)
        ks, vs = kljuc(sr)
        ke, ve = kljuc(en_)
        en.recnik[ks] = ke if vs == ve else re.sub(r"\s+", " ", en_).strip()
        if vs != ve and vs and re.search(r"<[^>]+=", sr):
            print("Upozorenje: različiti brojevi/atributi u prevodu:", sr[:60])
    nepotpune = 0
    en_potpune = set()
    indeks_pretrage = {"lat": [], "cir": [], "en": []}
    tekst_pretrage = {"lat": {}, "cir": {}, "en": {}}
    naslovi_jezik = {"lat": {}, "cir": {}, "en": {}}   # naslov -> stranice (za razlikovanje istih naslova)
    opisi_jezik = {"lat": {}, "cir": {}, "en": {}}     # opis -> stranice (isto za opise)
    for ime, meta, telo in strane:
        fali = False
        if not meta.get("og_slika") and not meta.get("noindex") and not meta.get("greska") and ime != "index.html":
            og = og_iz_tela(ime, telo)
            if og:
                meta["og_slika"] = og
        # noindex stranice postoje samo na glavnom pismu (u korenu), osim ako imaju "sva_pisma" (npr. potvrda i odjava biltena: link iz mejla vodi na pismo prijave)
        for pismo in ((GLAVNO,) if meta.get("noindex") and not meta.get("sva_pisma") else ("en", "lat", "cir")):
            root = koren_za(pismo)
            s = stranica_html(meta, telo, ime, pismo).replace("{{ROOT}}", root)
            if pismo == "cir":
                s = ld_na_cirilici(prevedi_html(s))
            if pismo == "en":
                s = en_bez_neprevedenih(s)
                s, fali = en.stranica(s, ime)
                if fali:
                    nepotpune += 1
                    if 'name="robots"' not in s:
                        s = s.replace('<meta name="viewport"', '<meta name="robots" content="noindex">\n<meta name="viewport"', 1)
                    s = s.replace('<main id="sadrzaj">', '<main id="sadrzaj">\n<div class="prevod-napomena" data-notr><div class="wrap">This page is not fully translated yet. Untranslated parts are shown in Serbian.</div></div>', 1)
            if pismo == "en" and not fali:
                en_potpune.add(ime)
            if ime not in en_potpune:  # Google ne treba da dobije link ka neprevedenoj (noindex) engleskoj verziji
                s = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">\n', "", s)
            s = s.replace("<!--HERO-JEZICI-->", HERO_JEZICI[pismo])
            s = deli_popuni(s, ime, pismo)
            s = poveži_recnik(s, pismo, ime)
            s = lokalni_storage(s, root, pismo)
            if meta.get("noindex") and not meta.get("sva_pisma"):  # samo glavno pismo: izbor pisma/jezika vodi na početnu tog pisma
                for p_ in PREFIKS:
                    if PREFIKS[p_] and p_ != pismo:
                        s = s.replace('href="%s%s"' % (PREFIKS[p_], ime), 'href="%s"' % PREFIKS[p_])
                s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n', "", s)   # nema drugih verzija
            s = seo_dorada(s, ime, pismo)
            if ime != "404.html" and not meta.get("noindex") and not meta.get("greska") and not (pismo == "en" and fali):
                m_ = re.search(r"<title>(.*?)</title>", s)
                naslovi_jezik[pismo].setdefault(m_.group(1), []).append(ime)
                m_ = re.search(r'<meta name="description" content="([^"]*)"', s)
                opisi_jezik[pismo].setdefault(m_.group(1) if m_ else "", []).append(ime)
            if ime not in ("404.html", "pretraga.html") and not meta.get("noindex") and not meta.get("greska") and not (pismo == "en" and fali):
                indeks_pretrage[pismo].append(stavka_pretrage(s, ime))
                if ime not in ("privatnost.html", "index.html"):
                    tekst_pretrage[pismo][ime] = reci_za_pretragu(s)
            s = prvi_ekran(dodaj_image_reveal(verzija_slika(uz_avif(odgovorne_svuda(pristupacnost_dorada(bez_mrtvih_linkova(s), pismo))))))
            cilj = os.path.join(DIST, PREFIKS[pismo], ime)
            with open(cilj, "w", encoding="utf-8") as f:
                f.write(s)
    razlikuj_naslove(naslovi_jezik)
    razlikuj_opise(opisi_jezik)
    avif_novih, avif_ukupno = napravi_avif()
    # sitemap i robots
    danas = date.today().isoformat()
    izmene = git_izmene()
    def adresa(p, i):
        return "%s/%s%s" % (SAJT_URL, p, "" if i == "index.html" else i)
    urls = ""
    for i, m, _ in strane:
        if i == "404.html" or i in BEZ_INDEKSA or m.get("noindex") or m.get("greska"):
            continue
        verzije = [("sr-Cyrl", PREFIKS["cir"]), ("sr-Latn", PREFIKS["lat"])] + ([("en", PREFIKS["en"])] if i in en_potpune else [])
        alt = "".join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (h, adresa(p, i)) for h, p in verzije)
        alt += '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % adresa(PREFIKS[GLAVNO], i)
        izmena = poslednja_izmena(i, m, izmene)
        for _, p in verzije:
            urls += "<url><loc>%s</loc>%s%s</url>" % (adresa(p, i), ("<lastmod>%s</lastmod>" % izmena) if izmena else "", alt)
    with open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                'xmlns:xhtml="http://www.w3.org/1999/xhtml">%s</urlset>' % urls)
    with open(os.path.join(DIST, ".htaccess"), "w", encoding="utf-8") as f:
        f.write(preusmerenja() + bezbednost_htaccess())
    with open(os.path.join(DIST, "_redirects"), "w", encoding="utf-8") as f:
        f.write(preusmerenja_cloudflare())
    with open(os.path.join(DIST, "_headers"), "w", encoding="utf-8") as f:
        f.write(bezbednost_headers())
    for pismo, stavke in indeks_pretrage.items():
        with open(os.path.join(DIST, PREFIKS[pismo], "pretraga.json"), "w", encoding="utf-8") as f:
            json.dump([x for x in stavke if x], f, ensure_ascii=False, separators=(",", ":"))
    for pismo, mapa in RECNIK_KRATKO.items():
        with open(os.path.join(DIST, PREFIKS[pismo], "recnik-kratko.json"), "w", encoding="utf-8") as f:
            json.dump(mapa, f, ensure_ascii=False, separators=(",", ":"))
    for pismo, mapa in tekst_pretrage.items():
        with open(os.path.join(DIST, PREFIKS[pismo], "pretraga-tekst.json"), "w", encoding="utf-8") as f:
            json.dump(mapa, f, ensure_ascii=False, separators=(",", ":"))
    napravi_kalendar(ctx["dogadjaji"])
    napravi_kalendar_sve(ctx["dogadjaji"])
    napravi_rss(ARHIVA, "lat")
    napravi_rss(ARHIVA, "cir")
    napravi_rss(ARHIVA, "en", en=en)
    with open(os.path.join(DIST, "manifest.webmanifest"), "w", encoding="utf-8") as f:
        g = u_cirilicu if GLAVNO == "cir" else (lambda t: t)   # aplikacija se otvara na glavnom pismu (koren sajta)
        json.dump({"name": g("ORS — Udruženje obolelih od reumatskih bolesti Srbije"), "short_name": "ORS", "lang": LANG[GLAVNO], "id": "/",
                   "description": g("Podrška, informacije o reumatskim bolestima i lekovima, helperi i brošure koje rade i bez interneta."),
                   "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#FFFFFF", "theme_color": "#B8188A",
                   "categories": ["health", "medical"],
                   "shortcuts": [{"name": g("Pozovite helpera"), "url": "kontakt.html#podruznice"},
                                 {"name": g("Reumatske bolesti"), "url": "bolesti.html"},
                                 {"name": g("Sačuvane brošure"), "url": "offline.html"},
                                 {"name": g("Pretraga"), "url": "pretraga.html"}],
                   "icons": [{"src": "static/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
                             {"src": "static/img/icon-512.png", "sizes": "512x512", "type": "image/png"},
                             {"src": "static/img/icon-512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
                  f, ensure_ascii=False)
    napravi_biltene(arhiva)
    napravi_mesecne_biltene(arhiva)
    with open(os.path.join(DIST, "robots.txt"), "w") as f:
        # Botovi koji kopiraju sadržaj za trening AI modela su isključeni; pretraga i običan pristup su dozvoljeni.
        # PerplexityBot nije na spisku (8.12.2026): to je pretraga sa navođenjem izvora, ne trening, a ORS želi da bude izvor.
        # Agenti koje pokreće čovek (ChatGPT-User, Claude-User, Perplexity-User) i botovi za pretragu (OAI-SearchBot,
        # Claude-SearchBot) nisu blokirani.
        ai = ["GPTBot", "ClaudeBot", "anthropic-ai", "CCBot", "Google-Extended", "Bytespider", "Applebot-Extended", "Meta-ExternalAgent", "cohere-ai", "Omgilibot", "Diffbot"]
        f.write("".join("User-agent: %s\nDisallow: /\n\n" % b for b in ai))
        # Dok je INDEKSIRANJE isključeno, botovi smeju da čitaju stranice (da bi videli noindex), ali ih ne pamte.
        # Content-Signal (contentsignals.org): pretraga i odgovori AI asistenata sa linkom da, trening modela ne.
        f.write("User-agent: *\nContent-Signal: search=yes, ai-input=yes, ai-train=no\nAllow: /\nDisallow: /bilten/\nSitemap: %s/sitemap.xml\n" % SAJT_URL)
    napravi_llms_txt()
    os.makedirs(os.path.join(DIST, ".well-known"), exist_ok=True)
    istek = (date.today() + timedelta(days=365)).strftime("%Y-%m-%dT00:00:00.000Z")
    with open(os.path.join(DIST, ".well-known", "security.txt"), "w") as f:
        f.write("Contact: mailto:%s\nExpires: %s\nPreferred-Languages: sr, en\nCanonical: %s/.well-known/security.txt\n" % (BEZBEDNOST_KONTAKT, istek, SAJT_URL))
    napravi_og_slike()
    mreze_novih = napravi_slike_za_mreze(ARHIVA)
    css_po_stranicama()   # posle svih HTML fajlova (i biltena), pre service worker-a koji ih unapred čuva
    napravi_sw(strane)
    en.sacuvaj_nedostaje()
    print("Slike za mreže: %d vesti od %d. (%d novih)" % (len(_vesti_za_mreze(ARHIVA)), MREZE_OD_GODINE, mreze_novih))
    if avif_ukupno:
        print("AVIF: %d fotografija (%d novih)" % (avif_ukupno, avif_novih))
    print("Napravljeno %d stranica (latinica, ćirilica, engleski) u %s. Slike: %s" % (len(strane), DIST, "lokalne" if LOKALNE_SLIKE else "sa ors.rs"))
    print("Engleski: %d stranica nije potpuno prevedeno, %d segmenata čeka prevod (src/prevodi/en-nedostaje.json)" % (nepotpune, len(en.nedostaje)))


if __name__ == "__main__":
    napravi()
