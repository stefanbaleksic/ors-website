"""Ilustracije za stranice pet bolesti dodatih 8.12.2026 (Šegrenov sindrom, giht, polimijalgija, vaskulitisi, miozitisi).

Isti stil i pomoćne funkcije kao alati/ilustracije-price.py: krem pozadina, figure bez lica, roze sjaj = zapaljenje,
rezeda = ono što pomaže. Crta se na 1200 x 800 (3:2, kao fotografije na stranicama bolesti); za stranicu-priču
„Reumatske bolesti“ ista slika se proširi na 4:3 (1200 x 900) dodatnom pozadinom gore i dole.

Pokretanje:  python3 alati/ilustracije-bolesti-nove.py
  → static/img/bolesti/ilustracije/<ime>.svg   (stranice bolesti, 20 slika)
  → static/img/prica/il-<ime>.svg               (priča, po jedna za svaku bolest)
"""
import importlib.util
import math
import os

_OVDE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("ilustracije_price", os.path.join(_OVDE, "ilustracije-price.py"))
ip = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ip)

from_ip = ("linija", "krug", "put", "sjaj", "mrlja", "figura", "stopala", "solja", "biljka", "prozor", "sto", "pod",
           "sunce", "stoji", "senka", "drvo", "oblak", "sedi", "kosa_iza", "kosa_ispred", "zvezda")
globals().update({k: getattr(ip, k) for k in from_ip})
POZ, KOZA, KOZA_O = ip.POZ, ip.KOZA, ip.KOZA_O
ROZE, ROZE_S, ROZE_0, ROZE_2 = ip.ROZE, ip.ROZE_S, ip.ROZE_0, ip.ROZE_2
REZ, REZ_T, REZ_0, REZ_2 = ip.REZ, ip.REZ_T, ip.REZ_0, ip.REZ_2
BEZ, BEZ_S, BRAON, TAMNA, BELA, SIVA = ip.BEZ, ip.BEZ_S, ip.BRAON, ip.TAMNA, ip.BELA, ip.SIVA
ODECA, DEFS = ip.ODECA, ip.DEFS

KOREN = os.path.dirname(_OVDE)
IZLAZ = os.path.join(KOREN, "static", "img", "bolesti", "ilustracije")
IZLAZ_PRICA = os.path.join(KOREN, "static", "img", "prica")
W, H = 1200, 800
NEBO = "#EAF3F7"
SEDA = "#C9C4CC"


def svg(telo, prica=False):
    if prica:   # 4:3 za priču: ista scena, pozadina se produži za 50 px gore i dole
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -50 1200 900" width="1200" height="900">%s'
                '<rect y="-50" width="1200" height="900" fill="%s"/>%s</svg>\n' % (DEFS, POZ, telo))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">%s'
            '<rect width="%d" height="%d" fill="%s"/>%s</svg>\n' % (W, H, W, H, DEFS, W, H, POZ, telo))


def pravougaonik(x, y, w, h, ispuna, obrub=BRAON, rx=12, sw=4, extra=""):
    return '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s" stroke="%s" stroke-width="%g"%s/>' % (x, y, w, h, rx, ispuna, obrub, sw, extra)


def kap(x, y, s=1.0, ispuna="#CDE9F5", obrub="#5FA8C8"):
    """Kap; (x, y) je vrh."""
    r = 22 * s
    return put("M%g,%g Q%g,%g %g,%g A%g,%g 0 0 1 %g,%g Q%g,%g %g,%g Z" % (
        x, y, x + r, y + r, x + r, y + 2 * r, r, r, x - r, y + 2 * r, x - r, y + r, x, y), ispuna, obrub, 3)


def casa_vode(x, y, s=1.0):
    """Čaša vode; (x, y) je sredina dna."""
    w, h = 110 * s, 170 * s
    return (put("M%g,%g L%g,%g L%g,%g L%g,%g Z" % (x - w / 2, y - h, x + w / 2, y - h, x + w * .4, y, x - w * .4, y), "#F4FAFC", "#7FB3C9", 4)
            + put("M%g,%g L%g,%g L%g,%g L%g,%g Z" % (x - w * .46, y - h * .62, x + w * .46, y - h * .62, x + w * .4, y - 3, x - w * .4, y - 3), "#CDE9F5")
            + put("M%g,%g L%g,%g" % (x - w * .3, y - h * .85, x - w * .26, y - h * .2), "none", BELA, 6))


def bocica_kapi(x, y, s=1.0, rot=0):
    return ('<g transform="rotate(%g %g %g)">' % (rot, x, y)
            + pravougaonik(x - 34 * s, y - 40 * s, 68 * s, 110 * s, BELA, BRAON, 18 * s)
            + pravougaonik(x - 24 * s, y - 10 * s, 48 * s, 46 * s, REZ_0, REZ_T, 6 * s, 3)
            + put("M%g,%g L%g,%g L%g,%g L%g,%g Z" % (x - 20 * s, y - 40 * s, x - 10 * s, y - 90 * s, x + 10 * s, y - 90 * s, x + 20 * s, y - 40 * s), REZ, REZ_T, 4)
            + '</g>')


def tableta(x, y, s=1.0, boja=BELA, rot=0):
    return ('<g transform="rotate(%g %g %g)">' % (rot, x, y)
            + pravougaonik(x - 30 * s, y - 13 * s, 60 * s, 26 * s, boja, KOZA_O, 13 * s, 3)
            + put("M%g,%g V%g" % (x, y - 13 * s, y + 13 * s), "none", KOZA_O, 3) + '</g>')


def epruveta(x, y, s=1.0, boja="#E36A8E", rot=0):
    """Epruveta sa uzorkom krvi; (x, y) je dno."""
    return ('<g transform="rotate(%g %g %g)">' % (rot, x, y)
            + pravougaonik(x - 22 * s, y - 220 * s, 44 * s, 220 * s, "#F7FBFD", "#7FB3C9", 22 * s)
            + pravougaonik(x - 18 * s, y - 120 * s, 36 * s, 116 * s, boja, boja, 18 * s, 0)
            + pravougaonik(x - 28 * s, y - 250 * s, 56 * s, 40 * s, ROZE, ROZE, 8 * s, 0) + '</g>')


def lupa(x, y, r, telo=""):
    """Lupa: krug sa sadržajem (telo je u koordinatama oko (x, y)) i drška dole desno."""
    k = r / math.sqrt(2)
    return (put("M%g,%g L%g,%g" % (x + k, y + k, x + k + r * .9, y + k + r * .9), "none", BRAON, r * .22)
            + krug((x, y), r, BELA) + '<clipPath id="lupa%d"><circle cx="%g" cy="%g" r="%g"/></clipPath>' % (int(x), x, y, r)
            + '<g clip-path="url(#lupa%d)">%s</g>' % (int(x), telo) + krug((x, y), r, "none", BRAON, r * .09))


def kalendar(x, y, w, h, oznaceni=(), boja=REZ):
    s = pravougaonik(x, y, w, h, BELA, BRAON, 16)
    s += pravougaonik(x, y, w, h * .2, ROZE_2, BRAON, 16) + '<rect x="%g" y="%g" width="%g" height="10" fill="%s"/>' % (x + 2, y + h * .2 - 10, w - 4, ROZE_2)
    kw, kh = (w - 40) / 7, (h * .8 - 30) / 4
    for i in range(28):
        cx, cy = x + 20 + (i % 7 + .5) * kw, y + h * .2 + 15 + (i // 7 + .5) * kh
        s += krug((cx, cy), min(kw, kh) * .3, boja if i in oznaceni else BEZ_S)
    return s


def lezaj(x, y, w, boja="#C9B8DE", obrub="#8E7AAE"):
    """Krevet sa strane; (x, y) gornja ivica dušeka levo."""
    return (pravougaonik(x, y, w, 70, BELA, obrub, 26) + pravougaonik(x - 30, y - 140, 50, 260, boja, obrub, 20)
            + pravougaonik(x, y + 60, w, 40, boja, obrub, 14) + put("M%g,%g v50 M%g,%g v50" % (x + 20, y + 100, x + w - 20, y + 100), "none", BRAON, 14))


# ---------------------------------------------------------------- Šegrenov sindrom

def sj_oci():
    """Žena zabacuje glavu i ukapava veštačke suze; čaša vode i kapljice."""
    s = mrlja(560, 420, 480, 330, "#E3F1F7") + mrlja(1000, 220, 190, 150, ROZE_0, 1)
    s += pod(700, BEZ)
    s += sto(700, 1170, 600)
    s += casa_vode(1010, 600, 1.0) + bocica_kapi(870, 560, .9, -8)
    # figura (do pojasa), glava zabačena
    p = {"glava": (470, 250), "vrat": (480, 300), "rame_l": (420, 360), "rame_d": (540, 360), "kuk": (480, 700),
         "lakat_l": (330, 470), "saka_l": (300, 600), "lakat_d": (650, 330), "saka_d": (560, 210)}
    s += figura(p, "rezeda", "teget", s=1.25, kosa=("#7A5A4A", "duga"))
    s += bocica_kapi(540, 150, .7, 170)
    s += kap(520, 190, .8) + kap(640, 110, .9) + kap(700, 230, .7) + kap(360, 130, .7)
    return s


def sj_usta():
    """Suva usta: flašica vode, žvakaća guma bez šećera, četkica i pasta sa fluorom."""
    s = mrlja(600, 400, 500, 320, REZ_0) + mrlja(250, 220, 180, 150, ROZE_0, 1)
    s += sto(40, 1160, 620)
    # flaša vode
    s += put("M200,620 V330 Q200,280 240,260 V220 H300 V260 Q340,280 340,330 V620 Z", "#F4FAFC", "#7FB3C9", 5)
    s += put("M206,612 V420 H334 V612 Z", "#CDE9F5") + pravougaonik(236, 190, 68, 40, REZ, REZ_T, 10)
    s += pravougaonik(214, 440, 112, 70, BELA, "#7FB3C9", 10, 3)
    # čaša sa slamkom
    s += casa_vode(470, 620, 1.1) + put("M480,470 L540,330 L590,330", "none", ROZE, 10)
    # žvakaće gume
    s += pravougaonik(640, 520, 220, 100, BELA, BRAON, 20) + pravougaonik(640, 520, 220, 36, REZ_2, BRAON, 20)
    s += "".join(pravougaonik(668 + k * 48, 578, 36, 20, REZ_0, REZ_T, 8, 2) for k in range(4))
    # četkica i pasta
    s += '<g transform="rotate(-18 1000 560)">' + pravougaonik(900, 540, 260, 26, ROZE_2, ROZE, 13)
    s += "".join(put("M%g,540 v-34" % (1100 + k * 10), "none", "#7FB3C9", 6) for k in range(6)) + '</g>'
    s += put("M940,620 L960,500 Q1000,470 1040,500 L1060,620 Z", BELA, BRAON, 4) + pravougaonik(975, 455, 50, 40, REZ, REZ_T, 8)
    s += pravougaonik(955, 540, 90, 36, REZ_0, REZ_T, 8, 3)
    s += kap(600, 170, 1.0) + kap(700, 260, .8)
    return s


def sj_analize():
    """Dijagnoza: Širmerova traka, epruveta i lupa sa ćelijama žlezde."""
    s = mrlja(600, 410, 500, 330, ROZE_0) + mrlja(980, 230, 180, 150, REZ_0, 2)
    s += sto(40, 1160, 640)
    s += epruveta(200, 640, 1.0, rot=-6) + epruveta(290, 640, 1.0, "#F1A3BD", rot=4)
    # Širmerova traka sa skalom
    s += '<g transform="rotate(12 480 470)">' + pravougaonik(440, 300, 70, 300, BELA, BRAON, 6)
    s += pravougaonik(444, 304, 62, 90, "#CDE9F5", "#CDE9F5", 4, 0)
    s += "".join(put("M444,%g h22" % (330 + k * 30), "none", KOZA_O, 3) for k in range(9)) + '</g>'
    # lupa: male pljuvačne žlezde sa limfocitima
    telo = put("M720,260 Q860,200 980,300 Q1040,420 940,520 Q820,560 740,470 Q660,360 720,260 Z", "#FBE3EF", ROZE, 4)
    telo += "".join(krug((x, y), 10, ROZE) for x, y in ((800, 330), (820, 360), (850, 340), (840, 380), (870, 370), (810, 395), (880, 410), (900, 330)))
    telo += put("M760,450 Q800,420 860,470 M900,480 Q940,440 960,380", "none", ROZE_2, 8)
    s += lupa(850, 380, 210, telo)
    return s


def sj_zivot():
    """Svakodnevna nega: ovlaživač vazduha, biljka, naočare, kapi i krema."""
    s = mrlja(600, 400, 500, 320, "#EFE6F7") + mrlja(950, 230, 200, 160, REZ_0, 1)
    s += prozor(120, 90, 250, 250)
    s += sto(40, 1160, 610)
    s += biljka(200, 610, .95)
    # ovlaživač
    s += put("M470,610 Q430,500 470,390 Q560,340 650,390 Q690,500 650,610 Z", BELA, BRAON, 5)
    s += pravougaonik(520, 520, 80, 30, REZ_0, REZ_T, 10, 3) + krug((560, 450), 26, REZ_2, REZ_T, 3)
    s += "".join(put("M%g,370 c-18,-30 18,-50 0,-80 c-18,-30 14,-50 0,-80" % x, "none", "#9FD2E6", 8, ' opacity=".8"') for x in (530, 570, 610))
    # naočare
    s += krug((790, 570), 42, "#DDEFF5", BRAON, 6) + krug((900, 570), 42, "#DDEFF5", BRAON, 6) + put("M832,566 Q845,552 858,566", "none", BRAON, 6)
    s += put("M748,560 L720,520 M942,560 L970,520", "none", BRAON, 6)
    s += bocica_kapi(1040, 560, .8) + pravougaonik(1090, 560, 70, 50, ROZE_2, ROZE, 18)
    return s


# ---------------------------------------------------------------- Giht

def gh_stopalo():
    """Napad gihta: noga leži, peta na jastuku, stopalo uspravno; upaljen zglob nožnog palca, led i voda."""
    s = mrlja(620, 420, 500, 320, ROZE_0) + mrlja(220, 230, 170, 140, REZ_0, 1)
    s += pod(640, BEZ)
    s += pravougaonik(520, 470, 440, 130, "#D9CBEB", "#8E7AAE", 60)                      # jastuk
    s += linija([(-40, 440), (420, 440)], 150, ODECA["teget"][0], ODECA["teget"][1])     # nogavica
    s += linija([(400, 440), (700, 440)], 110, KOZA, KOZA_O)                              # potkolenica
    s += linija([(700, 440), (770, 250)], 120, KOZA, KOZA_O)                              # stopalo
    s += '<ellipse cx="700" cy="450" rx="80" ry="62" fill="%s"/>' % KOZA                  # peta (bez šava)
    for k, (dx, r) in enumerate(((-36, 30), (6, 22), (38, 20), (64, 17))):
        s += krug((780 + dx * .9 - k * 6, 200 + dx * .35 + k * 8), r, KOZA, KOZA_O, 3)
    s += sjaj((760, 250), 120, jacina=.95) + krug((756, 250), 10, ROZE)
    s += pravougaonik(840, 400, 180, 90, "#DFF1F8", "#7FB3C9", 30) + "".join(pravougaonik(860 + k * 50, 420, 34, 34, BELA, "#9FD2E6", 6, 2) for k in range(3))
    s += casa_vode(1100, 640, .9)
    s += zvezda((930, 150), 18, "#F9B86B") + zvezda((980, 200), 12, "#F9B86B")
    return s


def gh_kristali():
    """Dijagnoza: punkcija i mikroskop; u lupi kristali u obliku iglica."""
    s = mrlja(560, 420, 480, 320, REZ_0) + mrlja(1000, 220, 170, 140, ROZE_0, 1)
    s += sto(40, 1160, 650)
    # mikroskop
    s += pravougaonik(150, 610, 240, 40, SIVA, "#66789A", 12)
    s += put("M330,610 V420 Q330,380 290,360", "none", "#66789A", 34)
    s += '<g transform="rotate(-25 250 330)">' + pravougaonik(215, 230, 70, 170, BELA, "#66789A", 14) + pravougaonik(225, 190, 50, 50, SIVA, "#66789A", 8) + '</g>'
    s += pravougaonik(180, 520, 160, 20, BEZ_S, BRAON, 6) + pravougaonik(220, 470, 60, 50, BELA, "#66789A", 6)
    # lupa sa kristalima
    telo = '<rect x="600" y="160" width="500" height="460" fill="#FDF6EC"/>'
    for k, (x, y, u) in enumerate(((760, 280, 30), (820, 330, -40), (880, 260, 70), (900, 380, 10), (780, 400, -20), (960, 300, -60), (840, 450, 50), (720, 340, 80), (950, 440, -10))):
        r = math.radians(u)
        dx, dy = 52 * math.cos(r), 52 * math.sin(r)
        s_k = put("M%g,%g L%g,%g" % (x - dx, y - dy, x + dx, y + dy), "none", "#F9B86B" if k % 2 else "#7FB3C9", 9)
        telo += s_k
    telo += krug((700, 470), 34, ROZE_2, ROZE, 3) + krug((990, 500), 30, ROZE_2, ROZE, 3)
    s += lupa(850, 360, 220, telo)
    return s


def gh_lekovi():
    """Lečenje: kutija za lekove po danima, kalendar i grafikon pada mokraćne kiseline do cilja."""
    s = mrlja(600, 400, 500, 320, ROZE_0) + mrlja(240, 220, 170, 140, REZ_0, 1)
    s += sto(40, 1160, 640)
    # kutija za lekove (7 dana)
    s += pravougaonik(100, 520, 560, 120, BELA, BRAON, 20)
    for k in range(7):
        s += pravougaonik(116 + k * 76, 536, 66, 88, REZ_0 if k < 5 else BELA, REZ_T, 12, 3)
        if k < 5:
            s += krug((149 + k * 76, 580), 12, BELA, KOZA_O, 2)
    # grafikon
    s += pravougaonik(700, 150, 420, 330, BELA, BRAON, 20)
    s += put("M740,190 V440 H1090", "none", KOZA_O, 4)
    s += put("M740,350 H1090", "none", REZ, 4, ' stroke-dasharray="14 10"')
    s += put("M750,220 L820,250 L890,300 L960,340 L1030,370 L1080,375", "none", ROZE, 8)
    s += "".join(krug(c, 10, BELA, ROZE, 4) for c in ((750, 220), (820, 250), (890, 300), (960, 340), (1030, 370), (1080, 375)))
    s += krug((1080, 375), 30, "none", REZ_T, 4)
    s += tableta(470, 470, 1.0, BELA, 20) + tableta(560, 480, 1.0, REZ_0, -15)
    return s


def gh_voda():
    """Ishrana: bokal vode, povrće, mleko; pivo je skrajnuto."""
    s = mrlja(600, 400, 500, 320, REZ_0) + mrlja(980, 220, 170, 140, ROZE_0, 1)
    s += sto(40, 1160, 640)
    # bokal
    s += put("M150,640 L170,300 Q170,270 200,270 L330,270 Q360,270 360,300 L380,640 Z", "#F4FAFC", "#7FB3C9", 5)
    s += put("M160,630 L174,400 L366,400 L376,630 Z", "#CDE9F5") + put("M360,320 Q430,330 420,420 Q410,480 372,490", "none", "#7FB3C9", 12)
    s += casa_vode(470, 640, .9)
    # povrće: paradajz, krastavac, salata
    s += krug((640, 590), 52, "#F28B82", "#C0574E", 4) + put("M620,540 l20,14 l20,-14", "none", REZ_T, 5)
    s += '<g transform="rotate(-15 760 590)">' + pravougaonik(690, 565, 160, 50, "#8FD1A0", REZ_T, 25) + '</g>'
    s += put("M860,640 Q850,520 930,500 Q1010,520 1000,640 Z", REZ_2, REZ_T, 4) + put("M930,505 V630 M900,560 L930,590 L960,550", "none", REZ_T, 3)
    # mleko
    s += put("M1040,640 L1050,470 L1080,440 L1130,440 L1140,470 L1150,640 Z", BELA, BRAON, 4) + pravougaonik(1050, 520, 100, 50, "#DDEFF5", "#7FB3C9", 8, 3)
    return s


# ---------------------------------------------------------------- Polimijalgija reumatika

def pmr_jutro():
    """Jutarnja ukočenost: stariji čovek sedi na ivici kreveta, ramena i kukovi su upaljeni."""
    s = mrlja(620, 410, 500, 330, ROZE_0) + mrlja(930, 200, 190, 160, "#FDEBD3", 1)
    s += prozor(840, 70, 240, 240)
    s += pod(680, BEZ)
    s += lezaj(220, 470, 640)
    p = sedi(520, 700, smer=1, s=1.0)
    p.update(lakat_l=(560, 330), saka_l=(610, 380), lakat_d=(550, 340), saka_d=(620, 372))
    s += figura(p, "lila", "teget", s=1.0, profil=True, kosa=(SEDA, "kratka"))
    s += stopala((640, 680, 1), (654, 680, 1))
    s += sjaj(p["rame_d"], 80) + sjaj(p["kuk"], 80)
    s += solja(1000, 640, .9, ROZE) + sto(920, 1110, 640)
    return s


def pmr_glava():
    """Arteritis džinovskih ćelija: profil glave, upaljena arterija na slepoočnici, oko i znak upozorenja."""
    s = mrlja(560, 410, 480, 330, ROZE_0) + mrlja(980, 220, 170, 150, "#FDEBD3", 2)
    s += put("M420,720 Q400,600 430,560 Q350,520 360,400 Q370,220 560,190 Q740,190 790,330 Q810,380 800,420 L840,480 Q850,500 820,505 L800,510 Q810,560 790,590 Q760,610 700,600 Q690,660 700,720 Z", KOZA, KOZA_O, 4)
    s += put("M420,360 Q440,190 600,180 Q740,180 780,300 Q660,260 560,300 Q470,330 420,360 Z", SEDA)
    s += put("M640,420 q24,-14 48,0", "none", TAMNA, 6) + put("M692,520 q-30,16 -56,0", "none", KOZA_O, 4)
    s += put("M560,470 C600,420 540,380 590,330 C630,290 600,250 640,220", "none", ROZE, 9)
    s += sjaj((590, 330), 110, jacina=.9)
    s += put("M640,620 L720,560", "none", ROZE, 6, ' stroke-dasharray="10 10"') + sjaj((700, 600), 50)
    # znak upozorenja i oko
    s += put("M980,170 L1100,380 L860,380 Z", "#FDEBD3", "#E0902F", 8) + put("M980,240 V310", "none", "#B86A12", 14) + krug((980, 345), 9, "#B86A12")
    s += put("M880,520 Q980,450 1080,520 Q980,590 880,520 Z", BELA, BRAON, 5) + krug((980, 520), 30, REZ) + krug((980, 520), 12, TAMNA)
    return s


def pmr_lekovi():
    """Lečenje: tablete i kalendar sa stepenicama doze koje polako silaze."""
    s = mrlja(600, 410, 500, 320, REZ_0) + mrlja(240, 220, 170, 140, ROZE_0, 1)
    s += sto(40, 1160, 650)
    s += pravougaonik(620, 120, 500, 380, BELA, BRAON, 20)
    st = "M660,200"
    for k, v in enumerate((200, 250, 300, 340, 380, 410, 430)):
        st += " H%g V%g" % (660 + (k + 1) * 60, v + 50)
    s += put(st, "none", ROZE, 8) + put("M650,170 V470 H1090", "none", KOZA_O, 4)
    s += sunce((300, 220), 50, zraci=True)
    s += solja(260, 650, .9, REZ)
    s += pravougaonik(360, 580, 200, 70, BELA, BRAON, 16) + "".join(krug((392 + k * 46, 615), 13, BELA, KOZA_O, 2.5) for k in range(4))
    s += tableta(480, 540, 1.0, BELA, 25)
    return s


def pmr_setnja():
    """Život sa bolešću: dvoje starijih šeta parkom."""
    s = mrlja(600, 400, 520, 330, REZ_0) + mrlja(240, 230, 190, 150, "#FDEBD3", 1)
    s += sunce((1010, 150), 48)
    s += pod(700, "#E5F2E0") + put("M0,720 Q600,680 1200,730", "none", "#E7D5B8", 34)
    s += drvo(130, 700, .95) + drvo(1090, 700, .8)
    for x0, maj, pan, kos in ((480, "rezeda", "teget", (SEDA, "punđa")), (720, "lila", "bez", (SEDA, "kratka"))):
        def P(dx, dy, x0=x0): return (x0 + dx, 715 + dy)
        p = {"glava": P(10, -440), "vrat": P(4, -395), "rame_l": P(-6, -350), "rame_d": P(6, -350), "kuk": P(0, -205),
             "koleno_l": P(-44, -110), "stopalo_l": P(-80, -14), "koleno_d": P(40, -112), "stopalo_d": P(64, -14),
             "lakat_l": P(28, -270), "saka_l": P(58, -200), "lakat_d": P(-26, -270), "saka_d": P(-40, -195)}
        s += figura(p, maj, pan, s=1.0, profil=True, kosa=kos)
        s += stopala((P(-80, -14)[0] - 10, 701, 1), (P(64, -14)[0], 701, 1))
    return s


# ---------------------------------------------------------------- Vaskulitisi

def vas_sudovi():
    """Krvni sud se grana u sve manje sudove; u lupi presek upaljenog zida."""
    s = mrlja(560, 410, 500, 330, ROZE_0) + mrlja(1000, 640, 170, 130, REZ_0, 1)
    grane = [((140, 760), (300, 520), 70), ((300, 520), (330, 300), 46), ((300, 520), (520, 420), 46),
             ((330, 300), (260, 130), 26), ((330, 300), (440, 170), 26), ((520, 420), (640, 300), 26), ((520, 420), (650, 520), 26),
             ((260, 130), (200, 60), 12), ((440, 170), (470, 70), 12), ((640, 300), (720, 230), 12), ((650, 520), (740, 560), 12)]
    for a, b, w in grane:
        s += linija([a, b], w, "#F6B8C8", "#C0506E", 4)
    s += sjaj((520, 420), 90, jacina=.9) + sjaj((640, 300), 60)
    # presek: zid zadebljao, lumen sužen
    telo = '<rect x="640" y="140" width="480" height="480" fill="#FDF6EC"/>'
    telo += krug((880, 380), 170, "#F6B8C8", "#C0506E", 6) + krug((880, 380), 120, "#F7C9E6", ROZE, 4)
    telo += krug((880, 380), 46, "#C0506E") + krug((880, 380), 36, "#E36A8E")
    telo += "".join(krug((880 + 82 * math.cos(u), 380 + 82 * math.sin(u)), 11, ROZE) for u in [k * math.pi / 5 for k in range(10)])
    s += put("M560,410 L700,400", "none", KOZA_O, 3, ' stroke-dasharray="6 6"')
    s += lupa(880, 380, 220, telo)
    return s


def vas_organi():
    """Figura sa označenim mestima koje vaskulitis može da zahvati."""
    s = mrlja(600, 410, 480, 330, "#EFE6F7") + mrlja(250, 220, 170, 140, ROZE_0, 1)
    s += pod(740, BEZ)
    p = stoji(600, 760, 1.45, "dole")
    s += figura(p, "bez", "teget", s=1.45, kosa=("#7A5A4A", "kratka"))
    s += stopala((556, 742, -1), (644, 742, 1), s=1.45)
    g = p["glava"]
    tacke = [((g[0], g[1] + 10), 46), ((570, 300), 52), ((630, 300), 52), ((575, 420), 40), ((625, 420), 40), ((560, 650), 36), ((p["saka_d"][0], p["saka_d"][1]), 36)]
    for c, r in tacke:
        s += sjaj(c, r)
    # oznake sa strane (ikone organa)
    for (x, y), ikona in (((230, 240), "nos"), ((230, 430), "pluca"), ((970, 240), "oko"), ((970, 430), "bubreg"), ((970, 610), "koza")):
        s += krug((x, y), 62, BELA, KOZA_O, 4)
        if ikona == "nos":
            s += put("M%g,%g Q%g,%g %g,%g Q%g,%g %g,%g" % (x - 6, y - 36, x - 4, y, x - 26, y + 18, x + 6, y + 30, x + 20, y + 14), "none", BRAON, 6)
        elif ikona == "pluca":
            s += put("M%g,%g Q%g,%g %g,%g Q%g,%g %g,%g Z" % (x - 8, y - 30, x - 46, y - 10, x - 36, y + 34, x - 10, y + 30, x - 8, y - 30), "#F6B8C8", "#C0506E", 3)
            s += put("M%g,%g Q%g,%g %g,%g Q%g,%g %g,%g Z" % (x + 8, y - 30, x + 46, y - 10, x + 36, y + 34, x + 10, y + 30, x + 8, y - 30), "#F6B8C8", "#C0506E", 3)
        elif ikona == "oko":
            s += put("M%g,%g Q%g,%g %g,%g Q%g,%g %g,%g Z" % (x - 40, y, x, y - 30, x + 40, y, x, y + 30, x - 40, y), BELA, BRAON, 4) + krug((x, y), 13, REZ) + krug((x, y), 6, TAMNA)
        elif ikona == "bubreg":
            s += put("M%g,%g C%g,%g %g,%g %g,%g C%g,%g %g,%g %g,%g Z" % (x + 10, y - 36, x - 50, y - 50, x - 50, y + 50, x + 10, y + 36, x - 10, y + 16, x - 10, y - 16, x + 10, y - 36), "#E7A08E", "#B0624F", 4)
        else:
            s += "".join(krug((x + dx, y + dy), 7, "#B5487A") for dx, dy in ((-20, -14), (8, -20), (22, 6), (-6, 10), (-26, 18), (16, 26)))
    return s


def vas_analize():
    """Dijagnoza: epruvete, čašica za urin, ANCA nalaz i lupa."""
    s = mrlja(600, 410, 500, 320, REZ_0) + mrlja(1000, 220, 170, 140, ROZE_0, 1)
    s += sto(40, 1160, 650)
    s += pravougaonik(110, 600, 330, 50, BEZ_S, BRAON, 14)
    for k, b in enumerate(("#E36A8E", "#F1A3BD", "#E36A8E")):
        s += epruveta(170 + k * 110, 610, .95, b)
    s += put("M520,650 L510,470 L650,470 L640,650 Z", "#FFF6D6", BRAON, 4) + put("M514,540 L646,540 L640,646 L520,646 Z", "#F7E08A")
    s += pravougaonik(500, 440, 160, 34, REZ, REZ_T, 10)
    s += pravougaonik(730, 180, 360, 440, BELA, BRAON, 16)
    s += "".join('<rect x="770" y="%g" width="%g" height="14" rx="7" fill="%s"/>' % (230 + k * 50, (260, 200, 240, 180, 220)[k], BEZ_S) for k in range(5))
    s += pravougaonik(770, 490, 180, 50, ROZE_0, ROZE, 10, 3) + put("M790,515 h60", "none", ROZE, 10)
    s += krug((1040, 515), 26, ROZE)
    return s


def vas_zivot():
    """Život i lečenje: vakcina, kalendar kontrola, merač pritiska, voće."""
    s = mrlja(600, 400, 500, 320, ROZE_0) + mrlja(240, 220, 170, 140, REZ_0, 1)
    s += sto(40, 1160, 650)
    s += kalendar(110, 150, 380, 330, oznaceni=(3, 10, 17, 24))
    # merač pritiska
    s += pravougaonik(560, 480, 260, 170, BELA, BRAON, 24) + pravougaonik(590, 510, 200, 70, "#DDEFF5", "#7FB3C9", 10, 3)
    s += "".join(krug((620 + k * 70, 615), 14, REZ if k == 1 else BEZ_S) for k in range(3))
    s += put("M820,560 C900,560 900,420 980,420", "none", SIVA, 10) + pravougaonik(960, 360, 170, 120, "#8C9BB5", "#66789A", 30)
    # flaster (vakcina) i jabuka
    s += '<g transform="rotate(-25 1000 600)">' + pravougaonik(920, 575, 170, 54, "#F7D9C4", "#C49A7A", 27) + pravougaonik(980, 580, 50, 44, "#FCEBDD", "#C49A7A", 8, 2) + '</g>'
    s += krug((330, 590), 52, "#9DDB8B", REZ_T, 4) + put("M330,540 q8,-30 30,-34", "none", BRAON, 6)
    return s


# ---------------------------------------------------------------- Miozitisi

def mio_stepenice():
    """Slabost mišića: žena se penje uz stepenice držeći rukohvat."""
    s = mrlja(600, 410, 500, 330, ROZE_0) + mrlja(1000, 200, 170, 140, REZ_0, 1)
    st = "M0,760"
    for k in range(7):
        st += " H%g V%g" % (220 + k * 150, 760 - (k + 1) * 80)
    st += " H1200 V800 H0 Z"
    s += put(st, BEZ, BRAON, 5)
    s += put("M200,420 L1150,-20", "none", BRAON, 12) + "".join(put("M%g,%g V%g" % (x, 420 - (x - 200) * 440 / 950, 760 - ((x - 220) // 150 + 1) * 80), "none", BRAON, 8) for x in (300, 600, 900))
    def P(dx, dy): return (560 + dx * 1.15, 600 + dy * 1.15)
    p = {"glava": P(30, -440), "vrat": P(22, -395), "rame_l": P(8, -350), "rame_d": P(20, -350), "kuk": P(0, -205),
         "koleno_l": P(-30, -110), "stopalo_l": P(-50, -14), "koleno_d": P(90, -150), "stopalo_d": P(110, -84),
         "lakat_l": P(40, -270), "saka_l": P(80, -320), "lakat_d": P(70, -290), "saka_d": P(120, -380)}
    s += figura(p, "roze", "teget", s=1.15, profil=True, kosa=("#4E3D58", "punđa"))
    s += stopala((P(-50, -14)[0] - 8, P(-50, -14)[1] - 6, 1), (P(110, -84)[0], P(110, -84)[1] - 6, 1), s=1.15)
    s += sjaj(P(14, -350), 70) + sjaj(P(30, -160), 80) + sjaj(P(50, -150), 60)
    return s


def mio_koza():
    """Koža kod dermatomiozitisa: šaka sa promenama preko zglobova prstiju i krema za sunce."""
    s = mrlja(600, 420, 500, 320, ROZE_0) + mrlja(1000, 210, 170, 140, "#FDEBD3", 1)
    s += sto(40, 1160, 680)
    s += linija([(60, 640), (430, 520)], 150, ODECA["lila"][0], ODECA["lila"][1])
    s += '<ellipse cx="560" cy="500" rx="150" ry="110" fill="%s" stroke="%s" stroke-width="3"/>' % (KOZA, KOZA_O)
    prsti = [((640, 410), (860, 330), 46), ((670, 465), (920, 430), 48), ((670, 520), (910, 530), 46), ((640, 570), (840, 620), 40)]
    for a, b, w in prsti:
        s += linija([a, b], w, KOZA, KOZA_O, 2.5)
    s += linija([(500, 420), (560, 330), (640, 300)], 46, KOZA, KOZA_O, 2.5)
    for a, b, w in prsti:
        m = (a[0] + (b[0] - a[0]) * .1, a[1] + (b[1] - a[1]) * .1)
        s += '<ellipse cx="%g" cy="%g" rx="22" ry="16" fill="#C86AA0" opacity=".8"/>' % m
        m2 = (a[0] + (b[0] - a[0]) * .55, a[1] + (b[1] - a[1]) * .55)
        s += '<ellipse cx="%g" cy="%g" rx="15" ry="11" fill="#C86AA0" opacity=".6"/>' % m2
    s += sunce((1020, 200), 50)
    s += put("M960,680 L975,470 Q1020,440 1065,470 L1080,680 Z", "#FFF6D6", BRAON, 4) + pravougaonik(990, 420, 60, 50, "#F9B86B", "#B86A12", 8)
    s += pravougaonik(985, 540, 70, 60, BELA, "#E0902F", 8, 3) + put("M1000,570 h40", "none", "#E0902F", 8)
    return s


def mio_analize():
    """Dijagnoza: epruveta (CK), mišićna vlakna pod lupom, pluća."""
    s = mrlja(600, 410, 500, 320, REZ_0) + mrlja(240, 210, 170, 140, ROZE_0, 1)
    s += sto(40, 1160, 650)
    s += epruveta(160, 650, 1.0) + epruveta(250, 650, 1.0, "#F1A3BD", 6)
    telo = '<rect x="380" y="120" width="480" height="480" fill="#FBE9EE"/>'
    for k in range(7):
        y = 190 + k * 52
        telo += pravougaonik(400, y, 440, 40, "#F2B6C4", "#C0506E", 20, 3)
        telo += "".join(put("M%g,%g v40" % (440 + j * 50, y), "none", "#E58CA3", 3) for j in range(8))
    telo += "".join(krug((x, y), 10, ROZE) for x, y in ((520, 230), (540, 250), (700, 340), (720, 325), (610, 440), (630, 460), (560, 510)))
    s += lupa(620, 360, 210, telo)
    # pluća
    x, y = 1010, 420
    s += put("M%g,%g Q%g,%g %g,%g Q%g,%g %g,%g Z" % (x - 14, y - 120, x - 150, y - 60, x - 120, y + 120, x - 30, y + 110, x - 14, y - 120), "#F6B8C8", "#C0506E", 4)
    s += put("M%g,%g Q%g,%g %g,%g Q%g,%g %g,%g Z" % (x + 14, y - 120, x + 150, y - 60, x + 120, y + 120, x + 30, y + 110, x + 14, y - 120), "#F6B8C8", "#C0506E", 4)
    s += put("M%g,%g V%g" % (x, y - 180, y - 100), "none", "#C0506E", 12)
    return s


def mio_vezbe():
    """Vežbe: sedi na stolici i podiže ruke sa elastičnom trakom, uz fizioterapeuta."""
    s = mrlja(600, 410, 500, 330, REZ_0) + mrlja(1000, 210, 170, 140, ROZE_0, 1)
    s += pod(720, BEZ)
    # stolica
    s += pravougaonik(360, 470, 240, 40, BEZ_S, BRAON, 12) + pravougaonik(360, 250, 40, 260, BEZ_S, BRAON, 12)
    s += put("M380,510 V720 M580,510 V720", "none", BRAON, 14)
    def P(dx, dy): return (400 + dx, 740 + dy)
    p = {"glava": P(70, -580), "vrat": P(66, -535), "rame_l": P(56, -500), "rame_d": P(64, -500), "kuk": P(50, -300),
         "koleno_l": P(190, -300), "stopalo_l": P(200, -20), "koleno_d": P(200, -306), "stopalo_d": P(214, -20),
         "lakat_l": P(110, -430), "saka_l": P(190, -470), "lakat_d": P(116, -420), "saka_d": P(196, -440)}
    s += figura(p, "rezeda", "teget", s=1.0, profil=True, kosa=("#7A5A4A", "duga"))
    s += stopala((P(200, -20)[0], 722, 1), (P(214, -20)[0], 722, 1))
    s += put("M%g,%g Q%g,%g %g,%g" % (p["saka_l"][0], p["saka_l"][1], 640, 300, p["saka_d"][0], p["saka_d"][1]), "none", ROZE, 10)
    s += sjaj(p["rame_d"], 60, REZ) + sjaj(p["kuk"], 60, REZ)
    # fizioterapeut
    t = stoji(880, 740, 1.15, "dole")
    t.update(lakat_d=(780, 420), saka_d=(720, 360))
    s += figura(t, "lila", "bez", s=1.15, kosa=("#4E3D58", "kratka"))
    s += stopala((846, 724, -1), (914, 724, 1), s=1.15)
    s += put("M1000,160 l20,40 l44,6 l-32,30 l8,44 l-40,-22 l-40,22 l8,-44 l-32,-30 l44,-6 Z", "#FDEBD3", "#E0902F", 4)
    return s


SCENE = {
    "sj-oci": sj_oci, "sj-usta": sj_usta, "sj-analize": sj_analize, "sj-zivot": sj_zivot,
    "gh-stopalo": gh_stopalo, "gh-kristali": gh_kristali, "gh-lekovi": gh_lekovi, "gh-voda": gh_voda,
    "pmr-jutro": pmr_jutro, "pmr-glava": pmr_glava, "pmr-lekovi": pmr_lekovi, "pmr-setnja": pmr_setnja,
    "vas-sudovi": vas_sudovi, "vas-organi": vas_organi, "vas-analize": vas_analize, "vas-zivot": vas_zivot,
    "mio-stepenice": mio_stepenice, "mio-koza": mio_koza, "mio-analize": mio_analize, "mio-vezbe": mio_vezbe,
}
PRICA = ("sj-oci", "gh-stopalo", "pmr-jutro", "vas-sudovi", "mio-stepenice")


if __name__ == "__main__":
    os.makedirs(IZLAZ, exist_ok=True)
    for ime, f in SCENE.items():
        telo = f()
        with open(os.path.join(IZLAZ, ime + ".svg"), "w", encoding="utf-8") as fp:
            fp.write(svg(telo))
        if ime in PRICA:
            with open(os.path.join(IZLAZ_PRICA, "il-%s.svg" % ime), "w", encoding="utf-8") as fp:
                fp.write(svg(telo, prica=True))
        print(ime)
