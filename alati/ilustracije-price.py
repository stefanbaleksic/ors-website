"""Ilustracije za stranice-priče (Bolesti, Podrška…) u ORS stilu, umesto stock fotografija.

Stil je isti kao na ilustracijama stranice o aksijalnom spondiloartritisu (static/img/bolesti/ilustracije/):
krem pozadina, mekane figure bez lica (lila), kosti i predmeti u bež boji sa smeđim obrubom,
zapaljenje kao roze sjaj, rezeda za ono što pomaže. Format 4:3 (1200 x 900), kao okvir slike u priči.

Pokretanje:  python3 alati/ilustracije-price.py   → static/img/prica/il-*.svg
"""
import math
import os

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IZLAZ = os.path.join(KOREN, "static", "img", "prica")
W, H = 1200, 900

# Boje (iste kao u postojećim ilustracijama i brend paleti)
POZ = "#FBF7F2"                         # krem pozadina (--illustration-bg-color)
KOZA, KOZA_O = "#EFE3EC", "#C9A9C0"     # figure
ROZE, ROZE_S, ROZE_0, ROZE_2 = "#B8188A", "#E04FA8", "#FBEAF4", "#F7B6E2"
REZ, REZ_T, REZ_0, REZ_2 = "#3AB89A", "#1B735D", "#E5F6F0", "#9BEBD3"
BEZ, BEZ_S, BRAON = "#F6EEDF", "#E9DCC4", "#8C7253"
TAMNA, BELA = "#2B2330", "#FFFFFF"
SIVA = "#9AA4AE"

# Odeća: (ispuna, obrub)
ODECA = {
    "roze": ("#F7C9E6", "#D58BBE"),
    "rezeda": ("#BFEBDD", "#6FBFA6"),
    "lila": ("#DCCFE8", "#A996C2"),
    "bez": ("#EFE2CC", "#BFA582"),
    "tamna": ("#6E5A78", "#4E3D58"),
    "teget": ("#8C9BB5", "#66789A"),
}


def _t(p):
    return "%g,%g" % (round(p[0], 1), round(p[1], 1))


def linija(tacke, w, ispuna, obrub, o=3):
    """Ud sa obrubom: debela linija u boji obruba, pa uža u boji ispune (kao u spa-drzanje.svg)."""
    d = "M" + " L".join(_t(p) for p in tacke)
    return ('<path d="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round"/>'
            % (d, obrub, w + 2 * o, d, ispuna, w))


def krug(c, r, ispuna, obrub=None, sw=3, extra=""):
    s = ' stroke="%s" stroke-width="%g"' % (obrub, sw) if obrub else ""
    return '<circle cx="%g" cy="%g" r="%g" fill="%s"%s%s/>' % (c[0], c[1], r, ispuna, s, extra)


def put(d, ispuna="none", obrub=None, sw=3, extra=""):
    s = ' stroke="%s" stroke-width="%g" stroke-linejoin="round" stroke-linecap="round"' % (obrub, sw) if obrub else ""
    return '<path d="%s" fill="%s"%s%s/>' % (d, ispuna, s, extra)


def sjaj(c, r, boja=ROZE_S, jacina=.75):
    """Mesto bola ili zapaljenja: mekani roze sjaj (radijalni gradijent 'upala')."""
    g = "upala" if boja == ROZE_S else "olaksanje"
    return '<circle cx="%g" cy="%g" r="%g" fill="url(#%s)" opacity="%g"/>' % (c[0], c[1], r, g, jacina / .75)


def mrlja(cx, cy, rx, ry, boja, rot=0):
    """Mekana obojena mrlja u pozadini (organski oblik)."""
    n, tacke = 9, []
    for k in range(n):
        u = 2 * math.pi * k / n
        f = 1 + .07 * math.sin(3 * u + rot) + .05 * math.cos(5 * u + 2 * rot)
        tacke.append((cx + rx * f * math.cos(u), cy + ry * f * math.sin(u)))
    d = "M" + _t(tacke[0])
    for k in range(n):
        a, b = tacke[k], tacke[(k + 1) % n]
        p0, p3 = tacke[k - 1], tacke[(k + 2) % n]
        c1 = (a[0] + (b[0] - p0[0]) / 6, a[1] + (b[1] - p0[1]) / 6)
        c2 = (b[0] - (p3[0] - a[0]) / 6, b[1] - (p3[1] - a[1]) / 6)
        d += " C%s %s %s" % (_t(c1), _t(c2), _t(b))
    return put(d + "Z", boja)


def kosa_iza(g, r, boja, vrsta):
    """Deo kose iza glave (duga kosa, punđa)."""
    x, y = g
    if vrsta == "duga":
        return '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s"/>' % (x - r - 8, y - r - 6, 2 * r + 16, 2.5 * r + 6, r * .8, boja)
    if vrsta == "punđa":
        return krug((x, y - r * 1.05), r * .45, boja)
    return ""


def kosa_ispred(g, r, boja, vrsta):
    """Kapa kose preko gornjeg dela glave."""
    x, y = g
    return put("M%g,%g A%g,%g 0 0 1 %g,%g Q%g,%g %g,%g Q%g,%g %g,%g Z" % (
        x - r - 3, y + r * .05, r + 3, r + 3, x + r + 3, y + r * .05, x + r * .7, y - r * .55, x + r * .05, y - r * .45,
        x - r * .7, y - r * .5, x - r - 3, y + r * .05), boja)


def figura(p, majica="roze", pantalone="teget", koza=(KOZA, KOZA_O), s=1.0, kosa=None, napred=(), profil=False):
    """Figura bez lica. p je rečnik tačaka: glava, vrat, rame_l/rame_d, lakat_l/d, saka_l/d, kuk, koleno_l/d, stopalo_l/d.
    _l je zadnja (dalja) strana, _d prednja. kosa = (boja, vrsta). Debljine se skaliraju sa s."""
    m, mo = ODECA[majica]
    pa, pao = ODECA[pantalone]
    k, ko = koza
    r = 44 * s
    out = []
    if kosa:
        out.append(kosa_iza(p["glava"], r, *kosa))
    # trup: zaobljen trapez od ramena do kuka
    rame = ((p["rame_l"][0] + p["rame_d"][0]) / 2, (p["rame_l"][1] + p["rame_d"][1]) / 2)
    kuk = p["kuk"]
    dx, dy = kuk[0] - rame[0], kuk[1] - rame[1]
    d = math.hypot(dx, dy) or 1
    nx, ny = -dy / d, dx / d
    sr, sk = (26 if profil else 42) * s, (24 if profil else 34) * s
    # noge kreću iz kukova (spreda razmaknute), pa ih trup prekriva odozgo
    h = 0 if profil else sk * .62
    zn = 1 if (p.get("koleno_d", kuk)[0] - p.get("koleno_l", kuk)[0]) >= 0 else -1
    kuk_l = (kuk[0] + nx * h * zn, kuk[1] + ny * h * zn)
    kuk_d = (kuk[0] - nx * h * zn, kuk[1] - ny * h * zn)
    if "koleno_l" in p:
        out.append(linija([kuk_l, p["koleno_l"], p["stopalo_l"]], 44 * s, pa, pao))
    if "koleno_d" in p:
        out.append(linija([kuk_d, p["koleno_d"], p["stopalo_d"]], 44 * s, pa, pao))
    if "lakat_l" in p:
        out.append(linija([p["rame_l"], p["lakat_l"], p["saka_l"]], 30 * s, m, mo))
        out.append(krug(p["saka_l"], 15 * s, k, ko, 2.5))
    out.append(linija([p["vrat"], p["glava"]], 28 * s, k, ko))
    pts = [(rame[0] + nx * sr, rame[1] + ny * sr), (kuk[0] + nx * sk, kuk[1] + ny * sk), (kuk[0] - nx * sk, kuk[1] - ny * sk), (rame[0] - nx * sr, rame[1] - ny * sr)]
    dd = "M" + " L".join(_t(q) for q in pts) + "Z"
    out.append(put(dd, mo, mo, 36 * s) + put(dd, m, m, 36 * s - 6))
    # prednja ruka
    for n in napred:
        out.append(n)
    if "lakat_d" in p:
        out.append(linija([p["rame_d"], p["lakat_d"], p["saka_d"]], 30 * s, m, mo))
        out.append(krug(p["saka_d"], 15 * s, k, ko, 2.5))
    out.append(krug(p["glava"], r, k, ko, 3))
    if kosa:
        out.append(kosa_ispred(p["glava"], r, *kosa))
    return "".join(out)


def stopala(*tacke, s=1.0, boja=TAMNA):
    return "".join('<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="%s"/>' % (x + 10 * s * smer, y + 8 * s, 22 * s, 11 * s, boja)
                   for x, y, smer in tacke)


DEFS = ('<defs>'
        '<radialGradient id="upala"><stop offset="0" stop-color="#E04FA8" stop-opacity=".75"/>'
        '<stop offset=".55" stop-color="#E04FA8" stop-opacity=".28"/><stop offset="1" stop-color="#E04FA8" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="olaksanje"><stop offset="0" stop-color="#3AB89A" stop-opacity=".6"/>'
        '<stop offset=".55" stop-color="#3AB89A" stop-opacity=".22"/><stop offset="1" stop-color="#3AB89A" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="kost" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E9DCC4"/>'
        '<stop offset=".35" stop-color="#F6EEDF"/><stop offset="1" stop-color="#E9DCC4"/></linearGradient>'
        '</defs>')


def svg(telo):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">%s'
            '<rect width="%d" height="%d" fill="%s"/>%s</svg>\n' % (W, H, W, H, DEFS, W, H, POZ, telo))


# ---------------------------------------------------------------- predmeti

def solja(x, y, s=1.0, boja=REZ):
    """Šolja čaja sa parom; (x, y) je sredina dna."""
    w, h = 120 * s, 110 * s
    o = put("M%g,%g h%g v%g a%g,%g 0 0 1 -%g,%g h-%g a%g,%g 0 0 1 -%g,-%g Z" % (
        x - w / 2, y - h, w, h - 30 * s, 30 * s, 30 * s, 30 * s, 30 * s, w - 60 * s, 30 * s, 30 * s, 30 * s, 30 * s), BELA, BRAON, 4)
    drska = put("M%g,%g c%g,0 %g,%g 0,%g" % (x + w / 2 - 4, y - h + 25 * s, 55 * s, 55 * s, 60 * s, 60 * s), "none", BRAON, 9 * s)
    traka = '<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (x - w / 2 + 2, y - h + 28 * s, w - 4, 18 * s, boja)
    para = "".join(put("M%g,%g c-14,-18 14,-30 0,-50 c-14,-20 10,-30 0,-48" % (x + dx * s, y - h - 16 * s), "none", KOZA_O, 5, ' opacity=".8"')
                   for dx in (-26, 4, 34))
    return drska + o + traka + para


def list_(b, t, sirina, ispuna=REZ_2, obrub=REZ_T):
    """List od osnove b do vrha t."""
    dx, dy = t[0] - b[0], t[1] - b[1]
    d = math.hypot(dx, dy) or 1
    nx, ny = -dy / d * sirina, dx / d * sirina
    m1 = (b[0] + dx * .45 + nx, b[1] + dy * .45 + ny)
    m2 = (b[0] + dx * .45 - nx, b[1] + dy * .45 - ny)
    return (put("M%s Q%s %s Q%s %s Z" % (_t(b), _t(m1), _t(t), _t(m2), _t(b)), ispuna, obrub, 3)
            + put("M%s L%s" % (_t(b), _t((b[0] + dx * .8, b[1] + dy * .8))), "none", obrub, 2))


def biljka(x, y, s=1.0):
    """Saksija sa biljkom; (x, y) je dno saksije."""
    b = (x, y - 90 * s)
    listovi = ""
    for ug, d in ((-55, 120), (-25, 160), (5, 175), (32, 150), (60, 115)):
        r = math.radians(ug - 90)
        listovi += list_(b, (x + d * s * math.cos(r), b[1] + d * s * math.sin(r)), 26 * s)
    saks = put("M%g,%g L%g,%g L%g,%g L%g,%g Z" % (x - 55 * s, y - 95 * s, x + 55 * s, y - 95 * s, x + 42 * s, y, x - 42 * s, y), "#E8B9A0", BRAON, 4)
    return listovi + saks


def prozor(x, y, w, h, sunce=True, nebo=ROZE_0):
    s = '<rect x="%g" y="%g" width="%g" height="%g" rx="18" fill="%s" stroke="%s" stroke-width="6"/>' % (x, y, w, h, nebo, BRAON)
    if sunce:
        s += krug((x + w * .62, y + h * .72), w * .2, "#FCD9A6") + krug((x + w * .62, y + h * .72), w * .13, "#F9B86B")
    s += '<path d="M%g,%g V%g M%g,%g H%g" stroke="%s" stroke-width="6"/>' % (x + w / 2, y, y + h, x, y + h / 2, x + w, BRAON)
    s += '<rect x="%g" y="%g" width="%g" height="16" rx="8" fill="%s" stroke="%s" stroke-width="4"/>' % (x - 20, y + h - 4, w + 40, BEZ, BRAON)
    return s


def sto(x1, x2, y, boja=BEZ):
    return ('<rect x="%g" y="%g" width="%g" height="34" rx="12" fill="%s" stroke="%s" stroke-width="4"/>' % (x1, y, x2 - x1, boja, BRAON)
            + '<path d="M%g,%g V%g M%g,%g V%g" stroke="%s" stroke-width="16" stroke-linecap="round"/>' % (x1 + 40, y + 30, H, x2 - 40, y + 30, H, BRAON))


def pod(y=780, boja=BEZ):
    return '<rect x="0" y="%g" width="%d" height="%d" fill="%s"/>' % (y, W, H - y, boja)


def sunce(c, r, zraci=True):
    s = ""
    if zraci:
        for k in range(12):
            u = 2 * math.pi * k / 12
            s += '<path d="M%s L%s" stroke="#F9B86B" stroke-width="10" stroke-linecap="round"/>' % (
                _t((c[0] + (r + 22) * math.cos(u), c[1] + (r + 22) * math.sin(u))), _t((c[0] + (r + 54) * math.cos(u), c[1] + (r + 54) * math.sin(u))))
    return s + krug(c, r, "#FCD9A6", "#F9B86B", 6)


def mesec(c, r):
    return put("M%g,%g a%g,%g 0 1 0 %g,%g a%g,%g 0 1 1 -%g,-%g Z" % (c[0], c[1] - r, r, r, r * .9, r * 1.6, r * .8, r * .8, r * .9, r * 1.6), "#F3E6B5", "#D8C27A", 4)


def zvezda(c, r, boja="#D8C27A"):
    d = "M%g,%g " % (c[0], c[1] - r)
    for k in range(1, 9):
        u = math.pi / 2 - math.pi * k / 4
        rr = r if k % 2 == 0 else r * .35
        d += "L%s " % _t((c[0] + rr * math.cos(u), c[1] - rr * math.sin(u)))
    return put(d + "Z", boja)


def pahulja(c, r, boja=REZ_T):
    s = ""
    for ug in (0, 60, 120):
        s += ('<g transform="rotate(%g %g %g)"><path d="M%g,%g V%g M%g,%g L%g,%g L%g,%g M%g,%g L%g,%g L%g,%g" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round"/></g>'
              % (ug, c[0], c[1], c[0], c[1] - r, c[1] + r, c[0] - r * .25, c[1] - r * .8, c[0], c[1] - r * .55, c[0] + r * .25, c[1] - r * .8,
                 c[0] - r * .25, c[1] + r * .8, c[0], c[1] + r * .55, c[0] + r * .25, c[1] + r * .8, boja, max(4, r * .12)))
    return s


# ---------------------------------------------------------------- scene: Bolesti

def ra_jutro():
    """Reumatoidni artritis: jutarnja ukočenost šaka, topla šolja, sunce kroz prozor."""
    s = mrlja(600, 450, 500, 380, ROZE_0) + mrlja(930, 250, 220, 190, REZ_0, 1)
    s += prozor(800, 90, 280, 280)
    s += sto(40, 1160, 760)
    s += biljka(170, 760, 1.15)
    s += solja(600, 760, 2.7)
    for strana in (-1, 1):
        xb = 600 + strana * 162            # bok šolje
        s += linija([(xb + strana * 420, 800), (xb + strana * 120, 640)], 96, ODECA["lila"][0], ODECA["lila"][1])   # rukav
        s += '<ellipse cx="%g" cy="%g" rx="78" ry="100" fill="%s" stroke="%s" stroke-width="3"/>' % (xb + strana * 46, 600, KOZA, KOZA_O)
        for k in range(4):
            y = 532 + k * 44
            s += linija([(xb + strana * 26, y), (xb - strana * (118 - abs(k - 1.5) * 14), y + 6)], 38, KOZA, KOZA_O, 2.5)
        for k in range(4):
            s += sjaj((xb - strana * 8, 534 + k * 44), 40)
    return svg(s)


def stoji(x, y, s=1.0, ruke="dole", smer=1):
    """Tačke za figuru koja stoji licem ka nama; (x, y) je tačka između stopala."""
    def P(dx, dy): return (x + dx * s * smer, y + dy * s)
    p = {"glava": P(0, -430), "vrat": P(0, -385), "rame_l": P(-42, -345), "rame_d": P(42, -345), "kuk": P(0, -200),
         "koleno_l": P(-26, -105), "stopalo_l": P(-30, -12), "koleno_d": P(26, -105), "stopalo_d": P(30, -12)}
    if ruke == "dole":
        p.update(lakat_l=P(-64, -262), saka_l=P(-72, -180), lakat_d=P(64, -262), saka_d=P(72, -180))
    elif ruke == "gore":
        p.update(lakat_l=P(-70, -430), saka_l=P(-40, -515), lakat_d=P(70, -430), saka_d=P(40, -515))
    elif ruke == "taiči":
        p.update(lakat_l=P(-85, -300), saka_l=P(-122, -335), lakat_d=P(86, -335), saka_d=P(52, -405))
    return p


def senka(x, y, rx=110, boja="#000"):
    return '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="%s" opacity=".07"/>' % (x, y, rx, rx * .16, boja)


def drvo(x, y, s=1.0):
    return (linija([(x, y), (x, y - 170 * s)], 26 * s, "#C8A57E", BRAON)
            + krug((x - 50 * s, y - 230 * s), 80 * s, REZ_2, REZ_T, 3) + krug((x + 50 * s, y - 240 * s), 85 * s, REZ_2, REZ_T, 3)
            + krug((x, y - 300 * s), 90 * s, "#B4F0DD", REZ_T, 3))


def oblak(x, y, s=1.0):
    return put("M%g,%g a%g,%g 0 0 1 %g,-%g a%g,%g 0 0 1 %g,-%g a%g,%g 0 0 1 %g,%g a%g,%g 0 0 1 0,%g Z" % (
        x, y, 40 * s, 40 * s, 50 * s, 40 * s, 55 * s, 55 * s, 95 * s, 10 * s, 45 * s, 45 * s, 70 * s, 50 * s, 25 * s, 25 * s, 0), BELA, KOZA_O, 3)


def leptir(c, s=1.0, boja=ROZE):
    x, y = c
    return ('<ellipse cx="%g" cy="%g" rx="%g" ry="%g" transform="rotate(-28 %g %g)" fill="%s"/>' % (x - 16 * s, y - 8 * s, 15 * s, 21 * s, x - 16 * s, y - 8 * s, boja)
            + '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" transform="rotate(28 %g %g)" fill="%s"/>' % (x + 16 * s, y - 8 * s, 15 * s, 21 * s, x + 16 * s, y - 8 * s, boja)
            + '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" transform="rotate(30 %g %g)" fill="%s"/>' % (x - 13 * s, y + 18 * s, 10 * s, 13 * s, x - 13 * s, y + 18 * s, ROZE_2)
            + '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" transform="rotate(-30 %g %g)" fill="%s"/>' % (x + 13 * s, y + 18 * s, 10 * s, 13 * s, x + 13 * s, y + 18 * s, ROZE_2)
            + linija([(x, y - 18 * s), (x, y + 26 * s)], 5 * s, TAMNA, TAMNA, 0))


def lupus_sunce():
    """Lupus: zaštita od sunca. Figura pod suncobranom, šešir, leptir (simbol lupusa)."""
    s = mrlja(380, 300, 300, 240, "#FDEBD3") + mrlja(760, 520, 420, 330, ROZE_0, 2)
    s += sunce((230, 210), 85)
    s += pod(760, REZ_0)
    s += '<ellipse cx="760" cy="790" rx="250" ry="34" fill="%s" opacity=".55"/>' % REZ_2           # hlad
    # suncobran
    s += put("M520,330 Q820,40 1100,240 Q1030,250 980,290 Q920,240 850,290 Q780,250 720,300 Q650,280 600,320 Z", ROZE_2, ROZE, 4)
    s += put("M520,330 Q820,40 1100,240", "none", ROZE, 4)
    s += put("M810,140 Q760,230 720,300 M810,140 Q850,220 850,290 M810,140 Q930,200 980,290", "none", ROZE, 3)
    # figura sa šeširom drži suncobran
    p = stoji(760, 790, 1.25, "dole")
    p.update(lakat_d=(850, 500), saka_d=(806, 440))
    s += figura(p, "rezeda", "bez", s=1.25, kosa=("#7A5A4A", "duga"))
    s += linija([(822, 250), (800, 470)], 10, BRAON, BRAON, 0) + krug(p["saka_d"], 19, KOZA, KOZA_O, 2.5)
    g = p["glava"]
    s += '<ellipse cx="%g" cy="%g" rx="104" ry="22" fill="#EFE2CC" stroke="%s" stroke-width="4"/>' % (g[0], g[1] - 26, BRAON)
    s += put("M%g,%g a54,54 0 0 1 108,0 Z" % (g[0] - 54, g[1] - 28), "#EFE2CC", BRAON, 4)
    s += '<rect x="%g" y="%g" width="108" height="14" fill="%s"/>' % (g[0] - 54, g[1] - 46, ROZE)
    s += stopala((722, 775, -1), (798, 775, 1), s=1.25)
    s += leptir((470, 540), 1.7)
    return svg(s)


def ss_krema():
    """Sistemska skleroza: nega kože kremom i topla rukavica protiv Rejnoovog fenomena."""
    s = mrlja(600, 460, 480, 360, REZ_0) + mrlja(300, 260, 220, 180, ROZE_0, 1)
    s += pahulja((960, 190), 70) + pahulja((1080, 330), 38) + pahulja((860, 330), 30)
    s += sto(40, 1160, 720)
    # par toplih rukavica levo
    for dx, rot in ((0, -8), (110, 10)):
        s += ('<g transform="rotate(%g %g 640)">' % (rot, 200 + dx)
              + put("M%g,700 L%g,590 A60,60 0 0 1 %g,590 L%g,700 Z" % (150 + dx, 150 + dx, 270 + dx, 270 + dx), ROZE_2, ROZE, 4)
              + put("M%g,640 q-40,-10 -36,-46 q4,-24 26,-18" % (152 + dx), ROZE_2, ROZE, 4)
              + '<rect x="%g" y="680" width="124" height="34" rx="10" fill="%s" stroke="%s" stroke-width="4"/>' % (148 + dx, ROZE, ROZE)
              + "".join('<path d="M%g,606 l14,14 l14,-14" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>' % (180 + dx + k * 30, BELA) for k in range(2))
              + '</g>')
    # leva šaka položena na sto (dlan dole), desna drži tubu
    s += linija([(1160, 820), (900, 700)], 100, ODECA["lila"][0], ODECA["lila"][1])
    s += '<ellipse cx="770" cy="660" rx="140" ry="62" fill="%s" stroke="%s" stroke-width="3"/>' % (KOZA, KOZA_O)
    for k, (dx, dy, d) in enumerate(((-10, -40, 200), (0, -14, 220), (10, 12, 210), (20, 36, 180))):
        s += linija([(700 + dx, 660 + dy), (700 + dx - d * .75, 660 + dy + 6)], 34, KOZA, KOZA_O, 2.5)
    s += linija([(820, 615), (760, 560)], 34, KOZA, KOZA_O, 2.5)
    # vrhovi prstiju beli/plavičasti (Rejno) i krema na nadlanici
    s += "".join(krug((x, y), 16, "#E3EEF7") for x, y in ((520, 626), (515, 652), (535, 678), (575, 702)))
    s += put("M720,640 q30,-26 70,-6 q20,14 -8,22 q-36,10 -62,-16 Z", BELA, KOZA_O, 3)
    # druga ruka i tuba
    s += linija([(40, 300), (300, 380)], 90, ODECA["rezeda"][0], ODECA["rezeda"][1])
    s += '<ellipse cx="370" cy="400" rx="80" ry="58" fill="%s" stroke="%s" stroke-width="3" transform="rotate(20 370 400)"/>' % (KOZA, KOZA_O)
    s += '<g transform="rotate(32 560 500)"><rect x="410" y="465" width="250" height="78" rx="20" fill="%s" stroke="%s" stroke-width="4"/>' \
         '<rect x="410" y="465" width="50" height="78" rx="8" fill="%s" stroke="%s" stroke-width="4"/>' \
         '<rect x="660" y="482" width="34" height="44" rx="6" fill="%s" stroke="%s" stroke-width="4"/>' \
         '<rect x="510" y="485" width="90" height="38" rx="10" fill="%s"/></g>' % (BELA, BRAON, REZ, BRAON, BEZ, BRAON, REZ_0)
    for k in range(3):
        s += linija([(380 + k * 6, 360 + k * 26), (470 + k * 10, 400 + k * 30)], 30, KOZA, KOZA_O, 2.5)
    return svg(s)


def spa_ledja():
    """Aksijalni spondiloartritis: jutarnje istezanje, kičma kao isprekidana rezeda linija."""
    s = mrlja(620, 470, 460, 360, REZ_0) + mrlja(940, 230, 200, 170, "#FDEBD3", 1)
    s += sunce((960, 220), 70)
    s += pod(780, BEZ)
    s += '<rect x="330" y="768" width="560" height="26" rx="12" fill="%s" stroke="%s" stroke-width="4"/>' % (ROZE_2, ROZE)    # prostirka
    p = stoji(600, 780, 1.3, "gore")
    s += figura(p, "roze", "tamna", s=1.3, kosa=("#4E3D58", "kratka"))
    # kičma: isprekidana linija niz trup
    kic = "M600,300 C588,370 614,430 602,480 C594,520 604,500 600,530"
    s += put(kic, "none", BRAON, 11) + put(kic, "none", REZ, 6, ' stroke-dasharray="7 4"')
    s += sjaj((600, 520), 70, REZ, .45)
    s += stopala((561, 764, -1), (639, 764, 1), s=1.3)
    # strelice istezanja
    for x in (420, 780):
        s += put("M%g,300 l0,-140 m-22,26 l22,-26 l22,26" % x, "none", REZ_T, 7)
    return svg(s)


def psa_koza():
    """Psorijazni artritis: koža i zglobovi. Ruka sa plakovima, otečen prst, tačkice na noktima, krema."""
    s = mrlja(600, 450, 500, 370, ROZE_0) + mrlja(1000, 640, 200, 170, REZ_0, 1)
    s += sto(40, 1160, 740)
    # podlaktica i šaka (dlan dole)
    s += linija([(80, 380), (560, 600)], 150, KOZA, KOZA_O)
    s += '<ellipse cx="650" cy="640" rx="140" ry="78" fill="%s" stroke="%s" stroke-width="3"/>' % (KOZA, KOZA_O)
    prsti = [((760, 590), (930, 560), 36), ((775, 630), (980, 625), 52), ((765, 668), (950, 690), 36), ((740, 700), (880, 740), 32)]
    for a, b, w in prsti:
        s += linija([a, b], w, KOZA, KOZA_O, 2.5)
    s += linija([(640, 586), (720, 548), (790, 548)], 38, KOZA, KOZA_O, 2.5)     # palac
    s += sjaj((880, 626), 70)                                       # otečen prst (daktilitis)
    # nokti sa tačkicama
    for (a, b, w) in prsti:
        s += '<ellipse cx="%g" cy="%g" rx="16" ry="%g" fill="%s" stroke="%s" stroke-width="2"/>' % (b[0] - 6, b[1], w * .32, BELA, KOZA_O)
    s += "".join(krug((x, y), 3, ROZE) for x, y in ((970, 620), (978, 630), (968, 632)))
    # plakovi na podlaktici
    for x, y, rx, ry in ((260, 440, 60, 34), (380, 520, 44, 26), (180, 400, 30, 20)):
        s += '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="#F3A9C9" stroke="%s" stroke-width="3" transform="rotate(25 %g %g)"/>' % (x, y, rx, ry, ROZE, x, y)
        s += "".join('<path d="M%g,%g q8,-6 16,0" fill="none" stroke="%s" stroke-width="2.5" stroke-linecap="round"/>' % (x - rx * .5 + k * rx * .35, y - 4 + (k % 2) * 8, BELA) for k in range(3))
    # krema
    s += '<g transform="translate(0,-170) rotate(-12 1000 600)"><rect x="930" y="430" width="150" height="170" rx="24" fill="%s" stroke="%s" stroke-width="4"/>' \
         '<rect x="945" y="395" width="120" height="44" rx="10" fill="%s" stroke="%s" stroke-width="4"/>' \
         '<rect x="955" y="490" width="100" height="60" rx="10" fill="%s"/></g>' % (BELA, BRAON, REZ, BRAON, REZ_0)
    return svg(s)


def fm_umor():
    """Fibromijalgija: umor i rasprostranjen bol. Figura se odmara na kauču, noć, tačke osetljivosti."""
    s = mrlja(600, 480, 500, 360, "#EFE6F7") + mrlja(260, 230, 200, 170, ROZE_0, 1)
    s += prozor(120, 110, 260, 260, sunce=False, nebo="#5E5378")
    s += mesec((290, 190), 44) + zvezda((180, 180), 16, "#F3E6B5") + zvezda((220, 290), 11, "#F3E6B5")
    s += pod(800, BEZ)
    # kauč
    s += '<rect x="420" y="430" width="720" height="250" rx="60" fill="%s" stroke="%s" stroke-width="4"/>' % ("#C9B8DE", "#8E7AAE")
    s += '<rect x="400" y="560" width="760" height="170" rx="40" fill="%s" stroke="%s" stroke-width="4"/>' % ("#D9CBEB", "#8E7AAE")
    s += '<rect x="380" y="520" width="110" height="220" rx="44" fill="%s" stroke="%s" stroke-width="4"/>' % ("#C9B8DE", "#8E7AAE")
    s += '<rect x="1070" y="520" width="110" height="220" rx="44" fill="%s" stroke="%s" stroke-width="4"/>' % ("#C9B8DE", "#8E7AAE")
    s += '<path d="M450,740 v40 M1110,740 v40" stroke="%s" stroke-width="16" stroke-linecap="round"/>' % BRAON
    # figura leži: glava levo na jastuku, ćebe preko nogu
    s += '<rect x="450" y="470" width="170" height="96" rx="40" fill="%s" stroke="%s" stroke-width="3"/>' % (BELA, KOZA_O)
    s += linija([(640, 540), (830, 548)], 120, ODECA["roze"][0], ODECA["roze"][1])
    s += kosa_iza((560, 498), 56, "#7A5A4A", "duga") + krug((560, 498), 56, KOZA, KOZA_O) + kosa_ispred((560, 498), 56, "#7A5A4A", "duga")
    s += put("M770,480 Q930,450 1090,480 Q1120,560 1090,600 L770,600 Q740,540 770,480 Z", ODECA["rezeda"][0], ODECA["rezeda"][1], 4)
    s += "".join(put("M%g,486 L%g,596" % (x, x - 6), "none", "#FFFFFF", 6, ' opacity=".7"') for x in (860, 950, 1040))
    s += linija([(680, 500), (740, 560), (820, 520)], 32, ODECA["roze"][0], ODECA["roze"][1])
    s += krug((820, 520), 17, KOZA, KOZA_O, 2.5)
    for c in ((650, 500), (690, 580), (800, 570), (940, 540), (1050, 545)):
        s += sjaj(c, 46)
    # stočić sa šoljom
    s += '<rect x="80" y="620" width="230" height="22" rx="10" fill="%s" stroke="%s" stroke-width="4"/>' % (BEZ, BRAON)
    s += '<path d="M110,640 V800 M280,640 V800" stroke="%s" stroke-width="12" stroke-linecap="round"/>' % BRAON
    s += solja(190, 622, .8, ROZE)
    return svg(s)


def op_kost():
    """Osteoporoza: kost sa poroznom unutrašnjošću, uz kalcijum (mleko), vitamin D (sunce) i vežbe (teg)."""
    s = mrlja(560, 470, 480, 360, "#FDF1E2") + mrlja(960, 300, 200, 180, REZ_0, 1)
    s += sunce((1000, 200), 60)
    s += pod(790, BEZ)
    # kost dijagonalno
    s += '<g transform="rotate(-24 560 450)">'
    kraj = [(x, 450 + dy) for x in (250, 870) for dy in (-60, 60)]
    s += "".join(krug(c, 88, BRAON) for c in kraj) + '<rect x="250" y="384" width="620" height="132" fill="%s"/>' % BRAON
    s += "".join(krug(c, 82, "#F3E9D7") for c in kraj) + '<rect x="250" y="390" width="620" height="120" fill="#F3E9D7"/>'
    # porozna unutrašnjost (presek)
    s += '<rect x="420" y="410" width="280" height="80" rx="40" fill="%s" stroke="%s" stroke-width="3"/>' % (BELA, BRAON)
    for x, y, r in ((450, 430, 9), (480, 460, 12), (520, 432, 8), (550, 468, 13), (590, 440, 10), (630, 465, 9), (660, 438, 12), (690, 462, 7), (505, 478, 6), (610, 482, 6)):
        s += krug((x, y), r, ROZE_0, ROZE, 2.5)
    s += '</g>'
    # mleko
    s += put("M60,790 l14,-200 h132 l14,200 Z", "#EEF4F8", BRAON, 4) + put("M67,690 h146 l7,96 h-160 Z", BELA)
    s += put("M60,790 l14,-200 h132 l14,200 Z", "none", BRAON, 4) + put("M210,560 l-40,140", "none", ROZE, 10)
    # teg
    s += '<rect x="820" y="742" width="200" height="22" rx="10" fill="%s" stroke="%s" stroke-width="4"/>' % (SIVA, "#66789A")
    for x in (820, 990):
        s += '<rect x="%g" y="700" width="40" height="106" rx="14" fill="%s" stroke="%s" stroke-width="4"/>' % (x - 10, REZ, REZ_T)
    return svg(s)


def oa_koleno():
    """Osteoartroza: šetnja čuva zglob. Figura hoda, uvećan prikaz kolena sa istanjenom hrskavicom."""
    s = mrlja(500, 480, 440, 360, REZ_0) + mrlja(910, 360, 260, 260, ROZE_0, 1)
    s += pod(800, BEZ) + put("M0,820 Q600,780 1200,830", "none", "#E7D5B8", 30)
    s += drvo(120, 800, .9)
    # figura u hodu (profil, desno)
    def P(dx, dy): return (400 + dx * 1.2, 800 + dy * 1.2)
    p = {"glava": P(10, -440), "vrat": P(4, -395), "rame_l": P(-6, -350), "rame_d": P(6, -350), "kuk": P(0, -205),
         "koleno_l": P(-50, -110), "stopalo_l": P(-90, -14), "koleno_d": P(46, -112), "stopalo_d": P(70, -14),
         "lakat_l": P(30, -270), "saka_l": P(64, -200), "lakat_d": P(-30, -270), "saka_d": P(-44, -195)}
    s += figura(p, "lila", "teget", s=1.2, profil=True, kosa=("#B9B2B8", "kratka"))
    s += stopala((P(-90, -14)[0] - 10, 786, 1), (P(70, -14)[0], 786, 1), s=1.2)
    s += sjaj(P(46, -112), 56)
    # uvećanje kolena
    s += '<path d="M470,670 L730,500" stroke="%s" stroke-width="3" stroke-dasharray="6 6"/>' % KOZA_O
    s += krug((900, 400), 210, BELA, KOZA_O, 4)
    s += '<clipPath id="ok"><circle cx="900" cy="400" r="206"/></clipPath><g clip-path="url(#ok)">'
    s += put("M820,180 L980,180 L970,330 Q980,372 900,372 Q820,372 830,330 Z", "url(#kost)", BRAON, 5)      # butna kost
    s += put("M830,440 Q820,420 900,420 Q980,420 970,440 L960,640 L840,640 Z", "url(#kost)", BRAON, 5)      # golenjača
    s += put("M832,350 Q900,392 968,350", "none", REZ, 12) + put("M836,426 Q900,410 964,426", "none", REZ, 6)
    s += sjaj((900, 398), 70)
    s += '</g>'
    return svg(s)


def jia_dete():
    """Juvenilni idiopatski artritis: dete igra loptu, roditelj je uz njega; mekani sjaj na kolenu."""
    s = mrlja(600, 460, 500, 360, ROZE_0) + mrlja(950, 220, 200, 160, "#FDEBD3", 1)
    s += sunce((990, 190), 56) + oblak(180, 220, 1.1)
    s += pod(790, REZ_0)
    s += "".join(put("M%g,790 l6,-22 m8,22 l-2,-26 m10,26 l6,-18" % x, "none", REZ, 4) for x in (90, 380, 700, 1060))
    # roditelj
    p = stoji(360, 790, 1.2, "dole")
    p.update(lakat_d=(450, 450), saka_d=(520, 400))
    s += figura(p, "rezeda", "teget", s=1.2, kosa=("#4E3D58", "punđa"))
    s += stopala((324, 776, -1), (396, 776, 1), s=1.2)
    # dete šutira loptu
    def P(dx, dy): return (690 + dx * .8, 790 + dy * .8)
    d = {"glava": P(0, -440), "vrat": P(0, -395), "rame_l": P(-30, -350), "rame_d": P(30, -350), "kuk": P(0, -205),
         "koleno_l": P(-30, -110), "stopalo_l": P(-34, -14), "koleno_d": P(60, -140), "stopalo_d": P(130, -70),
         "lakat_l": P(-90, -300), "saka_l": P(-130, -330), "lakat_d": P(80, -300), "saka_d": P(130, -260)}
    s += figura(d, "roze", "bez", s=.9, kosa=("#7A5A4A", "kratka"))
    s += stopala((P(-34, -14)[0], P(-34, -14)[1], -1), (P(130, -70)[0], P(130, -70)[1], 1), s=.9)
    s += sjaj(P(60, -140), 40)
    # lopta
    s += krug((880, 700), 54, BELA, BRAON, 4) + put("M880,646 l0,108 M826,700 l108,0", "none", ROZE, 6)
    return svg(s)


# ---------------------------------------------------------------- scene: Podrška

def fotelja(x, y, boja, obrub, smer=1):
    return ('<rect x="%g" y="%g" width="230" height="260" rx="50" fill="%s" stroke="%s" stroke-width="4"/>' % (x - 115 - smer * 40, y - 360, boja, obrub)
            + '<rect x="%g" y="%g" width="260" height="110" rx="34" fill="%s" stroke="%s" stroke-width="4"/>' % (x - 130, y - 160, boja, obrub)
            + '<path d="M%g,%g v40 M%g,%g v40" stroke="%s" stroke-width="14" stroke-linecap="round"/>' % (x - 100, y - 50, x + 100, y - 50, BRAON))


def sedi(x, y, smer=1, s=1.0):
    """Figura sedi profilom; smer 1 gleda udesno. (x, y) je pod ispod stolice."""
    def P(dx, dy): return (x + dx * s * smer, y + dy * s)
    return {"glava": P(10, -560), "vrat": P(4, -515), "rame_l": P(-4, -480), "rame_d": P(4, -480), "kuk": P(-10, -330),
            "koleno_l": P(110, -330), "stopalo_l": P(120, -30), "koleno_d": P(120, -336), "stopalo_d": P(134, -30),
            "lakat_l": P(40, -390), "saka_l": P(110, -360), "lakat_d": P(46, -386), "saka_d": P(116, -380)}


def balon(x, y, w, h, boja, obrub, rep=1):
    """Oblačić razgovora; rep=1 rep dole levo, rep=-1 dole desno."""
    rx = x + (w * .3 if rep > 0 else w * .7)
    telo = '<rect x="%g" y="%g" width="%g" height="%g" rx="28" fill="%s" stroke="%s" stroke-width="4"/>' % (x, y, w, h, boja, obrub)
    rep_ = put("M%g,%g L%g,%g L%g,%g" % (rx - 18, y + h - 2, rx + rep * 4, y + h + 40, rx + 18, y + h - 2), boja, obrub, 4)
    pokr = '<rect x="%g" y="%g" width="44" height="8" fill="%s"/>' % (rx - 22, y + h - 9, boja)
    redovi = "".join('<rect x="%g" y="%g" width="%g" height="10" rx="5" fill="%s" opacity=".7"/>' % (x + 30, y + 28 + k * 24, w * (.75 - k * .25), obrub)
                     for k in range(2 if h < 110 else 3))
    return telo + rep_ + pokr + redovi


def podrska_razgovor():
    """Psihološki kutak: dve osobe razgovaraju u foteljama, mirna soba."""
    s = mrlja(600, 470, 500, 360, "#EFE6F7") + mrlja(300, 230, 200, 160, REZ_0, 1)
    s += pod(800, BEZ)
    s += '<ellipse cx="600" cy="812" rx="420" ry="36" fill="%s" opacity=".5"/>' % ROZE_2    # tepih
    # lampa i biljka
    s += biljka(600, 800, 1.0)
    s += fotelja(300, 800, "#D9CBEB", "#8E7AAE", 1) + fotelja(900, 800, "#BFEBDD", "#6FBFA6", -1)
    a = sedi(290, 800, 1)
    s += figura(a, "roze", "tamna", profil=True, kosa=("#7A5A4A", "duga"))
    s += stopala((a["stopalo_l"][0], a["stopalo_l"][1], 1), (a["stopalo_d"][0], a["stopalo_d"][1], 1))
    b = sedi(910, 800, -1)
    s += figura(b, "lila", "teget", profil=True, kosa=("#4E3D58", "kratka"))
    s += stopala((b["stopalo_l"][0], b["stopalo_l"][1], -1), (b["stopalo_d"][0], b["stopalo_d"][1], -1))
    # beležnica kod druge osobe
    s += '<rect x="752" y="388" width="70" height="90" rx="8" fill="%s" stroke="%s" stroke-width="3" transform="rotate(-14 787 433)"/>' % (BELA, BRAON)
    s += balon(250, 50, 230, 100, ROZE_0, ROZE, 1) + balon(700, 90, 210, 84, REZ_0, REZ_T, -1)
    return svg(s)


def podrska_vezbe():
    """Vežbe za članove: grupa radi tai-či u parku."""
    s = mrlja(600, 460, 520, 360, REZ_0) + mrlja(960, 200, 200, 160, "#FDEBD3", 1)
    s += sunce((990, 180), 52) + oblak(160, 200, 1.0)
    s += pod(800, "#DDF3EA")
    s += drvo(1080, 800, 1.0) + drvo(110, 800, .8)
    for x, maj, pan, ks, kv, sk in ((320, "lila", "teget", "#B9B2B8", "kratka", 1.08), (600, "roze", "tamna", "#7A5A4A", "punđa", 1.2), (880, "rezeda", "bez", "#4E3D58", "duga", 1.12)):
        p = stoji(x, 800, sk, "taiči")
        p["koleno_d"] = (x + 50 * sk, 800 - 110 * sk)
        p["stopalo_d"] = (x + 70 * sk, 800 - 12 * sk)
        s += senka(x, 800, 110 * sk)
        s += figura(p, maj, pan, s=sk, kosa=(ks, kv))
        s += stopala((x - 30 * sk, 800 - 12 * sk, -1), (x + 70 * sk, 800 - 12 * sk, 1), s=sk)
    return svg(s)


def podrska_kurs():
    """Kurs samopomoći: radionica za stolom, tabla sa planom od šest nedelja."""
    s = mrlja(600, 450, 520, 360, ROZE_0) + mrlja(280, 240, 220, 170, REZ_0, 1)
    s += pod(810, BEZ)
    # tabla: šest polja, četiri štiklirana
    s += '<rect x="420" y="80" width="360" height="300" rx="16" fill="%s" stroke="%s" stroke-width="6"/>' % (BELA, BRAON)
    s += '<path d="M470,380 L440,560 M730,380 L760,560" stroke="%s" stroke-width="10" stroke-linecap="round"/>' % BRAON
    for k in range(6):
        x, y = 460 + (k % 3) * 100, 120 + (k // 3) * 120
        s += '<rect x="%g" y="%g" width="80" height="90" rx="12" fill="%s" stroke="%s" stroke-width="3"/>' % (x, y, REZ_0 if k < 4 else ROZE_0, REZ_T if k < 4 else ROZE)
        if k < 4:
            s += put("M%g,%g l16,16 l30,-34" % (x + 18, y + 48), "none", REZ_T, 8)
        else:
            s += krug((x + 40, y + 45), 14, "none", ROZE, 4)
    # sto i tri osobe (pogled sa strane, iza stola)
    for x, maj, ks, kv in ((260, "rezeda", "#7A5A4A", "duga"), (600, "lila", "#B9B2B8", "kratka"), (940, "roze", "#4E3D58", "punđa")):
        g = (x, 520)
        s += linija([(x, 600), (x, 700)], 150, ODECA[maj][0], ODECA[maj][1])
        s += linija([(x - 60, 620), (x - 100, 690)], 30, ODECA[maj][0], ODECA[maj][1]) + linija([(x + 60, 620), (x + 100, 690)], 30, ODECA[maj][0], ODECA[maj][1])
        s += linija([(x, 560), g], 26, KOZA, KOZA_O)
        s += kosa_iza(g, 52, ks, kv) + krug(g, 52, ks)    # vidimo ih s leđa
    s += '<rect x="60" y="690" width="1080" height="44" rx="16" fill="%s" stroke="%s" stroke-width="4"/>' % (BEZ, BRAON)
    s += '<path d="M140,734 V810 M1060,734 V810" stroke="%s" stroke-width="16" stroke-linecap="round"/>' % BRAON
    for x in (200, 540, 880):
        s += '<rect x="%g" y="664" width="110" height="34" rx="6" fill="%s" stroke="%s" stroke-width="3" transform="rotate(-4 %g 680)"/>' % (x, BELA, BRAON, x + 55)
    s += solja(380, 694, .5, ROZE) + solja(1020, 694, .5, REZ)
    return svg(s)


# ---------------------------------------------------------------- scene: Projekti, Materijali

def posao():
    """Rad i zapošljavanje: osoba radi za stolom sa laptopom, uz šolju i biljku; kolega donosi papire."""
    s = mrlja(560, 460, 500, 360, REZ_0) + mrlja(960, 230, 200, 170, ROZE_0, 1)
    s += pod(800, BEZ)
    # sat na zidu
    s += krug((960, 210), 70, BELA, BRAON, 6) + put("M960,210 V165 M960,210 L992,226", "none", TAMNA, 7)
    # stolica
    s += '<rect x="150" y="380" width="70" height="250" rx="30" fill="%s" stroke="%s" stroke-width="4"/>' % (ODECA["rezeda"][0], ODECA["rezeda"][1])
    s += '<rect x="150" y="560" width="230" height="60" rx="26" fill="%s" stroke="%s" stroke-width="4"/>' % (ODECA["rezeda"][0], ODECA["rezeda"][1])
    s += '<path d="M265,620 V770 M200,790 H330" stroke="%s" stroke-width="14" stroke-linecap="round"/>' % BRAON
    a = sedi(270, 800, 1)
    a.update(lakat_d=(400, 470), saka_d=(470, 455), lakat_l=(390, 480), saka_l=(460, 470))
    s += figura(a, "roze", "teget", profil=True, kosa=("#7A5A4A", "punđa"))
    s += stopala((a["stopalo_l"][0], a["stopalo_l"][1], 1), (a["stopalo_d"][0], a["stopalo_d"][1], 1))
    # sto, laptop, šolja, biljka
    s += '<rect x="400" y="480" width="700" height="34" rx="12" fill="%s" stroke="%s" stroke-width="4"/>' % (BEZ, BRAON)
    s += '<path d="M450,512 V800 M1050,512 V800" stroke="%s" stroke-width="16" stroke-linecap="round"/>' % BRAON
    s += put("M560,470 L640,300 L800,300 L720,470 Z", "#DCCFE8", "#8E7AAE", 4) + krug((720, 385), 16, BELA)
    s += '<rect x="430" y="462" width="300" height="18" rx="8" fill="%s" stroke="%s" stroke-width="4"/>' % ("#C9B8DE", "#8E7AAE")
    s += solja(830, 480, .55, ROZE) + biljka(990, 482, .75)
    return svg(s)


def za_stampu():
    """Materijali za štampu: lista za pregled na podlozi, dnevnik simptoma za nedelju, listić sa QR kodom, olovka."""
    s = mrlja(600, 450, 520, 370, ROZE_0) + mrlja(240, 240, 200, 170, REZ_0, 1)
    # dnevnik simptoma: 7 kolona
    s += '<g transform="rotate(-6 820 470)"><rect x="640" y="250" width="400" height="460" rx="16" fill="%s" stroke="%s" stroke-width="5"/>' % (BELA, BRAON)
    s += '<rect x="670" y="280" width="200" height="16" rx="8" fill="%s"/>' % ROZE
    boje = [REZ_2, REZ_2, ROZE_2, "#F3A9C9", ROZE_2, REZ_2, REZ_2]
    for k in range(7):
        x = 672 + k * 50
        visina = [120, 90, 200, 260, 170, 100, 70][k]
        s += '<rect x="%g" y="%g" width="36" height="%g" rx="8" fill="%s"/>' % (x, 650 - visina, visina, boje[k])
        s += krug((x + 18, 676), 7, KOZA_O)
    s += '</g>'
    # podloga sa listom za pregled
    s += '<g transform="rotate(5 420 470)"><rect x="230" y="190" width="380" height="520" rx="22" fill="%s" stroke="%s" stroke-width="5"/>' % ("#E3C9A2", BRAON)
    s += '<rect x="262" y="236" width="316" height="450" rx="10" fill="%s" stroke="%s" stroke-width="3"/>' % (BELA, BRAON)
    s += '<rect x="350" y="170" width="140" height="50" rx="14" fill="%s" stroke="%s" stroke-width="5"/>' % (SIVA, "#66789A")
    for k in range(6):
        y = 280 + k * 66
        s += '<rect x="290" y="%g" width="36" height="36" rx="8" fill="%s" stroke="%s" stroke-width="3"/>' % (y, REZ_0, REZ_T)
        if k < 4:
            s += put("M298,%g l10,10 l18,-22" % (y + 18), "none", REZ_T, 6)
        s += '<rect x="346" y="%g" width="%g" height="14" rx="7" fill="%s"/>' % (y + 11, [190, 150, 200, 130, 170, 120][k], KOZA)
    s += '</g>'
    # listić sa QR kodom
    s += '<g transform="rotate(-12 260 700)"><rect x="140" y="560" width="220" height="280" rx="14" fill="%s" stroke="%s" stroke-width="4"/>' % (ROZE_0, ROZE)
    s += '<rect x="185" y="600" width="130" height="130" rx="6" fill="%s"/>' % BELA
    for (i, j) in ((0, 0), (0, 3), (3, 0), (1, 1), (2, 2), (3, 3), (1, 3), (2, 0), (3, 2), (0, 2)):
        s += '<rect x="%g" y="%g" width="26" height="26" fill="%s"/>' % (196 + i * 28, 611 + j * 28, TAMNA)
    s += '<rect x="185" y="750" width="130" height="14" rx="7" fill="%s"/>' % ROZE
    s += '</g>'
    # olovka
    s += '<g transform="rotate(-38 980 760)"><rect x="860" y="740" width="230" height="36" rx="8" fill="%s" stroke="%s" stroke-width="4"/>' % (REZ, REZ_T)
    s += put("M1090,740 l40,18 l-40,18 Z", BEZ, BRAON, 4) + '<rect x="840" y="740" width="30" height="36" rx="6" fill="%s" stroke="%s" stroke-width="4"/></g>' % (ROZE_2, ROZE)
    return svg(s)


def sve():
    return {"il-ra-jutro": ra_jutro(), "il-lupus-sunce": lupus_sunce(), "il-ss-krema": ss_krema(), "il-spa-ledja": spa_ledja(),
            "il-psa-koza": psa_koza(), "il-fm-umor": fm_umor(), "il-op-kost": op_kost(), "il-oa-koleno": oa_koleno(),
            "il-jia-dete": jia_dete(), "il-podrska-razgovor": podrska_razgovor(), "il-podrska-vezbe": podrska_vezbe(),
            "il-podrska-kurs": podrska_kurs(), "il-posao": posao(), "il-za-stampu": za_stampu()}


if __name__ == "__main__":
    os.makedirs(IZLAZ, exist_ok=True)
    for ime, sadrzaj in sve().items():
        with open(os.path.join(IZLAZ, ime + ".svg"), "w", encoding="utf-8") as f:
            f.write(sadrzaj)
        print(ime)
