#!/usr/bin/env python3
"""Snimanje teksta stranica srpskim neuralnim glasom (Azure AI Speech, sr-RS), bez dodatnih biblioteka.

Pokreće se na računaru koji ima pristup internetu (ne iz kontejnera), posle `python3 build.py`:

    export AZURE_SPEECH_KEY=...        # ključ iz Azure portala (Speech resurs, plan Free F0)
    export AZURE_SPEECH_REGION=westeurope
    python3 alati/glas.py              # snima samo stranice čiji se tekst promenio
    python3 alati/glas.py --procena    # samo izračuna broj znakova, ništa ne šalje

Snimci idu u static/audio/<stranica>.mp3, a static/audio/audio.json pamti otisak teksta,
pa se stranica ponovo snima samo kad joj se tekst promeni. Isti snimak važi za latinicu i ćirilicu.
Šalje se samo javni tekst stranice, bez ikakvih podataka o posetiocima.
"""
import hashlib, html, json, os, re, sys, time, urllib.request
from html.parser import HTMLParser

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(KOREN, "dist")
AUDIO = os.path.join(KOREN, "static", "audio")
GLAS = os.environ.get("ORS_GLAS", "sr-RS-SophieNeural")   # ili sr-RS-NicholasNeural
DELOVI = 3500   # znakova po jednom zahtevu

# Stranice koje se snimaju: sve osim vesti iz arhive, tema, pravnih i tehničkih stranica
ISKLJUCI = re.compile(r"^(vest-|tema-|arhiva|komponente|404|privatnost|pristupacnost|bilten|pretraga)")


class Tekst(HTMLParser):
    """Izvlači isto što čita dugme „Čitaj naglas“: h1 pa h2, h3, p, li... iz <article class="tekst">."""
    BLOK = {"h2", "h3", "p", "li", "dt", "dd", "td", "th", "summary"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.delovi, self.u_clanku, self.dubina, self.preskoci, self.h1 = [], False, 0, 0, None
        self.tren, self.stek = None, []

    def handle_starttag(self, tag, a):
        a = dict(a)
        klase = (a.get("class") or "").split()
        if tag == "h1" and self.h1 is None:
            self.h1 = ""
            self.tren = "h1"
        if tag == "article" and "tekst" in klase:
            self.u_clanku = True
        if not self.u_clanku:
            return
        self.stek.append(tag)
        if "hidden" in a or a.get("aria-hidden") == "true" or "dugme" in klase or "ne-citaj" in klase or "ne-stampaj" in klase or tag in ("nav", "script", "style", "template", "svg"):
            self.preskoci += 1
            self.stek[-1] = "#" + tag
        if tag in self.BLOK and not self.preskoci:
            self.delovi.append("")

    def handle_endtag(self, tag):
        if tag == "h1" and self.tren == "h1":
            self.tren = None
        if not self.u_clanku:
            return
        if tag == "article":
            self.u_clanku = False
        while self.stek:
            t = self.stek.pop()
            if t.startswith("#"):
                self.preskoci -= 1
            if t.lstrip("#") == tag:
                break

    def handle_data(self, d):
        if self.tren == "h1":
            self.h1 += d
        elif self.u_clanku and not self.preskoci and self.delovi:
            self.delovi[-1] += d


def tekst_stranice(put):
    p = Tekst()
    p.feed(open(put, encoding="utf-8").read())
    delovi = [re.sub(r"\s+", " ", d).strip() for d in ([p.h1 or ""] + p.delovi)]
    return [d for d in delovi if d]


def ssml(tekst):
    t = html.escape(tekst, quote=False)
    return ('<speak version="1.0" xml:lang="sr-RS"><voice name="%s"><prosody rate="-6%%">%s</prosody></voice></speak>' % (GLAS, t)).encode("utf-8")


def snimi(tekst, kljuc, region):
    req = urllib.request.Request(
        "https://%s.tts.speech.microsoft.com/cognitiveservices/v1" % region, data=ssml(tekst), method="POST",
        headers={"Ocp-Apim-Subscription-Key": kljuc, "Content-Type": "application/ssml+xml",
                 "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3", "User-Agent": "ors-sajt-glas"})
    for pokusaj in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and pokusaj < 3:
                time.sleep(5 * (pokusaj + 1))
                continue
            raise


def podeli(delovi):
    """Spaja pasuse u zahteve do DELOVI znakova; između pasusa ostaje kratka pauza (tačka i novi red)."""
    out, tren = [], ""
    for d in delovi:
        d = d if d[-1] in ".!?:" else d + "."
        if tren and len(tren) + len(d) > DELOVI:
            out.append(tren)
            tren = ""
        tren += ("\n" if tren else "") + d
    if tren:
        out.append(tren)
    return out


def main():
    procena = "--procena" in sys.argv
    samo = [a for a in sys.argv[1:] if not a.startswith("--")]
    os.makedirs(AUDIO, exist_ok=True)
    spisak_put = os.path.join(AUDIO, "audio.json")
    spisak = json.load(open(spisak_put, encoding="utf-8")) if os.path.exists(spisak_put) else {}
    stranice = sorted(f for f in os.listdir(DIST) if f.endswith(".html") and not ISKLJUCI.match(f))
    if samo:
        stranice = [s for s in stranice if s in samo or s[:-5] in samo]
    kljuc, region = os.environ.get("AZURE_SPEECH_KEY"), os.environ.get("AZURE_SPEECH_REGION", "westeurope")
    if not procena and not kljuc:
        sys.exit("Nedostaje AZURE_SPEECH_KEY (vidi uputstvo na vrhu skripte).")
    ukupno = novih = 0
    for s in stranice:
        delovi = tekst_stranice(os.path.join(DIST, s))
        if len(delovi) < 3:
            continue
        ceo = "\n".join(delovi)
        otisak = hashlib.sha256((GLAS + ceo).encode("utf-8")).hexdigest()[:16]
        mp3 = os.path.join(AUDIO, s[:-5] + ".mp3")
        if spisak.get(s, {}).get("otisak") == otisak and os.path.exists(mp3):
            continue
        ukupno += len(ceo)
        novih += 1
        if procena:
            print("%-40s %7d znakova" % (s, len(ceo)))
            continue
        print("Snimam %s (%d znakova)..." % (s, len(ceo)), flush=True)
        zvuk = b"".join(snimi(d, kljuc, region) for d in podeli(delovi))
        open(mp3, "wb").write(zvuk)
        spisak[s] = {"otisak": otisak, "znakova": len(ceo), "glas": GLAS, "datum": time.strftime("%Y-%m-%d")}
        json.dump(spisak, open(spisak_put, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%s: %d stranica, %d znakova (besplatno je 500.000 znakova mesečno)." % ("Procena" if procena else "Snimljeno", novih, ukupno))
    if not procena and novih:
        print("Sada ponovo pokrenite python3 build.py, da stranice dobiju plejer.")


if __name__ == "__main__":
    main()
