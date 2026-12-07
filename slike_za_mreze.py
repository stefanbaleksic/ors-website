"""Gotove slike za Instagram i Facebook iz svake vesti, u ORS stilu (pravi ih build.py na kraju objave).

Za svaku vest nastaju tri JPG-a u dist/static/mreze/:
  vest-<id>-instagram.jpg   1080×1350 (objava 4:5, najveći prostor u Instagram feedu)
  vest-<id>-prica.jpg       1080×1920 (Instagram i Facebook priča; tekst je van gornjih i donjih 250 px koje zaklanjaju dugmad)
  vest-<id>-facebook.jpg    1200×630  (objava na Facebook-u sa slikom)
Raspored je isti kao opšta slika za deljenje (static/img/og-*.jpg): krem podloga, roze i rezeda krugovi, logo.
Vest bez fotografije dobija veći naslov na podlozi sa krugovima. Fontovi su Manrope i Golos Text
(alati/fontovi/, napravljeni od fontova sajta skriptom alati/fontovi-za-slike.py).
"""
import os

from PIL import Image, ImageDraw, ImageFont, ImageOps

KOREN = os.path.dirname(os.path.abspath(__file__))
FONTOVI = os.path.join(KOREN, "alati", "fontovi")
LOGO = os.path.join(KOREN, "static", "img", "za-medije", "ors-logo.png")

# Boje iz static/css/foundation/color-primitive.css (brend roze i rezeda) i opšte slike za deljenje
KREM = (254, 249, 243)
ROZE = (184, 24, 138)        # --color-pink-5
ROZE_TAMNA = (142, 15, 105)  # --color-pink-7
ROZE_SVETLA = (251, 234, 244)  # --color-pink-0
REZEDA = (58, 184, 154)      # --color-teal-5
REZEDA_TAMNA = (27, 115, 93)  # --color-teal-7
TEKST = (43, 34, 48)
PRIGUSEN = (96, 88, 98)

FORMATI = {
    "instagram": (1080, 1350),
    "prica": (1080, 1920),
    "facebook": (1200, 630),
}

_fontovi = {}


def font(ime, velicina):
    k = (ime, velicina)
    if k not in _fontovi:
        _fontovi[k] = ImageFont.truetype(os.path.join(FONTOVI, ime), velicina)
    return _fontovi[k]


def naslovni(v):
    return font("Manrope-ExtraBold.ttf", v)


def obican(v):
    return font("GolosText-Regular.ttf", v)


def poluzadebljan(v):
    return font("GolosText-SemiBold.ttf", v)


def prelomi(tekst, f, sirina):
    """Prelom teksta u redove koji staju u datu širinu (reč koja ne staje ni sama ostaje u svom redu)."""
    redovi, red = [], ""
    for rec in tekst.split():
        probni = (red + " " + rec).strip()
        if f.getlength(probni) <= sirina or not red:
            red = probni
        else:
            redovi.append(red)
            red = rec
    if red:
        redovi.append(red)
    return redovi


def uklopi_naslov(tekst, sirina, najvise_redova, velicine):
    """Najveća veličina fonta pri kojoj naslov staje u zadati broj redova; inače najmanja, skraćena sa „…“."""
    for v in velicine:
        f = naslovni(v)
        redovi = prelomi(tekst, f, sirina)
        if len(redovi) <= najvise_redova:
            return f, redovi
    f = naslovni(velicine[-1])
    redovi = prelomi(tekst, f, sirina)[:najvise_redova]
    poslednji = redovi[-1]
    while poslednji and f.getlength(poslednji + "…") > sirina:
        poslednji = poslednji.rsplit(" ", 1)[0] if " " in poslednji else poslednji[:-1]
    redovi[-1] = poslednji.rstrip(" ,.:;–-") + "…"
    return f, redovi


def pisi_redove(crtez, redovi, f, x, y, boja, prored=1.16):
    korak = round(f.size * prored)
    for r in redovi:
        crtez.text((x, y), r, font=f, fill=boja)
        y += korak
    return y


def zaobljena_fotografija(foto, w, h, r, centar=(0.5, 0.4)):
    im = ImageOps.fit(foto, (w, h), Image.LANCZOS, centering=centar)
    maska = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(maska).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return im, maska.resize((w, h), Image.LANCZOS)


def krug(crtez, cx, cy, r, boja):
    crtez.ellipse((cx - r, cy - r, cx + r, cy + r), fill=boja)


def zalepi_logo(platno, x, y, visina):
    with Image.open(LOGO) as lg:
        lg = lg.convert("RGBA")
        lg = lg.resize((round(lg.width * visina / lg.height), visina), Image.LANCZOS)
        platno.paste(lg, (x, y), lg)
        return lg.width


def potpis(platno, crtez, x, y, visina_loga, desno, adresa):
    """Logo, ime udruženja i adresa sajta u jednom redu (dno slike)."""
    w = zalepi_logo(platno, x, y, visina_loga)
    f_ime = naslovni(round(visina_loga * 0.5))
    tx = x + w + round(visina_loga * 0.25)
    sredina = y + visina_loga / 2
    crtez.text((tx, sredina), "OR", font=f_ime, fill=ROZE, anchor="lm")
    crtez.text((tx + f_ime.getlength("OR"), sredina), "S", font=f_ime, fill=REZEDA, anchor="lm")
    f_adr = poluzadebljan(round(visina_loga * 0.36))
    crtez.text((desno, sredina), adresa, font=f_adr, fill=REZEDA_TAMNA, anchor="rm")


def oznaka(crtez, x, y, tekst, velicina):
    """Tema vesti kao mala oznaka (zaobljen pravougaonik, ne „pilula“)."""
    f = poluzadebljan(velicina)
    tekst = tekst.upper()
    razmak = round(velicina * 0.06)
    sirina = sum(f.getlength(c) for c in tekst) + razmak * (len(tekst) - 1)
    px, py = round(velicina * 0.7), round(velicina * 0.45)
    crtez.rounded_rectangle((x, y, x + sirina + 2 * px, y + velicina + 2 * py), round(velicina * 0.35), fill=ROZE_SVETLA)
    cx = x + px
    for c in tekst:
        crtez.text((cx, y + py + velicina * 0.5), c, font=f, fill=ROZE_TAMNA, anchor="lm")
        cx += f.getlength(c) + razmak
    return y + velicina + 2 * py


def _ivica_boja(foto):
    """Prosečna boja ivice fotografije: podloga kada slika staje cela (logotip, plakat, široki snimak)."""
    m = foto.resize((32, 32))
    px = [m.getpixel((x, y)) for x in range(32) for y in (0, 31)] + [m.getpixel((x, y)) for y in range(32) for x in (0, 31)]
    return tuple(sum(p[i] for p in px) // len(px) for i in range(3))


def u_okvir(foto, w, h, r, znak=False):
    """Fotografija sa zaobljenim uglovima. Ako je mnogo šira/uža od okvira (ili je logotip), staje cela na podlogu
    boje svoje ivice, da se ne iseče natpis; inače se seče da popuni okvir."""
    odnos = (foto.width / foto.height) / (w / h)
    if znak or odnos > 1.45 or odnos < 0.7:
        podloga = (255, 255, 255) if znak else _ivica_boja(foto)
        okvir = Image.new("RGB", (w, h), podloga)
        m = foto.copy()
        ivica = round(min(w, h) * (0.05 if znak else 0))
        m.thumbnail((w - 2 * ivica, h - 2 * ivica), Image.LANCZOS)
        okvir.paste(m, ((w - m.width) // 2, (h - m.height) // 2))
        foto = okvir
    return zaobljena_fotografija(foto, w, h, r)


def _visina_redova(f, n, prored):
    return round(f.size * prored) * (n - 1) + f.size


def instagram(v, foto, w=1080, h=1350, prica=False):
    """Objava 4:5 ili priča 9:16. Raspored se slaže odozdo: potpis, datum, naslov, tema, a fotografija dobija ostatak."""
    platno = Image.new("RGB", (w, h), KREM)
    c = ImageDraw.Draw(platno)
    m = 72
    vrh = 250 if prica else m          # priča: gornjih i donjih ~250 px zaklanjaju ime naloga i polje za odgovor
    dno = h - (250 if prica else m)
    sirina = w - 2 * m
    logo_h = 76
    if foto is not None:
        f, redovi = uklopi_naslov(v["naslov"], sirina, 4 if prica else 3, [88, 80, 72, 64, 58] if prica else [76, 70, 64, 58, 52, 48])
        prored = 1.16
        oznaka_v = 34 if prica else 30
    else:
        f, redovi = uklopi_naslov(v["naslov"], sirina - 40, 6 if prica else 5, [96, 88, 80, 72, 64, 58])
        prored = 1.12
        oznaka_v = 32
    f_dat = obican(40 if prica else 34)
    tekst_h = (oznaka_v + 2 * round(oznaka_v * 0.45)) + 30 + _visina_redova(f, len(redovi), prored) + 24 + f_dat.size
    tekst_y = dno - logo_h - 64 - tekst_h
    if foto is not None:
        fh = tekst_y - 56 - vrh
        krug(c, w - 30, vrh + 30, 220, ROZE)
        krug(c, w - 40, vrh + fh - 10, 120, REZEDA)
        im, maska = u_okvir(foto, sirina, fh, 44, v.get("znak"))
        platno.paste(im, (m, vrh), maska)
    else:
        krug(c, w + 10, vrh + 40, 300 if prica else 260, ROZE)
        krug(c, w - 60, vrh + (520 if prica else 360), 110, REZEDA)
        tekst_y = vrh + round(max(0, tekst_y - vrh) * 0.62)   # malo ispod sredine, ispod velikog kruga
    y = oznaka(c, m, tekst_y, v["tema"], oznaka_v) + 30
    y = pisi_redove(c, redovi, f, m, y, TEKST, prored) - round(f.size * prored) + f.size + 24
    c.text((m, y), v["datum"], font=f_dat, fill=PRIGUSEN)
    potpis(platno, c, m, dno - logo_h, logo_h, w - m, v["adresa"])
    return platno


def facebook(v, foto, w=1200, h=630):
    platno = Image.new("RGB", (w, h), KREM)
    c = ImageDraw.Draw(platno)
    m = 64
    if foto is not None:
        fw, fh = 500, h - 2 * m
        krug(c, w - 20, 40, 190, ROZE)
        krug(c, w - 30, h - 60, 110, REZEDA)
        im, maska = u_okvir(foto, fw, fh, 36, v.get("znak"))
        platno.paste(im, (w - m - fw, m), maska)
        sirina = w - fw - 3 * m + 16
    else:
        krug(c, w + 40, 80, 260, ROZE)
        krug(c, w - 120, h - 130, 100, REZEDA)
        sirina = w - 2 * m - 300
    y = m + 6
    y = oznaka(c, m, y, v["tema"], 22) + 26
    f, redovi = uklopi_naslov(v["naslov"], sirina, 4, [58, 52, 48, 44, 40, 36])
    y = pisi_redove(c, redovi, f, m, y, TEKST, 1.14) + 10
    c.text((m, y), v["datum"], font=obican(26), fill=PRIGUSEN)
    potpis(platno, c, m, h - m - 58, 58, m + sirina, v["adresa"])
    return platno


def napravi(v, izlaz):
    """v: {"id", "naslov", "datum" (lep zapis), "tema", "adresa", "foto" (putanja ili None)}. Vraća imena napravljenih fajlova."""
    foto = None
    if v.get("foto"):
        try:
            with Image.open(v["foto"]) as im:
                foto = ImageOps.exif_transpose(im).convert("RGB")
        except Exception:
            foto = None
    os.makedirs(izlaz, exist_ok=True)
    imena = []
    for vrsta, slika in (("instagram", instagram(v, foto)), ("prica", instagram(v, foto, 1080, 1920, prica=True)), ("facebook", facebook(v, foto))):
        ime = "vest-%s-%s.jpg" % (v["id"], vrsta)
        slika.save(os.path.join(izlaz, ime), "JPEG", quality=86, optimize=True, progressive=True)
        imena.append(ime)
    return imena
