"""Originalne ilustracije za stranice o reumatoidnom artritisu i lupusu (SVG, ORS stil).

Stil je isti kao na ilustracijama aksSpA (alati/ilustracije-spa.py) i stranica-priča (alati/ilustracije-price.py):
krem pozadina, kosti bež sa smeđim obrubom, hrskavica rezeda, zapaljenje kao roze sjaj, figure bez lica (lila).
Natpisi nisu u slikama nego u HTML-u (build.py, ILUSTRACIJE_BOLESTI), da bi radili prevod i ćirilica.

Pokretanje:  python3 alati/ilustracije-ra-lupus.py   → static/img/bolesti/ilustracije/ra-*.svg, lup-*.svg
"""
import math
import os

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IZLAZ = os.path.join(KOREN, "static", "img", "bolesti", "ilustracije")

POZ = "#FBF7F2"
KOST, KOST_S, KOST_IV = "#F6EEDF", "#E9DCC4", "#8C7253"
HRS, HRS_IV = "#BFE6DA", "#3AB89A"           # hrskavica
TECN = "#E3F4EE"                            # zglobna tečnost
OPNA, OPNA_UP = "#C9A9C0", "#F4C2DF"        # sinovijalna opna: zdrava / upaljena (panus)
ROZE, ROZE_S, ROZE_0, ROZE_2 = "#B8188A", "#E04FA8", "#FBEAF4", "#F7B6E2"
REZ, REZ_T, REZ_0 = "#3AB89A", "#1F7A63", "#E5F6F0"
SIL, SIL_IV = "#EFE3EC", "#C9A9C0"          # figure
KOSA, KOSA_IV = "#7A5C4A", "#5E4536"
TAMNA, BELA, SIVA = "#2B2330", "#FFFFFF", "#9AA4AE"
SUNCE, SUNCE_IV = "#FDD9A6", "#F5B266"
FONT = 'font-family="Arial, Helvetica, sans-serif"'


def defs(dodatno=""):
    return (f'<defs><linearGradient id="kost" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{KOST_S}"/>'
            f'<stop offset=".35" stop-color="{KOST}"/><stop offset="1" stop-color="{KOST_S}"/></linearGradient>'
            f'<radialGradient id="upala"><stop offset="0" stop-color="{ROZE_S}" stop-opacity=".75"/>'
            f'<stop offset=".55" stop-color="{ROZE_S}" stop-opacity=".28"/><stop offset="1" stop-color="{ROZE_S}" stop-opacity="0"/></radialGradient>'
            f'{dodatno}</defs>')


def svg(w, h, telo, dodatno=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'{defs(dodatno)}<rect width="{w}" height="{h}" rx="16" fill="{POZ}"/>{telo}</svg>\n')


def put(d, ispuna="none", obrub=None, sw=2.5, extra=""):
    s = f' stroke="{obrub}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"' if obrub else ""
    return f'<path d="{d}" fill="{ispuna}"{s}{extra}/>'


def krug(x, y, r, ispuna, obrub=None, sw=2.5, extra=""):
    s = f' stroke="{obrub}" stroke-width="{sw}"' if obrub else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{ispuna}"{s}{extra}/>'


def sjaj(x, y, r, jacina=1):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="url(#upala)" opacity="{jacina:g}"/>'


def oznaka(x, y, broj, boja=ROZE):
    return (f'<circle cx="{x}" cy="{y}" r="14" fill="{boja}" stroke="#fff" stroke-width="3"/>'
            f'<text x="{x}" y="{y+5.5}" text-anchor="middle" {FONT} font-size="16" font-weight="700" fill="#fff">{broj}</text>')


def pokazivac(x1, y1, x2, y2, broj, boja=ROZE):
    """Tanka linija od mesta na slici do numerisane oznake."""
    ugao = math.atan2(y1 - y2, x1 - x2)
    return (f'<path d="M{x1},{y1} L{x2 + 14*math.cos(ugao):.1f},{y2 + 14*math.sin(ugao):.1f}" stroke="{boja}" stroke-width="1.8" fill="none"/>'
            f'{krug(x1, y1, 3, boja)}{oznaka(x2, y2, broj, boja)}')


# ================================================================ KOLENO SPREDA (RA)
# Jedan zglob u okviru 200 x 320; x0, y0 pomeraju ceo zglob, s je razmera.
BUTNA = ("M74,0 V92 C74,112 50,122 46,146 C42,170 54,190 78,190 C90,190 96,183 100,176 "
         "C104,183 110,190 122,190 C146,190 158,170 154,146 C150,122 126,112 126,92 V0 Z")
GOLEN = ("M44,214 C44,204 62,200 100,200 C138,200 156,204 156,214 L154,232 C152,248 132,256 128,272 "
         "V340 H72 V272 C68,256 48,248 46,232 Z")
LISNJACA = "M150,246 C158,240 170,244 170,254 C170,262 166,266 164,272 V340 H152 V272 C148,264 144,252 150,246 Z"
KAPSULA = ("M74,{g} C{l1},{g2} {l2},150 {l3},192 C{l4},226 {l5},246 72,{d} "
           "L128,{d} C{r5},246 {r4},226 {r3},192 C{r2},150 {r1},{g2} 126,{g} Z")


def kapsula(b, g=100, d=262):
    """Zglobna čaura: b je koliko je ispupčena (otok)."""
    return KAPSULA.format(g=g, g2=g + 14, d=d, l1=74 - 30 - b, l2=28 - b, l3=30 - b, l4=32 - b, l5=46 - b,
                          r1=126 + 30 + b, r2=172 + b, r3=170 + b, r4=168 + b, r5=154 + b)


def sara(tacke, boja=KOST_S):
    return "".join(krug(x, y, r, boja) for x, y, r in tacke)


SARA_BUTNA = [(66, 150, 3), (82, 166, 2.4), (60, 172, 2), (118, 162, 3), (136, 150, 2.4), (130, 174, 2), (100, 150, 2), (88, 130, 2), (114, 134, 2.2)]
SARA_GOLEN = [(64, 222, 2.6), (86, 230, 2), (104, 220, 2.6), (124, 232, 2.2), (140, 220, 2), (96, 246, 2)]


def koleno(faza, x0=0, y0=0, s=1.0, pozadina=True, imunske=False):
    """faza: 'zdrav', 1–4 (faze RA) ili 'artroza'."""
    t = ""
    up = {"zdrav": 0, 1: .55, 2: .9, 3: .8, 4: .25, "artroza": 0}[faza]
    otok = {"zdrav": 0, 1: 6, 2: 12, 3: 10, 4: -4, "artroza": 0}[faza]
    pomak = {"zdrav": 0, 1: 0, 2: -2, 3: -6, 4: -10, "artroza": -6}[faza]   # sužavanje zglobnog prostora

    # zglobna čaura sa tečnošću
    if faza == 4:
        t += put(kapsula(otok, d=258), "#F3ECE4", OPNA, 2.5)
    elif faza in (1, 2, 3):
        t += put(kapsula(otok), OPNA_UP, ROZE_S, 2.5)
        t += put(kapsula(otok - 9), TECN if faza == 1 else "#EEE6EC", "none")
    else:
        t += put(kapsula(0), TECN, OPNA, 2.5)
        t += put(kapsula(-4), "none", "#DCC7D6", 1.5, ' stroke-dasharray="2 5"')

    # zapaljenje kao roze sjaj oko zgloba
    if up:
        for x, y, r in [(36, 190, 44), (164, 190, 44), (100, 196, 40)]:
            t += sjaj(x, y, r * (.8 + .3 * up), up)

    if faza == 4:
        return _srasli(t, up, x0, y0, s)
    # golenjača i lišnjača (pomerene naviše kad se prostor sužava)
    gt = f' transform="translate(0,{pomak})"' if pomak else ""
    t += f'<g{gt}>'
    t += put(LISNJACA, "url(#kost)", KOST_IV, 2.5)
    t += f'<clipPath id="hg{faza}"><rect x="30" y="180" width="140" height="31"/></clipPath>'
    if faza in ("zdrav", 1):
        t += f'<g clip-path="url(#hg{faza})">{put(GOLEN, HRS, HRS_IV, 13)}</g>'
    elif faza == 2:
        t += f'<g clip-path="url(#hg{faza})">{put(GOLEN, HRS, HRS_IV, 12, " stroke-dasharray=\"26 9 14 12 30 8\"")}</g>'
    elif faza == "artroza":
        t += f'<g clip-path="url(#hg{faza})">{put(GOLEN, HRS, HRS_IV, 7, " stroke-dasharray=\"40 14 18 20 60 10\"")}</g>'
    t += put(GOLEN, "url(#kost)", KOST_IV, 2.5)
    t += sara(SARA_GOLEN)
    t += '</g>'

    # butna kost sa hrskavicom na kondilima
    t += f'<clipPath id="hb{faza}"><rect x="30" y="164" width="140" height="50"/></clipPath>'
    if faza in ("zdrav", 1):
        t += f'<g clip-path="url(#hb{faza})">{put(BUTNA, HRS, HRS_IV, 13)}</g>'
    elif faza == 2:
        t += f'<g clip-path="url(#hb{faza})">{put(BUTNA, HRS, HRS_IV, 12, " stroke-dasharray=\"30 10 18 14 24 9 40\"")}</g>'
    elif faza == "artroza":
        t += f'<g clip-path="url(#hb{faza})">{put(BUTNA, HRS, HRS_IV, 7, " stroke-dasharray=\"22 18 30 26 12 16 50\"")}</g>'
    t += put(BUTNA, "url(#kost)", KOST_IV, 2.5)
    t += sara(SARA_BUTNA)

    # meniskusi u zdravom i ranom zglobu
    if faza in ("zdrav", 1):
        for d in ["M44,197 L62,197 L47,203 Z", "M156,197 L138,197 L153,203 Z"]:
            t += put(d, "#F4FBF8", HRS_IV, 1.5)

    # erozije: panus „nagriza“ ivice kosti
    if faza in (2, 3):
        er = [(50, 160, 6), (150, 158, 6), (56, 208 + pomak, 5), (146, 208 + pomak, 5)]
        if faza == 3:
            er += [(46, 140, 5), (154, 140, 5), (70, 186, 4), (130, 186, 4), (90, 204 + pomak, 4), (112, 204 + pomak, 4)]
        for x, y, r in er:
            t += krug(x, y, r, OPNA_UP, ROZE_S, 1.6)
    # faza 3: vezivno (fibrozno) tkivo u suženom prostoru
    if faza == 3:
        for x in range(60, 146, 9):
            t += put(f"M{x},{184} C{x+3},{188} {x-3},{190} {x+1},{196 + pomak}", "none", "#C9A27E", 2)
    # faza 4: kosti srasle (ankiloza)
    if faza == 4:
        t += put("M50,168 C56,184 70,190 100,190 C130,190 144,184 150,168 L152,206 C130,198 70,198 48,206 Z", "url(#kost)", None)
        t += put("M48,206 C70,198 130,198 152,206", "none", KOST_IV, 2.5)
        t += put("M50,168 C56,184 70,190 100,190 C130,190 144,184 150,168", "none", "#C9B59A", 1.8, ' stroke-dasharray="3 6"')
        t += sara([(70, 194, 2.4), (96, 196, 2), (122, 194, 2.4), (140, 186, 2)])
        # obrub sa strane gde su kosti srasle
        t += put("M46,150 C44,170 46,190 48,206", "none", KOST_IV, 2.5)
        t += put("M154,150 C156,170 154,190 152,206", "none", KOST_IV, 2.5)
    # artroza: koštani izraštaji (osteofiti) na ivicama
    if faza == "artroza":
        for d in ["M46,160 C38,166 36,176 44,180", "M154,160 C162,166 164,176 156,180",
                  "M45,208 C37,204 37,196 46,192", "M155,208 C163,204 163,196 154,192"]:
            t += put(d, KOST, KOST_IV, 2.2)

    # imunske ćelije i antitela koja napadaju zglob (samo na poređenju)
    if imunske:
        for x, y, r in [(30, 112, 0), (176, 104, 30), (22, 150, -20)]:
            t += f'<g transform="translate({x},{y}) rotate({r})">{put("M0,10 V0 M0,0 L-6,-8 M0,0 L6,-8", "none", REZ_T, 3)}</g>'
        t += krug(170, 140, 9, "#E8DDF2", "#A996C2", 2) + krug(172, 138, 3.5, "#A996C2")

    if s != 1 or x0 or y0:
        t = f'<g transform="translate({x0},{y0}) scale({s})">{t}</g>'
    return t


SRASLA = ("M74,0 V92 C74,112 50,122 46,146 C43,166 45,186 46,204 L46,222 C48,244 68,256 72,272 V340 H128 V272 "
          "C132,256 152,244 154,222 L154,204 C155,186 157,166 154,146 C150,122 126,112 126,92 V0 Z")


def _srasli(t, up, x0, y0, s):
    """Faza 4: butna kost i golenjača srasle u jednu (ankiloza), čaura smanjena, zapaljenje slabije."""
    t += put(LISNJACA.replace("M150,246", "M150,236").replace("C158,240 170,244 170,254 C170,262 166,266 164,272", "C158,230 170,234 170,244 C170,252 166,256 164,262"), "url(#kost)", KOST_IV, 2.5)
    t += put(SRASLA, "url(#kost)", KOST_IV, 2.5)
    t += put("M50,184 C64,196 82,190 100,182 C118,190 136,196 150,184", "none", "#CDB79A", 2, ' stroke-dasharray="3 6"')
    t += sara(SARA_BUTNA + [(70, 214, 2.6), (96, 222, 2), (122, 212, 2.6), (138, 226, 2), (84, 240, 2)])
    if s != 1 or x0 or y0:
        t = f'<g transform="translate({x0},{y0}) scale({s})">{t}</g>'
    return t


def ra_faza(faza):
    return svg(200, 320, f'<g transform="translate(0,-6)">{koleno(faza)}</g>')


def ra_poredjenje():
    """Zdrav zglob (levo) i zglob sa RA (desno), sa numerisanim oznakama za legendu u HTML-u."""
    t = koleno("zdrav", 20, 14, .95) + koleno(2, 260, 14, .95, imunske=True)
    t += f'<path d="M230,40 V300" stroke="#E5D9CC" stroke-width="2" stroke-dasharray="4 6"/>'
    # 1 hrskavica, 2 sinovijalna opna, 3 tečnost (zdrav, rezeda); 4 upaljena opna, 5 erozije, 6 imunske ćelije (RA, roze)
    t += pokazivac(74, 187, 36, 290, "1", REZ_T)
    t += pokazivac(48, 160, 30, 60, "2", REZ_T)
    t += pokazivac(170, 204, 204, 290, "3", REZ_T)
    t += pokazivac(280, 200, 252, 290, "4", ROZE)
    t += pokazivac(307, 166, 300, 36, "5", ROZE)
    t += pokazivac(422, 147, 446, 290, "6", ROZE)
    return svg(470, 320, t)


def ra_artroza():
    t = koleno("artroza")
    return svg(200, 320, f'<g transform="translate(0,-6)">{t}</g>')



# ================================================================ IKONE (160 x 160): simptomi, dijagnoza, lečenje, uzroci, zaštita od sunca
def ikona(telo):
    return svg(160, 160, telo)


def saka(x=0, y=0, s=1, zglobovi=False, prsti_boja=None):
    """Šaka spreda (dlan), lila, bez detalja; zglobovi = roze sjaj na korenu prstiju."""
    t = ""
    for i, (fx, vis) in enumerate([(56, 46), (70, 54), (84, 52), (98, 42)]):
        t += f'<rect x="{fx}" y="{84 - vis}" width="13" height="{vis + 14}" rx="6.5" fill="{SIL}" stroke="{SIL_IV}" stroke-width="2.5"/>'
        if prsti_boja:
            t += f'<rect x="{fx + 1.5}" y="{84 - vis + 1.5}" width="10" height="16" rx="5" fill="{prsti_boja}"/>'
    t += f'<rect x="44" y="80" width="13" height="40" rx="6.5" transform="rotate(-38 50 112)" fill="{SIL}" stroke="{SIL_IV}" stroke-width="2.5"/>'
    t += put("M54,80 H110 C114,80 114,84 114,88 V112 C114,128 104,138 88,138 H76 C62,138 54,128 54,114 Z", SIL, SIL_IV)
    t += f'<rect x="68" y="134" width="34" height="22" fill="{SIL}" stroke="{SIL_IV}" stroke-width="2.5"/>'
    t += put("M57,84 H111", "none", SIL, 4)
    if zglobovi:
        for fx, fy in [(62, 70), (76, 64), (90, 66), (104, 74), (62, 46), (76, 38)]:
            t += sjaj(fx, fy, 15)
    if s != 1 or x or y:
        t = f'<g transform="translate({x},{y}) scale({s})">{t}</g>'
    return t


def figura(x, y, s=1, odeca=("#BFEBDD", "#6FBFA6"), ruke=None):
    """Jednostavna figura bez lica (glava, trup, noge); ruke: lista (rame, šaka)."""
    t = krug(0, -78, 13, SIL, SIL_IV, 2.5)
    for a, b in ruke or [((-12, -54), (-26, -20)), ((12, -54), (26, -20))]:
        t += put(f"M{a[0]},{a[1]} L{b[0]},{b[1]}", "none", odeca[1], 11) + put(f"M{a[0]},{a[1]} L{b[0]},{b[1]}", "none", odeca[0], 6)
        t += krug(b[0], b[1], 5, SIL, SIL_IV, 2)
    t += put("M-14,-62 H14 C18,-62 20,-58 20,-54 L18,-10 H-18 L-20,-54 C-20,-58 -18,-62 -14,-62 Z", odeca[0], odeca[1])
    t += put("M-9,-10 L-11,40 M9,-10 L11,40", "none", "#66789A", 13) + put("M-9,-10 L-11,40 M9,-10 L11,40", "none", "#8C9BB5", 8)
    return f'<g transform="translate({x},{y}) scale({s})">{t}</g>'


def sunce(x, y, r=16, zraci=8):
    t = ""
    for k in range(zraci):
        u = 2 * math.pi * k / zraci
        t += put(f"M{x + (r+6)*math.cos(u):.1f},{y + (r+6)*math.sin(u):.1f} L{x + (r+14)*math.cos(u):.1f},{y + (r+14)*math.sin(u):.1f}", "none", SUNCE_IV, 4)
    return t + krug(x, y, r, SUNCE, SUNCE_IV, 3)


def sat(x, y, r, od=None, do=None):
    t = krug(x, y, r, BELA, KOST_IV, 3)
    if od is not None:
        a1, a2 = math.radians(od * 30 - 90), math.radians(do * 30 - 90)
        t += put(f"M{x},{y} L{x + r*.86*math.cos(a1):.1f},{y + r*.86*math.sin(a1):.1f} A{r*.86:.1f},{r*.86:.1f} 0 0 1 {x + r*.86*math.cos(a2):.1f},{y + r*.86*math.sin(a2):.1f} Z", SUNCE)
    for k in range(12):
        u = math.radians(k * 30)
        t += put(f"M{x + r*.78*math.sin(u):.1f},{y - r*.78*math.cos(u):.1f} L{x + r*.9*math.sin(u):.1f},{y - r*.9*math.cos(u):.1f}", "none", KOST_IV, 2)
    return t


def ik_ra_otok():
    return ikona(put("M20,140 C40,120 120,120 140,140", "none", "#EADFD0", 3) + saka(zglobovi=True))


def ik_ra_jutro():
    t = sunce(118, 112, 18) + f'<path d="M0,124 H160 V144 A16,16 0 0 1 144,160 H16 A16,16 0 0 1 0,144 Z" fill="{REZ_0}"/>'
    t += sat(66, 66, 40) + put("M66,66 V40 M66,66 L84,74", "none", TAMNA, 4)
    t += put("M66,26 A40,40 0 0 1 104,54", "none", ROZE, 6)   # pola sata i više
    return ikona(t)


def ik_ra_stopalo():
    t = put("M30,96 C30,70 44,52 60,52 C74,52 80,66 84,80 C90,96 104,100 120,102 C136,104 144,112 140,122 C136,130 122,130 100,130 H44 C34,130 30,116 30,96 Z", SIL, SIL_IV)
    t += put("M20,136 H146", "none", "#D9C8B4", 3)
    for x, r in [(48, 7), (72, 5), (98, 6), (124, 5)]:
        t += f'<ellipse cx="{x}" cy="{136}" rx="{r+2}" ry="{r}" fill="#E9DCC4" stroke="{KOST_IV}" stroke-width="2"/>'
    t += sjaj(118, 112, 22) + sjaj(52, 116, 18, .7)
    return ikona(t)


def ik_ra_umor():
    t = f'<rect x="28" y="56" width="92" height="50" rx="10" fill="{BELA}" stroke="{KOST_IV}" stroke-width="3.5"/>'
    t += f'<rect x="120" y="70" width="10" height="22" rx="3" fill="{KOST_IV}"/>'
    t += f'<rect x="36" y="64" width="18" height="34" rx="4" fill="{ROZE_S}"/>'
    t += f'<text x="104" y="44" {FONT} font-size="22" font-weight="700" fill="{SIL_IV}">z</text><text x="120" y="30" {FONT} font-size="16" font-weight="700" fill="{SIL_IV}">z</text>'
    return ikona(t)


def ik_ra_krv():
    t = f'<rect x="30" y="122" width="100" height="14" rx="4" fill="{KOST_S}" stroke="{KOST_IV}" stroke-width="2.5"/>'
    for x, nivo in [(46, 70), (72, 62), (98, 78)]:
        t += f'<rect x="{x}" y="30" width="18" height="98" rx="9" fill="{BELA}" stroke="{KOST_IV}" stroke-width="2.5"/>'
        t += put(f"M{x+2.5},{nivo} H{x+15.5} V119 A6.5,6.5 0 0 1 {x+2.5},119 Z", ROZE_S)
        t += f'<rect x="{x-2}" y="24" width="22" height="12" rx="3" fill="{["#B8188A", "#3AB89A", "#A996C2"][(x-46)//26]}"/>'
    return ikona(t)


def antitelo(x, y, r=0, s=1, boja=REZ_T):
    return f'<g transform="translate({x},{y}) rotate({r}) scale({s})">{put("M0,14 V0 M0,0 L-9,-11 M0,0 L9,-11", "none", boja, 4.5)}</g>'


def ik_ra_antitela():
    t = krug(80, 84, 26, "#E8DDF2", "#A996C2", 3) + krug(84, 80, 10, "#A996C2")
    for x, y, r in [(36, 44, -30), (124, 46, 30), (30, 112, -120), (128, 118, 130), (80, 28, 0), (80, 138, 180)]:
        t += antitelo(x, y, r)
    return ikona(t)


def ik_ra_ultrazvuk():
    t = f'<rect x="24" y="14" width="112" height="70" rx="8" fill="{TAMNA}"/>'
    t += put("M80,24 L46,76 A56,56 0 0 0 114,76 Z", "#4D4257")
    for k in range(3):
        t += put(f"M{62+k*6},{66-k*12} Q80,{76-k*12} {98-k*6},{66-k*12}", "none", "#BDB2C6", 2)
    t += sjaj(80, 62, 14)
    t += put("M20,140 C50,128 110,128 140,140 V146 A14,14 0 0 1 126,160 H34 A14,14 0 0 1 20,146 Z", SIL, SIL_IV)
    t += sjaj(80, 140, 18)
    t += put("M66,128 L70,100 C70,96 74,94 80,94 C86,94 90,96 90,100 L94,128 Z", KOST_S, KOST_IV)
    t += put("M80,94 V84", "none", SIVA, 3)
    return ikona(t)


def ik_ra_rendgen():
    t = f'<rect x="28" y="16" width="104" height="128" rx="8" fill="#3E3647"/>'
    kost = "#E6E1EA"
    for fx, vis in [(56, 44), (70, 52), (84, 50), (98, 40)]:
        for k, h in enumerate([vis * .34, vis * .3, vis * .26]):
            y0 = 92 - sum([vis * .34, vis * .3, vis * .26][:k + 1]) - k * 3
            t += f'<rect x="{fx+2}" y="{y0:.1f}" width="8" height="{h:.1f}" rx="4" fill="{kost}"/>'
        t += f'<rect x="{fx+2}" y="94" width="8" height="26" rx="4" fill="{kost}"/>'
    t += f'<rect x="38" y="96" width="8" height="22" rx="4" transform="rotate(-38 42 110)" fill="{kost}"/>'
    t += f'<rect x="56" y="122" width="50" height="14" rx="6" fill="{kost}"/>'
    t += sjaj(66, 92, 12) + sjaj(80, 92, 12)
    return ikona(t)


def ik_ra_tablete():
    t = f'<rect x="76" y="34" width="62" height="64" rx="8" fill="{BELA}" stroke="{KOST_IV}" stroke-width="3"/>'
    t += f'<rect x="76" y="34" width="62" height="16" rx="6" fill="{REZ}"/>'
    for i in range(7):
        x, y = 84 + (i % 4) * 13, 58 + (i // 4) * 16
        t += f'<rect x="{x}" y="{y}" width="9" height="9" rx="2" fill="{ROZE_S if i == 4 else "#E9DCC4"}"/>'
    t += f'<g transform="rotate(-35 50 104)"><rect x="22" y="92" width="56" height="24" rx="12" fill="{BELA}" stroke="{KOST_IV}" stroke-width="3"/><path d="M50,92 V116 H34 A12,12 0 0 1 34,92 Z" fill="{ROZE_2}"/></g>'
    t += krug(92, 128, 13, "#FFF6D9", KOST_IV, 3) + put("M83,128 H101", "none", KOST_IV, 2.5)
    return ikona(t)


def ik_ra_injekcija():
    t = f'<g transform="rotate(-40 80 80)"><rect x="20" y="66" width="100" height="28" rx="12" fill="{BELA}" stroke="{KOST_IV}" stroke-width="3"/>'
    t += f'<rect x="54" y="72" width="34" height="16" rx="4" fill="{REZ_0}" stroke="{REZ}" stroke-width="2"/>'
    t += f'<rect x="120" y="70" width="16" height="20" rx="5" fill="{ROZE}"/><rect x="8" y="72" width="14" height="16" rx="4" fill="{SIVA}"/></g>'
    return ikona(t)


def ik_ra_vezbe():
    t = put("M24,148 H136", "none", "#EADFD0", 3)
    t += put("M36,30 C60,14 100,14 124,30", "none", ROZE_S, 5)
    t += figura(80, 108, 1, ruke=[((-12, -54), (-40, -80)), ((12, -54), (40, -80))])
    return ikona(t)


def ik_ra_pomagala():
    t = put("M30,60 H90 V118 C90,130 82,138 70,138 H50 C38,138 30,130 30,118 Z", BELA, KOST_IV, 3)
    t += put("M90,72 H104 C116,72 120,82 120,92 C120,104 112,112 100,112 H90", "none", REZ, 12)
    t += put("M44,46 C44,38 50,38 50,30 M60,46 C60,38 66,38 66,30 M76,46 C76,38 82,38 82,30", "none", SIL_IV, 2.5)
    t += f'<g transform="translate(-14,6) rotate(18 132 90)"><rect x="124" y="84" width="18" height="58" rx="9" fill="{REZ}"/><rect x="130" y="40" width="6" height="46" rx="3" fill="{SIVA}"/><ellipse cx="133" cy="34" rx="10" ry="14" fill="{SIVA}"/></g>'
    return ikona(t)


def ik_lup_nasledje():
    t = ""
    for k in range(9):
        y = 22 + k * 15
        dx = 30 * math.sin(k * .7)
        t += put(f"M{80-dx:.1f},{y} L{80+dx:.1f},{y}", "none", "#D9C8B4", 3)
        t += krug(80 - dx, y, 6, ROZE_S) + krug(80 + dx, y, 6, REZ)
    return ikona(t)


def ik_lup_hormoni():
    t = krug(80, 64, 32, ROZE_0, ROZE, 7) + put("M80,96 V140 M62,120 H98", "none", ROZE, 7)
    return ikona(t)


def ik_lup_uv():
    t = sunce(80, 70, 30, 12)
    t += f'<text x="80" y="78" text-anchor="middle" {FONT} font-size="22" font-weight="700" fill="{KOST_IV}">UV</text>'
    t += put("M40,124 l-8,14 M80,124 l0,16 M120,124 l8,14", "none", SUNCE_IV, 4)
    return ikona(t)


def ik_lup_virus():
    t = ""
    for k in range(10):
        u = 2 * math.pi * k / 10
        t += put(f"M{80+30*math.cos(u):.1f},{80+30*math.sin(u):.1f} L{80+44*math.cos(u):.1f},{80+44*math.sin(u):.1f}", "none", "#A996C2", 4)
        t += krug(80 + 46 * math.cos(u), 80 + 46 * math.sin(u), 6, "#E8DDF2", "#A996C2", 2.5)
    t += krug(80, 80, 32, "#E8DDF2", "#A996C2", 3) + krug(70, 74, 7, "#CDB8E0") + krug(92, 90, 5, "#CDB8E0")
    return ikona(t)


def ik_lup_pusenje():
    t = f'<rect x="20" y="94" width="104" height="18" rx="3" fill="{BELA}" stroke="{KOST_IV}" stroke-width="3"/>'
    t += f'<rect x="20" y="94" width="30" height="18" rx="3" fill="#E9B98A" stroke="{KOST_IV}" stroke-width="3"/>'
    t += f'<rect x="124" y="94" width="12" height="18" rx="3" fill="{ROZE_S}"/>'
    t += put("M130,86 C120,72 140,62 130,48 C122,36 138,28 132,16", "none", SIVA, 4)
    return ikona(t)


def ik_lup_krema():
    t = put("M50,30 H110 L100,130 C100,136 96,138 90,138 H70 C64,138 60,136 60,130 Z", BELA, KOST_IV, 3)
    t += f'<rect x="64" y="138" width="32" height="12" rx="3" fill="{REZ}"/>'
    t += sunce(80, 64, 10, 8)
    t += f'<text x="80" y="112" text-anchor="middle" {FONT} font-size="26" font-weight="700" fill="{ROZE}">50</text>'
    return ikona(t)


def ik_lup_sesir():
    t = sunce(128, 32, 11, 8)
    t += f'<ellipse cx="76" cy="104" rx="64" ry="18" fill="{KOST}" stroke="{KOST_IV}" stroke-width="3"/>'
    t += put("M42,102 C42,60 56,48 76,48 C96,48 110,60 110,102 Z", KOST, KOST_IV, 3)
    t += put("M44,88 H108 V100 C92,104 60,104 44,100 Z", ROZE)
    return ikona(t)


def ik_lup_odeca():
    t = put("M58,26 L80,36 L102,26 L134,44 L148,118 L128,122 L116,72 L114,140 H46 L44,72 L32,122 L12,118 L26,44 Z", "#BFEBDD", "#6FBFA6", 3)
    t += put("M66,30 C70,42 90,42 94,30", "none", "#6FBFA6", 3)
    return ikona(t)


def ik_lup_sat():
    t = sat(80, 82, 56, 11, 16) + put("M80,82 V40 M80,82 L104,96", "none", TAMNA, 4)
    t += krug(80, 82, 4, TAMNA)
    return ikona(t)


# ================================================================ LUPUS: oblici kožnog lupusa (240 x 240)
def osip(x, y, r, n=7, boja=ROZE_S):
    t = f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.8:.1f}" fill="{boja}" opacity=".35"/>'
    for k in range(n):
        u = k * 2.4
        t += krug(x + r * .6 * math.cos(u) * ((k % 3) / 3 + .3), y + r * .5 * math.sin(u) * ((k % 2) / 2 + .4), 2.2, boja, extra=' opacity=".7"')
    return t


def lup_akutni():
    t = put("M120,28 C78,28 62,58 62,96 C62,126 70,150 80,166 L160,166 C170,150 178,126 178,96 C178,58 162,28 120,28 Z", KOSA, KOSA_IV)
    t += put("M98,170 H142 V196 H98 Z", SIL, SIL_IV)
    t += put("M40,240 C44,206 70,192 98,190 H142 C170,192 196,206 200,240 Z", "#F7C9E6", "#D58BBE")
    t += put("M120,46 C92,46 78,72 78,104 C78,140 98,170 120,170 C142,170 162,140 162,104 C162,72 148,46 120,46 Z", SIL, SIL_IV)
    t += put("M120,46 C100,46 86,56 82,74 C100,72 116,62 124,48 Z", KOSA, KOSA_IV, 2)
    t += put("M76,100 C70,100 70,116 78,118 M164,100 C170,100 170,116 162,118", SIL, SIL_IV, 2.5)
    # leptir-osip preko obraza i korena nosa
    t += put("M120,108 C112,96 94,94 90,106 C86,120 100,132 114,126 C118,124 120,118 120,114 C120,118 122,124 126,126 C140,132 154,120 150,106 C146,94 128,96 120,108 Z", ROZE_S, None, extra=' opacity=".45"')
    for x, y in [(98, 108), (104, 118), (110, 110), (96, 118), (142, 108), (136, 118), (130, 110), (144, 118), (120, 112)]:
        t += krug(x, y, 2.4, ROZE, extra=' opacity=".6"')
    t += put("M120,104 C118,116 116,124 121,128", "none", "#C9A9C0", 2)
    t += sunce(206, 36, 12, 8)
    return svg(240, 240, t)


def prsten(x, y, r):
    return (krug(x, y, r, ROZE_S, extra=' opacity=".18"') + krug(x, y, r * .78, "none", ROZE_S, r * .32, ' opacity=".55"')
            + krug(x, y, r * .45, "#F7E4EE"))


def lup_subakutni():
    t = sunce(34, 34, 12, 8) + put("M34,62 L52,96 M58,48 L84,70", "none", SUNCE_IV, 3, ' stroke-dasharray="4 6"')
    t += put("M20,240 C20,196 40,168 76,160 C92,156 102,148 104,132 H136 C138,148 148,156 164,160 C200,168 220,196 220,240 Z", SIL, SIL_IV)
    t += put("M120,58 C100,58 90,74 90,94 C90,118 102,136 120,136 C138,136 150,118 150,94 C150,74 140,58 120,58 Z", KOSA, KOSA_IV)
    t += krug(120, 56, 16, KOSA, KOSA_IV, 2.5)
    for x, y, r in [(70, 186, 15), (104, 200, 10), (156, 190, 16), (188, 214, 11), (130, 226, 12), (52, 220, 10)]:
        t += prsten(x, y, r)
    return svg(240, 240, t)


def disk_promena(x, y, r):
    return (krug(x, y, r, "#E99BC8", ROZE, 2.5) + krug(x, y, r * .55, "#F6ECF0")
            + "".join(krug(x + r * .7 * math.cos(u), y + r * .7 * math.sin(u), 1.6, "#9C1474") for u in (0.3, 1.9, 3.6, 5.0)))


def lup_diskoidni():
    t = put("M40,240 C44,206 70,192 98,190 H142 C170,192 196,206 200,240 Z", "#DCCFE8", "#A996C2")
    t += put("M100,150 H140 V196 H100 Z", SIL, SIL_IV)
    t += put("M120,30 C86,30 70,56 70,92 C70,126 90,158 120,158 C150,158 170,126 170,92 C170,56 154,30 120,30 Z", KOSA, KOSA_IV)
    # mesto bez kose (ožiljna alopecija)
    t += krug(140, 66, 17, SIL, ROZE, 2.5) + krug(140, 66, 9, "#F6ECF0")
    t += put("M64,92 C56,92 56,114 66,116 M176,92 C184,92 184,114 174,116", SIL, SIL_IV, 2.5)
    t += disk_promena(112, 178, 11) + disk_promena(176, 104, 7)
    return svg(240, 240, t)


# ================================================================ LUPUS: najčešći simptomi na telu (300 x 440)
def lup_telo():
    t = krug(150, 52, 30, SIL, SIL_IV, 2)
    t += put("M121,58 C116,30 132,20 150,20 C168,20 184,30 179,58 C176,44 166,36 150,36 C134,36 124,44 121,58 Z", KOSA, KOSA_IV, 2)
    t += put("M138,80 H162 V94 C190,96 212,104 220,124 L240,214 C244,228 232,234 226,222 L204,140 L202,226 "
             "L198,318 L190,404 C188,418 172,418 172,404 L166,300 L150,250 L134,300 L128,404 C128,418 112,418 110,404 "
             "L102,318 L98,226 L96,140 L74,222 C68,234 56,228 60,214 L80,124 C88,104 110,96 138,94 Z", SIL, SIL_IV, 2)
    # leptir-osip
    t += put("M150,60 C144,52 134,52 133,60 C132,68 142,72 148,68 Z M150,60 C156,52 166,52 167,60 C168,68 158,72 152,68 Z", ROZE_S, extra=' opacity=".7"')
    # pluća / maramica
    t += put("M134,112 C122,116 118,150 124,170 C130,172 140,168 142,160 V116 Z M166,112 C178,116 182,150 176,170 C170,172 160,168 158,160 V116 Z", "#F7D3E8", ROZE_S, 1.6)
    # bubrezi
    t += put("M134,192 C126,192 124,210 132,214 C138,216 140,206 138,200 Z M166,192 C174,192 176,210 168,214 C162,216 160,206 162,200 Z", "#E99BC8", ROZE, 1.5)
    # zglobovi (ručja, kolena) i otok skočnih zglobova
    for x, y, r in [(68, 222, 14), (232, 222, 14), (126, 322, 14), (174, 322, 14), (120, 398, 12), (180, 398, 12)]:
        t += sjaj(x, y, r)
    # prsti: bledi i plavkasti (Rejnoov fenomen)
    t += put("M224,222 C228,232 236,238 240,226", "none", "#B9C8E8", 6)
    # kap krvi
    t += put("M86,166 C86,166 76,178 76,184 C76,190 81,194 86,194 C91,194 96,190 96,184 C96,178 86,166 86,166 Z", ROZE, None)
    # oznake: 1 umor i temperatura, 2 zglobovi, 3 leptir, 4 usta i kosa, 5 Rejno, 6 grudi, 7 bubrezi i otoci, 8 krv
    t += pokazivac(176, 40, 268, 34, "1")
    t += pokazivac(133, 26, 30, 30, "4")
    t += pokazivac(140, 62, 30, 80, "3")
    t += pokazivac(176, 140, 268, 120, "6")
    t += pokazivac(168, 204, 268, 196, "7")
    t += pokazivac(238, 228, 268, 270, "5")
    t += pokazivac(126, 322, 30, 330, "2")
    t += pokazivac(80, 180, 30, 200, "8")
    return svg(300, 440, t)


IKONE = {
    "ra-ik-otok": ik_ra_otok, "ra-ik-jutro": ik_ra_jutro, "ra-ik-stopalo": ik_ra_stopalo, "ra-ik-umor": ik_ra_umor,
    "ra-ik-krv": ik_ra_krv, "ra-ik-antitela": ik_ra_antitela, "ra-ik-ultrazvuk": ik_ra_ultrazvuk, "ra-ik-rendgen": ik_ra_rendgen,
    "ra-ik-tablete": ik_ra_tablete, "ra-ik-injekcija": ik_ra_injekcija, "ra-ik-vezbe": ik_ra_vezbe, "ra-ik-pomagala": ik_ra_pomagala,
    "lup-ik-nasledje": ik_lup_nasledje, "lup-ik-hormoni": ik_lup_hormoni, "lup-ik-uv": ik_lup_uv, "lup-ik-virus": ik_lup_virus,
    "lup-ik-pusenje": ik_lup_pusenje, "lup-ik-krema": ik_lup_krema, "lup-ik-sesir": ik_lup_sesir, "lup-ik-odeca": ik_lup_odeca,
    "lup-ik-sat": ik_lup_sat,
}


if __name__ == "__main__":
    os.makedirs(IZLAZ, exist_ok=True)
    fajlovi = {f"ra-faza-{i}.svg": ra_faza(f) for i, f in enumerate(["zdrav", 1, 2, 3, 4])}
    fajlovi["ra-poredjenje.svg"] = ra_poredjenje()
    fajlovi["ra-artroza.svg"] = ra_artroza()
    fajlovi.update({"lup-akutni.svg": lup_akutni(), "lup-subakutni.svg": lup_subakutni(),
                    "lup-diskoidni.svg": lup_diskoidni(), "lup-telo.svg": lup_telo()})
    fajlovi.update({k + ".svg": f() for k, f in IKONE.items()})
    for ime, s in fajlovi.items():
        open(os.path.join(IZLAZ, ime), "w", encoding="utf-8").write(s)
    print("Napravljeno:", ", ".join(fajlovi))
