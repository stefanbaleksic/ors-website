"""Plakat (A3) i letak (A5, dve strane) za čekaonice, sa QR kodom ka sajtu ORS. Latinica i ćirilica.

Pokretanje (iz korena repozitorijuma):
    pip install segno
    python3 alati/stampa/cekaonica.py [izlazni-folder]

Pravi HTML za svaku verziju i pretvara ga u PDF za štampu preko Chromium-a (Playwright, alati/stampa/pdf.js).
PDF ima 3 mm „bleed“ sa svake strane (pozadina ide do ivice), sav tekst je bar 12 mm od linije sečenja.
Fontovi su Manrope (naslovi) i Golos Text (tekst) iz static/fonts, ugrađuju se u PDF.
"""
import html, os, subprocess, sys

import segno

KOREN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, KOREN)
import build          # noqa: E402  (u_cirilicu, ZNAK)
from octicons import OCTICONS   # noqa: E402

IZLAZ = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(KOREN, "alati", "stampa", "izlaz"))
FONTOVI = os.path.join(KOREN, "static", "fonts")
BLEED = 3   # mm

TELEFON = "060 33 44 692"
MEJL = "udruzenje@ors.rs"
SAJT = {"lat": ("https://www.ors.rs/lat/", "www.ors.rs/lat"), "cir": ("https://www.ors.rs/", "www.ors.rs")}   # ćirilica je u korenu sajta
PUN_NAZIV = "Udruženje obolelih od reumatskih bolesti Srbije"


def qr_svg(url, boja="#3B1832"):
    """QR kao jedan <path> (bez okvira; mirnu zonu daje beli okvir oko njega u CSS-u)."""
    q = segno.make(url, error="q")
    n = q.symbol_size(border=0)[0]
    d = []
    for y, red in enumerate(q.matrix):
        x = 0
        while x < n:
            if red[x]:
                p = x
                while x < n and red[x]:
                    x += 1
                d.append("M%d %dh%dv1h-%dz" % (p, y, x - p, x - p))
            else:
                x += 1
    return ('<svg class="qr" viewBox="0 0 %d %d" shape-rendering="crispEdges" role="img" aria-label="QR kod: %s">'
            '<path fill="%s" d="%s"/></svg>') % (n, n, url, boja, "".join(d))


def znak():
    # isti znak kao u zaglavlju sajta, beli prsten umesto var(--bg-color-default)
    return build.ZNAK.replace('style="fill:var(--bg-color-default)"', 'fill="#fff"')


def logo(t):
    return ('<div class="logo">%s<div><span class="ime">OR<span class="s">S</span></span>'
            '<span class="pun">%s</span></div></div>') % (znak(), t(PUN_NAZIV))


def ikona(ime):
    return '<span class="ikona">%s</span>' % OCTICONS[ime]


def stavke(t, kljucevi):
    S = {
        "knjiga": ("Saznajte o bolesti", "Razumljivo o reumatskim bolestima, simptomima i lečenju, uz brošure za preuzimanje."),
        "razgovor": ("Razgovarajte sa helperom", "Helperi i sami žive sa reumatskom bolešću. Saslušaće vas i uputiti na prava mesta."),
        "srce": ("Postanite član", "Za 1000 dinara godišnje: predavanja, vežbe i popusti kod partnera."),
        "kalendar": ("Dnevnik simptoma", "Svaki dan upišite bol, ukočenost, umor i lekove, pa dnevnik ponesite lekaru."),
        "info": ("Priprema za pregled", "Lista simptoma, lekova i pitanja, da na kratkom pregledu ništa ne zaboravite."),
        "porodica": ("Za porodicu", "Kako da podržite bližnjeg koji živi sa reumatskom bolešću i sačuvate i svoju snagu."),
    }
    return '<ul class="stavke">%s</ul>' % "".join(
        '<li>%s<div><h3>%s</h3><p>%s</p></div></li>' % (ikona(k), t(S[k][0]), t(S[k][1])) for k in kljucevi)


FONT_DIR = None
OPSEZI = {"latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215",
          "latin-ext": "U+0100-024F,U+1E00-1EFF,U+2020,U+20A0-20AB,U+20AD-20CF",
          "cyrillic": "U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116"}
TEZINE = {"Manrope": ("manrope", (500, 700, 800)), "Golos": ("golos-text", (400, 500, 600, 700))}


def staticni_fontovi(folder):
    """Varijabilni woff2 -> statični TTF po težini. Chromium varijabilne fontove u PDF stavlja kao Type 3,
    što štamparije ne vole; statični TrueType se ugrađuje normalno (CID, podskup)."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    global FONT_DIR
    FONT_DIR = folder
    os.makedirs(folder, exist_ok=True)
    for fam, (fajl, tezine) in TEZINE.items():
        for opseg in OPSEZI:
            for w in tezine:
                izl = os.path.join(folder, "%s-%s-%d.ttf" % (fajl, opseg, w))
                if os.path.exists(izl):
                    continue
                f = instancer.instantiateVariableFont(TTFont(os.path.join(FONTOVI, "%s-%s.woff2" % (fajl, opseg))), {"wght": w})
                f.flavor = None
                f.save(izl)


def font_css():
    out = ""
    for fam, (fajl, tezine) in TEZINE.items():
        for opseg, raspon in OPSEZI.items():
            for w in tezine:
                out += '@font-face{font-family:"%s";font-weight:%d;src:url("file://%s/%s-%s-%d.ttf") format("truetype");unicode-range:%s}\n' % (
                    fam, w, FONT_DIR, fajl, opseg, w, raspon)
    return out


def css(sirina, visina):
    return font_css() + """
@page{size:%(w)smm %(h)smm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:"Golos",sans-serif;color:#1f2328;font-kerning:normal;text-rendering:geometricPrecision}
.strana{position:relative;width:%(w)smm;height:%(h)smm;overflow:hidden;background:#fff;page-break-after:always;break-after:page}
.strana:last-child{page-break-after:auto;break-after:auto}
.okvir{position:absolute;inset:var(--m);display:flex;flex-direction:column}
h1,h2,h3,.ime,.broj{font-family:"Manrope",sans-serif}
h1{font-weight:800;letter-spacing:-.02em;line-height:1.02;color:#25292e}
h1 span{color:#B8188A;display:block}
.nadnaslov{display:inline-block;align-self:flex-start;background:#E5F6F0;color:#1B735D;font-weight:700;border-radius:2mm;corner-shape:squircle}
.logo{display:flex;align-items:center}
.logo svg{flex:none}
.logo .ime{display:block;font-weight:500;letter-spacing:.08em;line-height:1;color:#B8188A}
.logo .ime .s{color:#3AB89A}
.logo .pun{display:block;color:#59636e;font-weight:500;line-height:1.25}
.uvod{color:#454c54;line-height:1.45}
.stavke{list-style:none;display:grid}
.stavke li{display:flex;align-items:flex-start}
.ikona{flex:none;display:grid;place-items:center;border-radius:50%%;background:#FBEAF4;color:#B8188A}
.ikona svg{width:55%%;height:55%%}
.stavke li:nth-child(2) .ikona{background:#E5F6F0;color:#1B735D}
.stavke li:nth-child(4) .ikona{background:#E5F6F0;color:#1B735D}
.stavke h3{font-weight:700;color:#25292e;line-height:1.15}
.stavke p{color:#454c54;line-height:1.4}
.qr-kutija{background:#fff;border-radius:3mm;corner-shape:squircle;flex:none}
.qr{display:block;width:100%%;height:auto}
.krug{position:absolute;border-radius:50%%}
.adresa{font-family:"Manrope",sans-serif;font-weight:800;color:#B8188A;letter-spacing:-.01em}
.tel{font-family:"Manrope",sans-serif;font-weight:800;color:#25292e;white-space:nowrap;letter-spacing:-.01em}
.nowrap{white-space:nowrap}
""" % {"w": sirina, "h": visina}


# ------------------------------------------------------------------ plakat A3
def plakat(pismo):
    t = (lambda s: build.u_cirilicu(s)) if pismo == "cir" else (lambda s: s)
    url, adresa = SAJT[pismo]
    W, H = 297 + 2 * BLEED, 420 + 2 * BLEED
    stil = css(W, H) + """
.plakat{--m:%(m)smm}
.plakat .krug.k1{width:170mm;height:170mm;right:-64mm;top:-88mm;background:#B8188A}
.plakat .krug.k2{width:120mm;height:120mm;right:48mm;top:-50mm;background:#fff}
.plakat .krug.k3{width:108mm;height:108mm;right:54mm;top:-44mm;background:#3AB89A}
.plakat .logo{gap:5mm}
.plakat .logo svg{width:38mm}
.plakat .logo .ime{font-size:19mm}
.plakat .logo .pun{font-size:4.6mm;margin-top:2mm;max-width:72mm}
.plakat .nadnaslov{margin-top:34mm;font-size:6mm;padding:2.6mm 5mm}
.plakat h1{font-size:24mm;margin-top:8mm}
.plakat .uvod{font-size:7.8mm;margin-top:9mm;max-width:250mm}
.plakat .stavke{grid-template-columns:repeat(3,1fr);gap:10mm;margin-top:15mm}
.plakat .stavke li{flex-direction:column;gap:5mm}
.plakat .ikona{width:22mm;height:22mm}
.plakat .stavke h3{font-size:8mm}
.plakat .stavke p{font-size:6mm;margin-top:3mm}
.plakat .dno{margin-top:auto;margin-left:calc(-1 * var(--m));margin-right:calc(-1 * var(--m));margin-bottom:calc(-1 * var(--m));
  background:#FBEAF4;padding:16mm var(--m) calc(var(--m) + 2mm);display:grid;grid-template-columns:86mm 1fr;gap:14mm;align-items:center}
.plakat .qr-kutija{padding:5mm;width:86mm}
.plakat .poziv{font-family:"Manrope",sans-serif;font-weight:700;font-size:7.4mm;color:#25292e;line-height:1.2}
.plakat .adresa{font-size:15mm;margin-top:2mm;display:block}
.plakat .crta{height:.5mm;background:#F39AD6;margin:8mm 0 7mm}
.plakat .helper{font-size:5.8mm;color:#454c54;line-height:1.35}
.plakat .tel{font-size:12.5mm;display:block;margin-top:1.5mm}
.plakat .mejl{font-size:5.8mm;color:#454c54;margin-top:4mm}
""" % {"m": 18 + BLEED}
    telo = """<section class="strana plakat"><div class="krug k1"></div><div class="krug k2"></div><div class="krug k3"></div>
<div class="okvir">
%(logo)s
<span class="nadnaslov">%(nad)s</span>
<h1>%(h1a)s<span>%(h1b)s</span></h1>
<p class="uvod">%(uvod)s</p>
%(stavke)s
<div class="dno">
  <div class="qr-kutija">%(qr)s</div>
  <div>
    <p class="poziv">%(poziv)s</p>
    <span class="adresa">%(adresa)s</span>
    <div class="crta"></div>
    <p class="helper">%(helper)s</p>
    <span class="tel">%(tel)s</span>
    <p class="mejl">%(mejl_t)s <span class="nowrap">%(mejl)s</span></p>
  </div>
</div>
</div></section>""" % {
        "logo": logo(t), "nad": t("Udruženje pacijenata od 2007. godine"),
        "h1a": t("Niste sami sa"), "h1b": t("reumatskom bolešću"),
        "uvod": t("Pomažemo vam da razumete bolest, povežemo vas sa ljudima koji znaju kako vam je i zajedno se borimo za bolje lečenje."),
        "stavke": stavke(t, ["knjiga", "razgovor", "srce"]), "qr": qr_svg(url),
        "poziv": t("Skenirajte kod kamerom telefona ili otvorite"), "adresa": adresa,
        "helper": t("Pozovite helpera, osobu koja i sama živi sa reumatskom bolešću:"), "tel": TELEFON,
        "mejl_t": t("Pišite nam:"), "mejl": MEJL}
    return strana_html(t("ORS plakat za čekaonice"), stil, telo, pismo)


# ------------------------------------------------------------------ letak A5, dve strane
def letak(pismo):
    t = (lambda s: build.u_cirilicu(s)) if pismo == "cir" else (lambda s: s)
    url, adresa = SAJT[pismo]
    W, H = 148 + 2 * BLEED, 210 + 2 * BLEED
    stil = css(W, H) + """
.letak{--m:%(m)smm}
.letak .krug.k1{width:86mm;height:86mm;right:-33mm;top:-45mm;background:#B8188A}
.letak .krug.k2{width:58mm;height:58mm;right:23mm;top:-24mm;background:#fff}
.letak .krug.k3{width:52mm;height:52mm;right:26mm;top:-21mm;background:#3AB89A}
.letak .logo{gap:2.6mm}
.letak .logo svg{width:19mm}
.letak .logo .ime{font-size:9.5mm}
.letak .logo .pun{font-size:2.5mm;margin-top:1mm;max-width:36mm}
.letak .nadnaslov{margin-top:14mm;font-size:3.2mm;padding:1.4mm 2.6mm;border-radius:1.2mm}
.letak h1{font-size:11.6mm;margin-top:4mm}
.letak .uvod{font-size:3.9mm;margin-top:4mm}
.letak .stavke{grid-template-columns:1fr;gap:3.2mm;margin-top:6mm}
.letak .stavke li{gap:3.2mm;align-items:center}
.letak .ikona{width:10mm;height:10mm}
.letak .stavke h3{font-size:3.9mm}
.letak .stavke p{font-size:3.1mm;margin-top:.6mm}
.letak .dno{margin-top:auto;margin-left:calc(-1 * var(--m));margin-right:calc(-1 * var(--m));margin-bottom:calc(-1 * var(--m));
  background:#FBEAF4;padding:8mm var(--m) calc(var(--m) + 1mm);display:grid;grid-template-columns:38mm 1fr;gap:7mm;align-items:center}
.letak .qr-kutija{padding:2.5mm;width:38mm;border-radius:1.6mm}
.letak .poziv{font-family:"Manrope",sans-serif;font-weight:700;font-size:3.7mm;color:#25292e;line-height:1.25}
.letak .adresa{font-size:7.4mm;margin-top:1mm;display:block}
.letak .crta{height:.3mm;background:#F39AD6;margin:4mm 0 3.5mm}
.letak .helper{font-size:3.1mm;color:#454c54;line-height:1.35}
.letak .tel{font-size:6.6mm;display:block;margin-top:.8mm}
/* poleđina */
.poledjina .stavke{gap:6mm 5mm}
.poledjina .stavke li{align-items:flex-start}
.poledjina .okvir{inset:calc(var(--m) - 2mm) var(--m) var(--m)}
.poledjina h2{font-weight:800;font-size:7.6mm;letter-spacing:-.015em;color:#25292e;line-height:1.1}
.poledjina h2 span{color:#B8188A}
.poledjina .stavke{grid-template-columns:1fr 1fr;margin-top:6mm}
.poledjina .stavke li{flex-direction:column;gap:2.4mm}
.poledjina .ikona{width:11mm;height:11mm}
.poledjina .stavke h3{font-size:4.2mm}
.poledjina .stavke p{font-size:3.3mm;margin-top:1mm}
.koraci{margin-top:10mm;background:#E5F6F0;border-radius:2.4mm;corner-shape:squircle;padding:5mm 5.5mm}
.koraci h2{font-size:5.4mm}
.koraci ol{list-style:none;margin-top:3.2mm;display:grid;gap:2.6mm}
.koraci li{display:flex;gap:3mm;align-items:baseline;font-size:3.45mm;line-height:1.4;color:#25292e}
.koraci .broj{flex:none;width:5.6mm;height:5.6mm;border-radius:50%%;background:#1B735D;color:#fff;font-weight:800;font-size:3.2mm;display:grid;place-items:center;transform:translateY(1.1mm)}
.koraci strong{font-weight:700}
.koraci .put{font-weight:600;color:#1B735D;white-space:nowrap}
.potpis{margin-top:auto;display:flex;align-items:center;justify-content:space-between;gap:5mm;border-top:.3mm solid #F39AD6;padding-top:4mm}
.potpis .logo svg{width:13mm}
.potpis .logo .ime{font-size:6.4mm}
.potpis .logo .pun{font-size:2.3mm;max-width:40mm}
.potpis .kontakt{text-align:right;font-size:3.1mm;line-height:1.5;color:#454c54}
.potpis .kontakt b{font-family:"Manrope",sans-serif;font-weight:800;color:#25292e;font-size:3.6mm}
""" % {"m": 11 + BLEED}
    prednja = """<section class="strana letak"><div class="krug k1"></div><div class="krug k2"></div><div class="krug k3"></div>
<div class="okvir">
%(logo)s
<span class="nadnaslov">%(nad)s</span>
<h1>%(h1a)s<span>%(h1b)s</span></h1>
<p class="uvod">%(uvod)s</p>
%(stavke)s
<div class="dno">
  <div class="qr-kutija">%(qr)s</div>
  <div>
    <p class="poziv">%(poziv)s</p>
    <span class="adresa">%(adresa)s</span>
    <div class="crta"></div>
    <p class="helper">%(helper)s</p>
    <span class="tel">%(tel)s</span>
  </div>
</div>
</div></section>""" % {
        "logo": logo(t), "nad": t("Udruženje pacijenata od 2007. godine"),
        "h1a": t("Niste sami sa"), "h1b": t("reumatskom bolešću"),
        "uvod": t("Pomažemo vam da razumete bolest, povežemo vas sa ljudima koji znaju kako vam je i zajedno se borimo za bolje lečenje."),
        "qr": qr_svg(url), "poziv": t("Skenirajte kod kamerom telefona ili otvorite"), "adresa": adresa,
        "helper": t("Pozovite helpera, osobu koja i sama živi sa reumatskom bolešću:"), "tel": TELEFON,
        "stavke": stavke(t, ["knjiga", "razgovor", "srce"])}
    pre = "www.ors.rs/lat/" if pismo == "lat" else "www.ors.rs/"
    zadnja = """<section class="strana letak poledjina">
<div class="okvir">
<h2>%(h2a)s <span>%(h2b)s</span></h2>
%(stavke)s
<div class="koraci">
  <h2>%(k_nasl)s</h2>
  <ol>
    <li><span class="broj">1</span><span><strong>%(k1)s</strong> %(k1t)s <span class="put">%(k1p)s</span></span></li>
    <li><span class="broj">2</span><span><strong>%(k2)s</strong> %(k2t)s <span class="put">%(tel)s</span></span></li>
    <li><span class="broj">3</span><span><strong>%(k3)s</strong> %(k3t)s <span class="put">%(k3p)s</span></span></li>
  </ol>
</div>
<div class="potpis">
  %(logo)s
  <p class="kontakt"><b>%(tel)s</b><br>%(mejl)s<br>%(adresa)s</p>
</div>
</div></section>""" % {
        "h2a": t("Šta nalazite"), "h2b": t("na sajtu"), "stavke": stavke(t, ["knjiga", "kalendar", "info", "porodica"]),
        "k_nasl": t("Tek ste dobili dijagnozu?"),
        "k1": t("Saznajte više o bolesti."), "k1t": t("Vodič za novoobolele:"), "k1p": pre + "nova-dijagnoza.html",
        "k2": t("Pozovite helpera."), "k2t": t("Sasluša vas i uputi na prava mesta:"),
        "k3": t("Postanite član."), "k3t": t("Članarina je 1000 dinara godišnje:"), "k3p": pre + "clanstvo.html",
        "tel": TELEFON, "mejl": MEJL, "adresa": adresa, "logo": logo(t)}
    return strana_html(t("ORS letak za čekaonice"), stil, prednja + zadnja, pismo)


def strana_html(naslov, stil, telo, pismo):
    return '<!doctype html><html lang="%s"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>%s</body></html>' % (
        "sr-Cyrl" if pismo == "cir" else "sr-Latn", html.escape(naslov), stil, telo)


def main():
    os.makedirs(IZLAZ, exist_ok=True)
    import tempfile
    staticni_fontovi(os.path.join(tempfile.gettempdir(), "ors-stampa-fontovi"))
    poslovi = []
    for pismo, sufiks in (("lat", "latinica"), ("cir", "cirilica")):
        for ime, fn, (w, h) in (("plakat-A3", plakat, (297, 420)), ("letak-A5", letak, (148, 210))):
            put = os.path.join(IZLAZ, "ors-%s-%s.html" % (ime, sufiks))
            open(put, "w", encoding="utf-8").write(fn(pismo))
            poslovi.append((put, put[:-5] + ".pdf", w + 2 * BLEED, h + 2 * BLEED))
    arg = []
    for p in poslovi:
        arg += [p[0], p[1], str(p[2]), str(p[3])]
    subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "pdf.js")] + arg, check=True)
    for p in poslovi:
        print(p[1])


if __name__ == "__main__":
    main()
