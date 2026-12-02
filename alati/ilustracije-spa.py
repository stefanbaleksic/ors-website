"""Originalne ilustracije za stranicu o aksijalnom spondiloartritisu (SVG, boje ORS).

Pokretanje: python3 alati/ilustracije-spa.py  -> static/img/bolesti/ilustracije/*.svg
Natpisi nisu u slikama nego u HTML-u (build.py), da bi radili prevod i ćirilica.
"""
import os

IZLAZ = os.path.join(os.path.dirname(__file__), "..", "static", "img", "bolesti", "ilustracije")

KOST = "#F6EEDF"
KOST_SENKA = "#E9DCC4"
KOST_IVICA = "#8C7253"
DISK = "#BFE6DA"
DISK_IVICA = "#3AB89A"
ROZE = "#B8188A"
ROZE_SV = "#E04FA8"
REZEDA = "#3AB89A"
REZEDA_T = "#1F7A63"
POZADINA = "#FBF7F2"

DEFS = f"""<defs>
<linearGradient id="kost" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{KOST_SENKA}"/><stop offset=".35" stop-color="{KOST}"/><stop offset="1" stop-color="{KOST_SENKA}"/></linearGradient>
<radialGradient id="upala"><stop offset="0" stop-color="{ROZE_SV}" stop-opacity=".75"/><stop offset=".55" stop-color="{ROZE_SV}" stop-opacity=".28"/><stop offset="1" stop-color="{ROZE_SV}" stop-opacity="0"/></radialGradient>
</defs>"""


def svg(w, h, telo, bez_pozadine=False):
    poz = "" if bez_pozadine else f'<rect width="{w}" height="{h}" rx="16" fill="{POZADINA}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'{DEFS}{poz}{telo}</svg>\n')


# ------------------------------------------------------------ 1. tok bolesti: bočni prikaz 3 pršljena
def prsljen(x, y, ivica_upala=False, srasli_nastavak=False):
    """Telo pršljena (levo, prednja strana) i zadnji luk sa trnastim nastavkom (desno)."""
    telo = (f'<path d="M{x+6},{y} H{x+104} Q{x+112},{y} {x+112},{y+8} V{y+62} Q{x+112},{y+70} {x+104},{y+70} '
            f'H{x+6} Q{x-2},{y+70} {x-2},{y+62} V{y+8} Q{x-2},{y} {x+6},{y} Z" fill="url(#kost)" stroke="{KOST_IVICA}" stroke-width="2.5"/>')
    sara = "".join(f'<circle cx="{x+cx}" cy="{y+cy}" r="{r}" fill="{KOST_SENKA}"/>'
                   for cx, cy, r in [(28, 22, 3), (52, 40, 2.5), (78, 26, 3), (40, 54, 2), (90, 50, 2.5), (66, 58, 2)])
    luk = (f'<path d="M{x+112},{y+16} L{x+140},{y+12} Q{x+152},{y+10} {x+160},{y+20} L{x+196},{y+46} '
           f'Q{x+204},{y+54} {x+196},{y+60} L{x+160},{y+52} Q{x+150},{y+54} {x+142},{y+46} L{x+112},{y+44} Z" '
           f'fill="url(#kost)" stroke="{KOST_IVICA}" stroke-width="2.5" stroke-linejoin="round"/>')
    # zglobni nastavak (fasetni zglob) gore
    faseta = (f'<path d="M{x+132},{y+14} Q{x+136},{y} {x+148},{y} Q{x+158},{y+2} {x+156},{y+14}" '
              f'fill="url(#kost)" stroke="{KOST_IVICA}" stroke-width="2.5" stroke-linejoin="round"/>')
    return faseta + luk + telo + sara


def disk(x, y, visina=12, tanji=False):
    boja, iv = (DISK, DISK_IVICA) if not tanji else ("#DCE7E2", "#9DB8AE")
    return (f'<rect x="{x+2}" y="{y}" width="{106}" height="{visina}" rx="{visina/2}" fill="{boja}" stroke="{iv}" stroke-width="2"/>')


def kicma_panel(stanje):
    x0, ys = 34, [30, 124, 218]
    t = ""
    if stanje == "srastanje":
        # srasli zadnji lukovi: koštani stub iza tela pršljenova
        t += (f'<rect x="{x0+128}" y="{ys[0]+4}" width="30" height="{ys[2]-ys[0]+48}" rx="14" fill="url(#kost)" '
              f'stroke="{KOST_IVICA}" stroke-width="2.5"/>')
    for i, y in enumerate(ys):
        t += prsljen(x0, y)
        if i < 2 and stanje != "srastanje":
            t += disk(x0, y + 76, 13)
    if stanje == "upala":
        for y in [100, 194]:
            t += f'<circle cx="{x0}" cy="{y+6}" r="30" fill="url(#upala)"/>'
            t += f'<circle cx="{x0+110}" cy="{y+6}" r="22" fill="url(#upala)"/>'
        for y in [124, 218]:
            t += f'<circle cx="{x0+146}" cy="{y+4}" r="20" fill="url(#upala)"/>'
    if stanje == "srastanje":
        # tela pršljenova srasla u jedan blok sa blagim ispupčenjima na mestu diskova („bambusova kičma“)
        L, R, g, d = x0 - 2, x0 + 112, ys[0], ys[2] + 70
        put = (f"M{L+8},{g} H{R-8} Q{R},{g} {R},{g+8} V{g+60} C{R+7},{g+68} {R+7},{g+86} {R},{g+94} V{g+154} "
               f"C{R+7},{g+162} {R+7},{g+180} {R},{g+188} V{d-8} Q{R},{d} {R-8},{d} H{L+8} Q{L},{d} {L},{d-8} V{g+188} "
               f"C{L-7},{g+180} {L-7},{g+162} {L},{g+154} V{g+94} C{L-7},{g+86} {L-7},{g+68} {L},{g+60} V{g+8} Q{L},{g} {L+8},{g} Z")
        t += f'<path d="{put}" fill="url(#kost)" stroke="{KOST_IVICA}" stroke-width="2.5" stroke-linejoin="round"/>'
        for y in [100, 194]:
            # ostatak diska, stanjen i delimično okoštao
            t += f'<rect x="{x0+12}" y="{y+2}" width="86" height="7" rx="3.5" fill="#DCE7E2" stroke="#9DB8AE" stroke-width="1.5"/>'
        for cx, cy, r in [(28, 22, 3), (52, 40, 2.5), (78, 26, 3), (40, 54, 2), (90, 50, 2.5)]:
            for y in ys:
                t += f'<circle cx="{x0+cx}" cy="{y+cy}" r="{r}" fill="{KOST_SENKA}"/>'
    return svg(260, 320, t)


# ------------------------------------------------------------ 2. karlica i krsno-bedreni zglobovi (pogled spreda)
def karlica():
    t = ""
    # dva lumbalna pršljena iznad krsne kosti
    for i, y in enumerate([18, 62]):
        t += f'<rect x="168" y="{y}" width="84" height="36" rx="9" fill="url(#kost)" stroke="{KOST_IVICA}" stroke-width="2.5"/>'
        t += f'<rect x="172" y="{y+38}" width="76" height="7" rx="3.5" fill="{DISK}" stroke="{DISK_IVICA}" stroke-width="1.5"/>'

    def bok(transform=""):
        return (f'<g{transform}>'
                # bedrena (bočna) kost: krilo
                f'<path d="M184,112 C160,86 112,70 70,80 C40,88 26,118 34,152 C42,184 70,206 96,222 '
                f'C110,232 118,246 124,262 L160,262 C166,238 176,214 186,194 C192,170 194,140 184,112 Z" '
                f'fill="url(#kost)" stroke="{KOST_IVICA}" stroke-width="2.5" stroke-linejoin="round"/>'
                # otvor (foramen obturatum) i stidna kost
                f'<path d="M126,256 C120,292 148,316 182,312 C198,310 208,302 211,292 L211,270 C200,266 182,262 166,260 Z" fill="url(#kost)" stroke="{KOST_IVICA}" stroke-width="2.5" stroke-linejoin="round"/>'
                f'<ellipse cx="166" cy="286" rx="19" ry="13" fill="{POZADINA}" stroke="{KOST_IVICA}" stroke-width="2"/>'
                # zglobna čašica kuka i glava butne kosti
                f'</g>')
    t += bok() + bok(' transform="translate(420,0) scale(-1,1)"')
    # krsna kost (sakrum)
    t += (f'<path d="M166,110 H254 C258,150 248,196 228,232 L214,262 L206,262 L192,232 C172,196 162,150 166,110 Z" '
          f'fill="url(#kost)" stroke="{KOST_IVICA}" stroke-width="2.5" stroke-linejoin="round"/>')
    for i, y in enumerate([136, 166, 194, 220]):
        dx = 12 - i * 2
        t += f'<circle cx="{192+i*2}" cy="{y}" r="{5-i*0.6}" fill="{KOST_SENKA}"/><circle cx="{228-i*2}" cy="{y}" r="{5-i*0.6}" fill="{KOST_SENKA}"/>'
    # krsno-bedreni zglobovi: levo (na slici) zdrav, desno upaljen
    levo = "M168,116 C166,146 170,176 180,200"
    desno = "M252,116 C254,146 250,176 240,200"
    t += f'<path d="{levo}" fill="none" stroke="{REZEDA}" stroke-width="5" stroke-linecap="round"/>'
    t += f'<ellipse cx="246" cy="158" rx="26" ry="52" fill="url(#upala)"/>'
    t += f'<path d="{desno}" fill="none" stroke="{ROZE}" stroke-width="5" stroke-linecap="round"/>'
    # oznake 1 i 2
    t += oznaka(130, 128, "1", REZEDA_T) + oznaka(292, 128, "2", ROZE)
    t += f'<path d="M142,132 L166,146" stroke="{REZEDA_T}" stroke-width="2"/><path d="M280,132 L256,146" stroke="{ROZE}" stroke-width="2"/>'
    return svg(420, 330, t)


def oznaka(x, y, broj, boja):
    return (f'<circle cx="{x}" cy="{y}" r="14" fill="{boja}" stroke="#fff" stroke-width="3"/>'
            f'<text x="{x}" y="{y+5.5}" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="16" font-weight="700" fill="#fff">{broj}</text>')


# ------------------------------------------------------------ 3. telo: delovi koje bolest može da zahvati
def telo():
    SIL = "#EFE3EC"
    SIL_IV = "#C9A9C0"
    t = ""
    t += f'<circle cx="160" cy="52" r="30" fill="{SIL}" stroke="{SIL_IV}" stroke-width="2"/>'
    t += (f'<path d="M148,80 H172 V94 C200,96 222,104 230,124 L250,214 C254,228 242,234 236,222 L214,140 L212,226 '
          f'L208,318 L200,404 C198,418 182,418 182,404 L176,300 L160,250 L144,300 L138,404 C138,418 122,418 120,404 '
          f'L112,318 L108,226 L106,140 L84,222 C78,234 66,228 70,214 L90,124 C98,104 120,96 148,94 Z" '
          f'fill="{SIL}" stroke="{SIL_IV}" stroke-width="2" stroke-linejoin="round"/>')
    # kičma i karlica (osnova bolesti), stilizovano
    for i in range(10):
        y = 104 + i * 12
        t += f'<rect x="155" y="{y}" width="10" height="9" rx="3" fill="{KOST}" stroke="{KOST_IVICA}" stroke-width="1.2"/>'
    t += f'<path d="M126,222 C134,206 150,214 160,226 C170,214 186,206 194,222 C196,236 186,246 160,250 C134,246 124,236 126,222 Z" fill="{KOST}" stroke="{KOST_IVICA}" stroke-width="1.5"/>'
    # oči
    t += f'<circle cx="149" cy="50" r="3.5" fill="{ROZE}"/><circle cx="171" cy="50" r="3.5" fill="{ROZE}"/>'
    # creva
    t += f'<path d="M136,176 C132,160 188,160 184,176 C182,190 140,186 142,198 C144,206 178,206 176,196" fill="none" stroke="{ROZE_SV}" stroke-width="5" stroke-linecap="round" opacity=".8"/>'
    # srce
    t += f'<path d="M180,128 c-4,-6 -12,-4 -12,3 c0,7 12,13 12,13 c0,0 12,-6 12,-13 c0,-7 -8,-9 -12,-3 Z" fill="{ROZE}" opacity=".85"/>'
    # pete
    t += f'<circle cx="191" cy="410" r="7" fill="url(#upala)"/><circle cx="129" cy="410" r="7" fill="url(#upala)"/>'
    # koža / laktovi, kolena
    t += f'<circle cx="88" cy="176" r="10" fill="url(#upala)"/><circle cx="196" cy="318" r="9" fill="url(#upala)"/>'
    # oznake i linije
    tacke = [("1", 171, 50, 270, 40), ("2", 182, 136, 270, 110), ("3", 178, 180, 270, 180), ("4", 186, 232, 270, 250),
             ("6", 198, 318, 270, 320), ("7", 193, 410, 270, 400)]
    for br, x1, y1, x2, y2 in tacke:
        t += f'<path d="M{x1},{y1} L{x2-14},{y2}" stroke="{ROZE}" stroke-width="1.8" fill="none"/>'
        t += oznaka(x2, y2, br, ROZE)
    t += f'<path d="M86,176 L44,176" stroke="{ROZE}" stroke-width="1.8"/>' + oznaka(30, 176, "5", ROZE)
    return svg(300, 440, t)


# ------------------------------------------------------------ 4. držanje: uspravno i pognuto
def drzanje():
    SIL = "#EFE3EC"
    SIL_IV = "#C9A9C0"

    def figura(dx, kifoza):
        t = ""
        if not kifoza:
            glava, vrat = (dx + 96, 50), f"M{dx+88},76 L{dx+86},96"
            trup = (f'M{dx+62},96 C{dx+50},130 {dx+50},180 {dx+62},230 C{dx+66},250 {dx+60},262 {dx+66},280 '
                    f'L{dx+70},392 C{dx+70},404 {dx+90},404 {dx+90},392 L{dx+98},300 L{dx+108},392 C{dx+110},404 {dx+128},404 {dx+126},392 '
                    f'L{dx+122},280 C{dx+128},250 {dx+124},200 {dx+120},160 C{dx+122},130 {dx+118},104 {dx+106},96 Z')
            kicma = f"M{dx+76},84 C{dx+66},118 {dx+62},150 {dx+68},178 C{dx+74},206 {dx+72},232 {dx+66},258"
            boja = REZEDA
        else:
            glava, vrat = (dx + 128, 82), f"M{dx+112},96 L{dx+100},106"
            trup = (f'M{dx+56},110 C{dx+40},140 {dx+42},186 {dx+58},232 C{dx+64},252 {dx+60},264 {dx+68},282 '
                    f'L{dx+70},392 C{dx+70},404 {dx+90},404 {dx+90},392 L{dx+98},300 L{dx+108},392 C{dx+110},404 {dx+128},404 {dx+126},392 '
                    f'L{dx+124},282 C{dx+130},252 {dx+126},210 {dx+124},180 C{dx+128},146 {dx+124},116 {dx+108},100 C{dx+90},92 {dx+68},96 {dx+56},110 Z')
            kicma = f"M{dx+104},98 C{dx+80},104 {dx+60},126 {dx+62},160 C{dx+64},196 {dx+76},226 {dx+72},258"
            boja = ROZE
        t += f'<path d="{trup}" fill="{SIL}" stroke="{SIL_IV}" stroke-width="2" stroke-linejoin="round"/>'
        t += f'<path d="{vrat}" stroke="{SIL}" stroke-width="22" stroke-linecap="round"/>'
        t += f'<circle cx="{glava[0]}" cy="{glava[1]}" r="26" fill="{SIL}" stroke="{SIL_IV}" stroke-width="2"/>'
        rame = (dx + 92, 116) if not kifoza else (dx + 96, 128)
        sake = (dx + 98, 252) if not kifoza else (dx + 114, 262)
        t += f'<path d="M{rame[0]},{rame[1]} L{sake[0]},{sake[1]}" stroke="{SIL_IV}" stroke-width="22" stroke-linecap="round"/>'
        t += f'<path d="M{rame[0]},{rame[1]} L{sake[0]},{sake[1]}" stroke="{SIL}" stroke-width="18" stroke-linecap="round"/>'
        t += f'<path d="{kicma}" fill="none" stroke="{KOST_IVICA}" stroke-width="9" stroke-linecap="round"/>'
        t += f'<path d="{kicma}" fill="none" stroke="{boja}" stroke-width="5" stroke-linecap="round" stroke-dasharray="6 3"/>'
        # vertikalna pomoćna linija
        t += f'<path d="M{dx+92},20 V404" stroke="#9AA4AE" stroke-width="1.5" stroke-dasharray="4 5"/>'
        return t
    return svg(380, 420, figura(20, False) + figura(200, True))


def main():
    os.makedirs(IZLAZ, exist_ok=True)
    fajlovi = {"spa-zdrava.svg": kicma_panel("zdrava"), "spa-upala.svg": kicma_panel("upala"),
               "spa-srastanje.svg": kicma_panel("srastanje"), "spa-karlica.svg": karlica(),
               "spa-telo.svg": telo(), "spa-drzanje.svg": drzanje()}
    for ime, s in fajlovi.items():
        open(os.path.join(IZLAZ, ime), "w", encoding="utf-8").write(s)
    print("Napravljeno:", ", ".join(fajlovi))


if __name__ == "__main__":
    main()
