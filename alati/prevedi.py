#!/usr/bin/env python3
"""Mašinski prevod na engleski za sve što još nije prevedeno.

1. python3 build.py            (napravi spisak src/prevodi/en-nedostaje.json)
2. python3 alati/prevedi.py    (prevede spisak i doda ga u src/prevodi/en.json)
3. python3 build.py            (engleske stranice su sada prevedene)

Koristi Google Cloud Translation (osnovna verzija, v2). Potreban je API ključ:
  export GOOGLE_TRANSLATE_API_KEY=...      (macOS/Linux)
Ključ se pravi u Google Cloud konzoli: APIs & Services › Credentials › Create API key,
uz uključen "Cloud Translation API". Prvih 500.000 znakova mesečno je besplatno.

Opcije:
  --probno     prevede samo prvih 20 segmenata, da proverite ključ i kvalitet
  --koliko     samo ispiše koliko znakova čeka prevod (ništa ne šalje)

Ručne ispravke prevoda unesite direktno u src/prevodi/en.json; skripta ih ne dira.
"""
import html, json, os, re, sys, time, urllib.request, urllib.parse

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECNIK = os.path.join(KOREN, "src", "prevodi", "en.json")
NEDOSTAJE = os.path.join(KOREN, "src", "prevodi", "en-nedostaje.json")
URL = "https://translation.googleapis.com/language/translate/v2"


def zastiti(t):
    # oznake ⟦n⟧ i data-notr delovi se ne prevode
    t = re.sub(r"⟦(\d+)⟧", r'<span class="notranslate" data-o="\1">#</span>', t)
    return t


def vrati(t):
    t = re.sub(r'<span class="notranslate" data-o="(\d+)">[^<]*</span>', r"⟦\1⟧", t)
    return t


def prevedi_paket(segmenti, kljuc):
    podaci = urllib.parse.urlencode([("q", zastiti(s)) for s in segmenti] +
                                    [("source", "sr"), ("target", "en"), ("format", "html"), ("key", kljuc)]).encode()
    for pokusaj in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(URL, data=podaci), timeout=120) as r:
                odg = json.load(r)
            return [vrati(x["translatedText"]) for x in odg["data"]["translations"]]
        except Exception as e:
            print("  greška, pokušavam ponovo:", e)
            time.sleep(2 ** pokusaj * 3)
    raise SystemExit("Prevod nije uspeo. Proverite ključ i internet vezu.")


def main():
    if not os.path.exists(NEDOSTAJE):
        raise SystemExit("Prvo pokrenite: python3 build.py")
    nedostaje = list(json.load(open(NEDOSTAJE, encoding="utf-8")))
    recnik = json.load(open(RECNIK, encoding="utf-8")) if os.path.exists(RECNIK) else {}
    nedostaje = [k for k in nedostaje if k not in recnik]
    znakova = sum(len(k) for k in nedostaje)
    print("Čeka prevod: %d segmenata, %d znakova." % (len(nedostaje), znakova))
    if "--koliko" in sys.argv or not nedostaje:
        return
    kljuc = os.environ.get("GOOGLE_TRANSLATE_API_KEY")
    if not kljuc:
        raise SystemExit("Nedostaje GOOGLE_TRANSLATE_API_KEY (vidi uputstvo na vrhu ove skripte).")
    if "--probno" in sys.argv:
        nedostaje = nedostaje[:20]
    paket, duzina, gotovo = [], 0, 0
    def posalji():
        nonlocal paket, duzina, gotovo
        for k, t in zip(paket, prevedi_paket(paket, kljuc)):
            recnik[k] = t
        gotovo += len(paket)
        paket, duzina = [], 0
        with open(RECNIK, "w", encoding="utf-8") as f:  # čuva posle svakog paketa
            json.dump(recnik, f, ensure_ascii=False, indent=1)
        print("  prevedeno %d / %d" % (gotovo, len(nedostaje)))
    for k in nedostaje:
        if paket and (len(paket) >= 100 or duzina + len(k) > 25000):
            posalji()
        paket.append(k); duzina += len(k)
    if paket:
        posalji()
    print("Gotovo. Sada pokrenite: python3 build.py")


if __name__ == "__main__":
    main()
