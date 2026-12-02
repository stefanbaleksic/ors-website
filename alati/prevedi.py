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
  --probno          prevede samo prvih 20 segmenata, da proverite ključ i kvalitet
  --koliko          samo ispiše koliko znakova čeka prevod (ništa ne šalje)
  --najvise N       prevede najviše N znakova (ostatak sledeći put); automatska objava koristi 150000

Novi prevodi idu u src/prevodi/pregled/<stranica>.json, jedan fajl po stranici. U CMS-u
(Engleski prevod) se pregledaju, ispravljaju i označavaju kao provereni; build ih koristi odmah.
Stari, već provereni prevodi su u src/prevodi/en.json; skripta ih ne dira.
"""
import html, json, os, re, sys, time, urllib.request, urllib.parse

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECNIK = os.path.join(KOREN, "src", "prevodi", "en.json")
NEDOSTAJE = os.path.join(KOREN, "src", "prevodi", "en-nedostaje.json")
URL = "https://translation.googleapis.com/language/translate/v2"
PREGLED = os.path.join(KOREN, "src", "prevodi", "pregled")


def ucitaj_pregled(ime):
    put = os.path.join(PREGLED, ime)
    return json.load(open(put, encoding="utf-8")) if os.path.exists(put) else {"stranica": "", "segmenti": []}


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
    stranice = json.load(open(NEDOSTAJE, encoding="utf-8"))   # segment -> stranica
    recnik = json.load(open(RECNIK, encoding="utf-8")) if os.path.exists(RECNIK) else {}
    for f in os.listdir(PREGLED) if os.path.isdir(PREGLED) else []:
        if f.endswith(".json"):
            recnik.update({x["sr"]: x["en"] for x in ucitaj_pregled(f)["segmenti"] if x.get("en")})
    nedostaje = [k for k in stranice if k not in recnik]
    znakova = sum(len(k) for k in nedostaje)
    print("Čeka prevod: %d segmenata, %d znakova." % (len(nedostaje), znakova))
    if "--koliko" in sys.argv or not nedostaje:
        return
    kljuc = os.environ.get("GOOGLE_TRANSLATE_API_KEY")
    if not kljuc:
        raise SystemExit("Nedostaje GOOGLE_TRANSLATE_API_KEY (vidi uputstvo na vrhu ove skripte).")
    if "--probno" in sys.argv:
        nedostaje = nedostaje[:20]
    if "--najvise" in sys.argv:
        granica, zbir, izbor = int(sys.argv[sys.argv.index("--najvise") + 1]), 0, []
        for k in nedostaje:
            if zbir + len(k) > granica:
                break
            izbor.append(k); zbir += len(k)
        nedostaje = izbor
    paket, duzina, gotovo = [], 0, 0
    def posalji():
        nonlocal paket, duzina, gotovo
        po_stranici = {}
        for k, t in zip(paket, prevedi_paket(paket, kljuc)):
            po_stranici.setdefault(stranice[k], []).append({"sr": k, "en": t, "proveren": False})
        for stranica, novi in po_stranici.items():   # čuva posle svakog paketa
            ime = os.path.splitext(stranica.replace("/", "-"))[0] + ".json"
            d = ucitaj_pregled(ime)
            d["stranica"] = stranica
            d["segmenti"] += novi
            os.makedirs(PREGLED, exist_ok=True)
            with open(os.path.join(PREGLED, ime), "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=1)
                f.write("\n")
        gotovo += len(paket)
        paket, duzina = [], 0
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
