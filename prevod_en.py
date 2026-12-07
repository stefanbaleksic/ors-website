"""Engleska verzija sajta: prevod gotovog HTML-a po segmentima, iz rečnika src/prevodi/en.json.

Segment je unutrašnji HTML "listnog" bloka (p, li, h1–h6, td, summary…) ili samostalan tekst
van takvih blokova. Vrednosti atributa (linkovi, klase) i brojevi zamenjuju se oznakama ⟦0⟧, ⟦1⟧…
tako da isti tekst ima isti ključ na svakoj stranici. Segmenti bez prevoda ostaju na srpskom
i beleže se u src/prevodi/en-nedostaje.json; popunjava ih alati/prevedi.py (mašinski prevod).
"""
import html, json, os, re

LIST = "p|li|h1|h2|h3|h4|h5|h6|td|th|summary|dt|dd|label|button|figcaption|title|option"
BLOK = LIST + "|time|ul|ol|div|table|tbody|thead|tr|section|article|nav|aside|header|footer|details|blockquote|form|main|figure|dl"
LIST_RE = re.compile(r"<(%s)(\s[^>]*)?>((?:(?!<(?:%s)[\s>/]).)*?)</\1>" % (LIST, BLOK), re.S)
ATR_PREVOD = ("alt", "title", "aria-label", "placeholder", "data-label")
SLOVO = re.compile(r"[A-Za-zČčĆćŽžŠšĐđ]")
MESECI_GEN = ["januara", "februara", "marta", "aprila", "maja", "juna", "jula", "avgusta", "septembra", "oktobra", "novembra", "decembra"]
MESECI_NOM = ["Januar", "Februar", "Mart", "April", "Maj", "Jun", "Jul", "Avgust", "Septembar", "Oktobar", "Novembar", "Decembar"]
MESECI_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def kljuc(seg):
    """Vrati (ključ, vrednosti) za segment: atributi (osim prevodivih) i brojevi -> ⟦n⟧."""
    vrednosti = []

    def oznaka(v):
        vrednosti.append(v)
        return "⟦%d⟧" % (len(vrednosti) - 1)

    def atr(m):
        ime, v = m.group(1), m.group(2)
        if ime in ATR_PREVOD:
            return m.group(0)
        return ' %s="%s"' % (ime, oznaka(v))

    def tag(m):
        return re.sub(r'\s([\w:-]+)="([^"]*)"', atr, m.group(0))
    s = re.sub(r"<[a-zA-Z][^>]*>", tag, seg)
    # brojevi van tagova
    delovi = re.split(r"(<[^>]+>)", s)
    for i, d in enumerate(delovi):
        if not d.startswith("<"):
            delovi[i] = re.sub(r"\d+(?:[.,]\d+)*", lambda m: oznaka(m.group(0)), d)
    s = re.sub(r"\s+", " ", "".join(delovi)).strip()
    return s, vrednosti


def en_broj(v):
    """Srpski zapis broja u engleski: 1.500 -> 1,500 (hiljade), 2,5 -> 2.5 (decimale)."""
    if re.fullmatch(r"[1-9]\d{0,2}(\.\d{3})+(,\d+)?", v):
        return v.replace(".", "\x00").replace(",", ".").replace("\x00", ",")
    if re.fullmatch(r"\d+,\d+", v):
        return v.replace(",", ".")
    return v


def redni(v):
    """Engleski redni broj: 1 -> 1st, 2 -> 2nd, 3 -> 3rd, 11 -> 11th, 21 -> 21st."""
    if not v.isdigit():
        return v
    n = int(v)
    s = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return v + s


def vrati(prevod, vrednosti):
    """Vrati vrednosti na mesto oznaka. Brojevi u tekstu dobijaju engleski zapis (1,500 i 2.5);
    oznaka ⟦n⟧{ord} daje redni broj (14th), za srpsko „14. put“."""
    def zameni(m):
        i = int(m.group(1))
        if i >= len(vrednosti):
            return ""
        v = vrednosti[i]
        if prevod[max(0, m.start() - 2):m.start()] == '="':  # vrednost atributa ostaje kakva jeste
            return v
        if not re.search(r"\b(?:pages?|str\.)\s*$", prevod[max(0, m.start() - 8):m.start()]):  # „strane 26,27“
            v = en_broj(v)
        return redni(v) if m.group(2) else v
    return re.sub(r"⟦(\d+)⟧(\{ord\})?", zameni, prevod)


class PrevodilacEn:
    def __init__(self, recnik_put, nedostaje_put):
        self.recnik_put, self.nedostaje_put = recnik_put, nedostaje_put
        self.recnik = json.load(open(recnik_put, encoding="utf-8")) if os.path.exists(recnik_put) else {}
        # mašinski prevodi koji čekaju pregled u CMS-u (src/prevodi/pregled/<stranica>.json, alati/prevedi.py)
        pregled = os.path.join(os.path.dirname(recnik_put), "pregled")
        if os.path.isdir(pregled):
            for ime in sorted(os.listdir(pregled)):
                if ime.endswith(".json"):
                    for x in json.load(open(os.path.join(pregled, ime), encoding="utf-8")).get("segmenti", []):
                        if x.get("sr") and x.get("en"):
                            self.recnik.setdefault(x["sr"], x["en"])
        self.nedostaje = {}

    def _prevedi(self, seg, stranica):
        k, vr = kljuc(seg)
        if not SLOVO.search(re.sub(r"<[^>]+>|⟦\d+⟧", "", k)):
            return seg, True
        if k in self.recnik:
            return vrati(self.recnik[k], vr), True
        self.nedostaje.setdefault(k, stranica)
        return seg, False

    def datumi(self, s):
        s = re.sub(r"\b(\d{1,2})\. (%s) (\d{4})\." % "|".join(MESECI_GEN), lambda m: "%s %s %s" % (m.group(1), MESECI_EN[MESECI_GEN.index(m.group(2))], m.group(3)), s)
        s = re.sub(r"\b(%s) (\d{4})\b" % "|".join(MESECI_NOM), lambda m: "%s %s" % (MESECI_EN[MESECI_NOM.index(m.group(1))], m.group(2)), s)
        return s

    def stranica(self, doc, ime):
        """Prevedi ceo HTML dokument. Vraća (html, broj_neprevedenih)."""
        zasticeno = []

        def zastiti(m):
            zasticeno.append(m.group(0))
            return "\x00%d\x00" % (len(zasticeno) - 1)
        s = re.sub(r"<(script|style)\b.*?</\1>", zastiti, doc, flags=re.S)
        fali = [0]

        def blok(m):
            tag, atr, unutra = m.group(1), m.group(2) or "", m.group(3)
            if not unutra.strip():
                return m.group(0)
            if tag == "title" and unutra.endswith(" | ORS"):
                t, ok = self._prevedi(unutra[:-6], ime)
                if not ok:
                    fali[0] += 1
                return "<title>%s | ORS</title>" % t
            if "data-en-izostavi" in atr:  # opcioni tekst (npr. izvod u listi): bez prevoda se izostavlja
                k_ok = self._prevedi(unutra, ime)
                return ("<%s%s>%s</%s>" % (tag, atr, k_ok[0], tag)) if k_ok[1] else ""
            omot = re.fullmatch(r"(\s*<(a|strong|em|b)\b[^>]*>)((?:(?!<\2\b).)*?)(</\2>\s*)", unutra, re.S)
            if omot:  # ceo sadržaj je jedan link ili naglasak: prevedi samo tekst (isti ključ kao naslov članka)
                t, ok = self._prevedi(omot.group(3), ime)
                t = omot.group(1) + t + omot.group(4)
            else:
                t, ok = self._prevedi(unutra, ime)
            if not ok:
                fali[0] += 1
            return "<%s%s>%s</%s>" % (tag, atr, t, tag)
        # prvo listni blokovi; prevedeni dobijaju oznaku da ih tekstualni prolaz preskoči
        s = LIST_RE.sub(lambda m: "\x01" + blok(m) + "\x02", s)

        # tekst van listnih blokova
        delovi = re.split(r"(\x01.*?\x02|<[^>]+>)", s, flags=re.S)
        for i, d in enumerate(delovi):
            if not d or d.startswith("\x01") or d.startswith("<"):
                continue
            if SLOVO.search(re.sub(r"\x00\d+\x00", "", d)):
                pre, jezgro, posle = re.match(r"(\s*)(.*?)(\s*)$", d, re.S).groups()
                t, ok = self._prevedi(jezgro, ime)
                if not ok:
                    fali[0] += 1
                delovi[i] = pre + t + posle
        s = "".join(delovi).replace("\x01", "").replace("\x02", "")

        # atributi: alt, title, aria-label, placeholder, meta opis
        def atr(m):
            ime_a, v = m.group(1), m.group(2)
            t, _ = self._prevedi(html.unescape(v), ime)
            return ' %s="%s"' % (ime_a, html.escape(t, quote=True))
        s = re.sub(r'\s(alt|title|aria-label|placeholder|data-gotovo|data-label)="([^"]+)"', atr, s)
        s = re.sub(r'(<meta (?:name="description"|property="og:(?:title|description)") content=")([^"]*)"',
                   lambda m: m.group(1) + html.escape(self._prevedi(html.unescape(m.group(2)), ime)[0], quote=True) + '"', s)
        s = re.sub(r"\x00(\d+)\x00", lambda m: zasticeno[int(m.group(1))], s)
        s = re.sub(r"\x00(\d+)\x00", lambda m: zasticeno[int(m.group(1))], s)
        return s, fali[0]

    def sacuvaj_nedostaje(self):
        with open(self.nedostaje_put, "w", encoding="utf-8") as f:
            json.dump(self.nedostaje, f, ensure_ascii=False, indent=1)
