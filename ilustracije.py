"""Linijske ilustracije za stranice o bolestima (SVG, boje sa logotipa)."""
T, R, Z, RS, ZS, B = "#2B2330", "#B8188A", "#1B735D", "#FBEAF4", "#E5F6F0", "#FFFFFF"


def _linije(seg, w):
    """Linije sa obrubom: prvo tamni obrub, pa bela unutrašnjost."""
    o = "".join(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="{T}" stroke-width="{w+5}" stroke-linecap="round"/>' for a, b, c, d in seg)
    i = "".join(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="{B}" stroke-width="{w}" stroke-linecap="round"/>' for a, b, c, d in seg)
    return o, i


def _pozadina():
    return f'<circle cx="47" cy="62" r="40" fill="{ZS}"/><circle cx="78" cy="58" r="36" fill="{RS}"/>'


def _svg(telo, naslov):
    return (f'<svg class="ilustracija" viewBox="0 0 124 124" role="img" aria-label="{naslov}">'
            f'{_pozadina()}{telo}</svg>')


def saka(boja_zglob=R, nokti=False):
    prsti = [(50, 58, 50, 32), (61, 56, 61, 24), (72, 56, 72, 27), (83, 60, 83, 38), (48, 80, 32, 62)]
    o, i = _linije(prsti, 9)
    dlan = f'<rect x="44" y="54" width="44" height="42" rx="14" fill="{B}" stroke="{T}" stroke-width="2.5"/>'
    zglobovi = "".join(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{boja_zglob}"/>' for x, y in [(50, 44), (61, 40), (72, 42), (83, 50)])
    n = "".join(f'<circle cx="{x}" cy="{y}" r="2" fill="{R}"/>' for x, y in [(50, 32), (61, 24), (72, 27), (83, 38)]) if nokti else ""
    return o + dlan + i + zglobovi + n


def kicma():
    s = ""
    for k, y in enumerate(range(20, 92, 12)):
        x = 60 + [0, 2, 3, 3, 1, -1][k]
        upaljen = k >= 4
        s += f'<rect x="{x-14}" y="{y}" width="28" height="9" rx="4" fill="{RS if upaljen else B}" stroke="{R if upaljen else T}" stroke-width="2.5"/>'
    s += f'<path d="M48 94 L72 94 L60 110 Z" fill="{RS}" stroke="{R}" stroke-width="2.5" stroke-linejoin="round"/>'
    return s


def kost():
    o = "".join(f'<circle cx="{x}" cy="{y}" r="11.5" fill="{T}"/>' for x, y in [(30, 52), (30, 72), (94, 52), (94, 72)])
    o += f'<rect x="30" y="50.5" width="64" height="23" fill="{T}"/>'
    i = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{B}"/>' for x, y in [(30, 52), (30, 72), (94, 52), (94, 72)])
    i += f'<rect x="30" y="53" width="64" height="18" fill="{B}"/>'
    pore = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{R}" stroke-width="1.8"/>' for x, y, r in [(46, 60, 3), (56, 65, 2.2), (64, 58, 3.2), (74, 64, 2.4), (82, 59, 2)])
    return o + i + pore


def leptir():
    k = f'stroke="{T}" stroke-width="2.5"'
    return (f'<ellipse cx="44" cy="50" rx="15" ry="21" transform="rotate(-28 44 50)" fill="{R}" {k}/>'
            f'<ellipse cx="80" cy="50" rx="15" ry="21" transform="rotate(28 80 50)" fill="{R}" {k}/>'
            f'<ellipse cx="47" cy="78" rx="10" ry="14" transform="rotate(30 47 78)" fill="{B}" {k}/>'
            f'<ellipse cx="77" cy="78" rx="10" ry="14" transform="rotate(-30 77 78)" fill="{B}" {k}/>'
            f'<line x1="62" y1="38" x2="62" y2="92" stroke="{T}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M62 38 Q56 26 50 24 M62 38 Q68 26 74 24" fill="none" stroke="{T}" stroke-width="2.5" stroke-linecap="round"/>')


def pahulja():
    s = ""
    for ug in (0, 60, 120):
        s += (f'<g transform="rotate({ug} 62 62)"><line x1="62" y1="22" x2="62" y2="102" stroke="{Z}" stroke-width="4" stroke-linecap="round"/>'
              f'<path d="M52 30 L62 40 L72 30 M52 94 L62 84 L72 94" fill="none" stroke="{Z}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return s + f'<circle cx="62" cy="62" r="7" fill="{B}" stroke="{R}" stroke-width="3"/>'


def figura(dete=False, tacke=None, lopta=False):
    g = 0.82 if dete else 1
    def p(x, y): return (62 + (x - 62) * g, 62 + (y - 62) * g + (8 if dete else 0))
    seg = [(*p(62, 46), *p(62, 78)), (*p(62, 54), *p(42, 70)), (*p(62, 54), *p(82, 68)), (*p(62, 78), *p(50, 102)), (*p(62, 78), *p(74, 102))]
    s = "".join(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="{T}" stroke-width="5" stroke-linecap="round"/>' for a, b, c, d in seg)
    hx, hy = p(62, 34)
    s += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{(12 if dete else 10)}" fill="{B}" stroke="{T}" stroke-width="3"/>'
    for x, y in (tacke or []):
        px, py = p(x, y)
        s += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7" fill="{R}" opacity=".22"/><circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="{R}"/>'
    if lopta:
        s += f'<circle cx="98" cy="92" r="9" fill="{Z}"/><path d="M89 92 H107 M98 83 V101" stroke="{B}" stroke-width="2"/>'
    return s


def koleno():
    o, i = _linije([(62, 16, 62, 48), (62, 76, 62, 108)], 13)
    k = f'fill="{B}" stroke="{T}" stroke-width="2.5"'
    return (o + i + f'<rect x="44" y="42" width="36" height="16" rx="8" {k}/><rect x="46" y="68" width="32" height="12" rx="6" {k}/>'
            f'<path d="M46 63 l4 -3 l4 3 l4 -3 l4 3 l4 -3 l4 3 l4 -3 l4 3" fill="none" stroke="{R}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')


def oko_kap():
    oko = (f'<path d="M24 50 Q62 18 100 50 Q62 82 24 50 Z" fill="{B}" stroke="{T}" stroke-width="3" stroke-linejoin="round"/>'
           f'<circle cx="62" cy="50" r="13" fill="{Z}"/><circle cx="62" cy="50" r="5.5" fill="{T}"/><circle cx="66" cy="46" r="2.2" fill="{B}"/>')
    kap = f'<path d="M62 70 C62 70 48 88 48 97 a14 14 0 0 0 28 0 C76 88 62 70 62 70 Z" fill="{RS}" stroke="{R}" stroke-width="3" stroke-linejoin="round"/>'
    return oko + kap


def stopalo():
    noga = f'<path d="M36 18 L58 18 L60 66 Q64 76 78 80 L100 84 Q112 87 110 98 Q108 106 96 106 L44 106 Q32 106 32 94 Z" fill="{B}" stroke="{T}" stroke-width="3" stroke-linejoin="round"/>'
    palac = f'<circle cx="100" cy="95" r="15" fill="{R}" opacity=".22"/><circle cx="100" cy="95" r="6.5" fill="{R}"/>'
    return noga + palac


def sudovi():
    grane = [(62, 104, 62, 70), (62, 70, 40, 46), (62, 70, 86, 44), (40, 46, 30, 24), (40, 46, 50, 22), (86, 44, 78, 22), (86, 44, 100, 28)]
    o, i = _linije(grane[:3], 8)
    o2, i2 = _linije(grane[3:], 4)
    upala = f'<circle cx="86" cy="44" r="13" fill="{R}" opacity=".22"/><circle cx="86" cy="44" r="5" fill="{R}"/>'
    return o + i + o2 + i2 + upala


def stepenice():
    st = f'<path d="M18 108 H50 V90 H74 V72 H98 V54 H112" fill="none" stroke="{Z}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    return st

ILUSTRACIJE = {
    "reumatoidni-artritis": lambda: _svg(saka(), "Šaka sa upaljenim zglobovima"),
    "psorijazni-artritis": lambda: _svg(saka(Z, nokti=True), "Šaka sa promenama na noktima"),
    "lupus": lambda: _svg(leptir(), "Leptir, simbol lupusa"),
    "sistemska-skleroza": lambda: _svg(pahulja(), "Pahulja, simbol osetljivosti na hladnoću"),
    "aksijalni-spondiloartritis": lambda: _svg(kicma(), "Kičma"),
    "fibromijalgija": lambda: _svg(figura(tacke=[(50, 52), (74, 52), (62, 64), (56, 80), (68, 80)]), "Telo sa bolnim tačkama"),
    "osteoporoza": lambda: _svg(kost(), "Kost sa smanjenom gustinom"),
    "osteoartroza": lambda: _svg(koleno(), "Zglob kolena"),
    "juvenilni-artritis": lambda: _svg(figura(dete=True, tacke=[(56, 90)], lopta=True), "Dete sa loptom"),
    "sjogrenov-sindrom": lambda: _svg(oko_kap(), "Oko i kap, simbol suvoće"),
    "giht": lambda: _svg(stopalo(), "Stopalo sa upaljenim nožnim palcem"),
    "polimijalgija-reumatika": lambda: _svg(figura(tacke=[(46, 56), (78, 56), (56, 80), (68, 80)]), "Telo sa bolnim ramenima i kukovima"),
    "vaskulitisi": lambda: _svg(sudovi(), "Krvni sud koji se grana"),
    "dermatomiozitis-polimiozitis": lambda: _svg(stepenice() + figura(tacke=[(46, 58), (78, 58), (55, 88), (69, 88)]), "Osoba kojoj je teško da se penje uz stepenice"),
}
