"""Nedeljna provera živog sajta: da li se svaka stranica iz dist/ zaista otvara na objavljenoj adresi.

Pokretanje (posle `python3 build.py`):  python3 alati/zivi-sajt.py [--adresa https://...] [--izlaz fajl.md]
Adresa se uzima iz argumenta, pa iz promenljive ZIVI_SAJT, pa BILTEN_ADRESA iz build.py (probna adresa sajta).
Izlazni kod 1 znači da neka stranica na živom sajtu ne radi (404/5xx ili nema odgovora ni u dva pokušaja).
Tako se hvata ono što provera.py pre objave ne može: neuspela ili delimična objava, pogrešno preusmerenje,
ručno obrisan fajl. Unutrašnji linkovi među stranicama se već proveravaju pri svakoj objavi (provera.py).
"""
import argparse, concurrent.futures, os, re, sys, time, urllib.error, urllib.request
from urllib.parse import quote

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(KOREN, "dist")
UA = "Mozilla/5.0 (compatible; ORS-provera-sajta/1.0)"


def podrazumevana_adresa():
    m = re.search(r'^BILTEN_ADRESA\s*=\s*"([^"]+)"', open(os.path.join(KOREN, "build.py"), encoding="utf-8").read(), re.M)
    return m.group(1) if m else ""


def stranice():
    out = []
    for d, _, fajlovi in os.walk(DIST):
        rel = os.path.relpath(d, DIST)
        if rel.split(os.sep)[0] in ("bilten",):
            continue
        for f in fajlovi:
            if f.endswith(".html") and f != "404.html":
                out.append(os.path.normpath(os.path.join(rel, f)).replace(os.sep, "/"))
    return sorted(out)


def proveri(adresa, putanja):
    url = adresa.rstrip("/") + "/" + quote(putanja)
    greska = ""
    for pokusaj in range(2):
        if pokusaj:
            time.sleep(3)
        try:
            zahtev = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(zahtev, timeout=30) as o:   # prati preusmerenja (npr. bez .html)
                o.read(1)
                return None
        except urllib.error.HTTPError as e:
            greska = "HTTP %d" % e.code
            if e.code in (401, 403, 429):   # zaštita od botova, ne kvar stranice
                return None
        except Exception as e:
            greska = "%s" % (getattr(e, "reason", None) or type(e).__name__)
    return greska


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--adresa", default=os.environ.get("ZIVI_SAJT") or podrazumevana_adresa())
    a.add_argument("--izlaz")
    arg = a.parse_args()
    if not arg.adresa:
        sys.exit("Nema adrese živog sajta (--adresa ili ZIVI_SAJT).")
    sve = stranice()
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        rez = dict(zip(sve, ex.map(lambda p: proveri(arg.adresa, p), sve)))
    lose = {p: g for p, g in rez.items() if g}
    red = ["### Živi sajt (%s)" % arg.adresa, "",
           "Provereno stranica: %d, ne otvaraju se: %d." % (len(sve), len(lose)), ""]
    for p, g in list(sorted(lose.items()))[:100]:
        red.append("- %s/%s (%s)" % (arg.adresa.rstrip("/"), p, g))
    if len(lose) > 100:
        red.append("- … i još %d" % (len(lose) - 100))
    if lose:
        red += ["", "Šta uraditi: ako ih je mnogo, objava verovatno nije uspela do kraja; pokrenite ponovo Actions › Objava sajta › Run workflow. Ako je jedna ili dve, proverite da li je stranica namerno uklonjena (tada uklonite i linkove ka njoj)."]
    izlaz = "\n".join(red) + "\n"
    if arg.izlaz:
        open(arg.izlaz, "w", encoding="utf-8").write(izlaz)
    print(izlaz)
    sys.exit(1 if lose else 0)


main()
