"""Nedeljna provera spoljnih linkova (druge adrese sa sajta).

Pokretanje (posle `python3 build.py`):  python3 alati/spoljni-linkovi.py [--izlaz fajl.md]
Izlazni kod 1 znači da ima linkova koji ne rade; izveštaj ide na standardni izlaz (Markdown).
Adresa se smatra pokvarenom tek kad ne odgovori ni pri dva pokušaja (404/410, greška DNS-a ili veze).
Sajtovi koji blokiraju automatske zahteve (401/403/429/5xx) se ne prijavljuju, jer to nije greška linka.
Ni prekinuta veza ili isteklo vreme se ne računaju kao kvar (neki državni sajtovi odbijaju servere GitHub-a),
već se samo navode kao „nije moglo da se proveri“. Nepotpun lanac sertifikata (čest kod .gov.rs) se proba
ponovo bez provere sertifikata, jer ga pregledači sami dopune.
Pokvareni linkovi se zatim stavljaju u src/podaci/mrtvi-linkovi.json (tada se na sajtu prikazuju kao tekst).
"""
import argparse, concurrent.futures, os, re, socket, ssl, sys, urllib.error, urllib.request
from urllib.parse import urlsplit

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(KOREN, "dist")
IZUZETI = ("ors.rs", "stefanbaleksic.com", "workers.dev", "localhost", "example.")
UA = "Mozilla/5.0 (compatible; ORS-provera-linkova/1.0; +https://www.ors.rs)"


def prikupi():
    nadjeno = {}
    for d, _, fajlovi in os.walk(DIST):
        if "bilten" in os.path.relpath(d, DIST).split(os.sep):
            continue
        for f in fajlovi:
            if not f.endswith(".html"):
                continue
            tekst = open(os.path.join(d, f), encoding="utf-8").read()
            for m in re.finditer(r'<a\b[^>]*\bhref="(https?://[^"#]+)', tekst):
                u = m.group(1).replace("&amp;", "&")
                host = urlsplit(u).hostname or ""
                if any(x in host for x in IZUZETI):
                    continue
                nadjeno.setdefault(u, set()).add(os.path.relpath(os.path.join(d, f), DIST))
    return nadjeno


BEZ_PROVERE_SERT = ssl.create_default_context()
BEZ_PROVERE_SERT.check_hostname = False
BEZ_PROVERE_SERT.verify_mode = ssl.CERT_NONE


def proveri(u):
    """None = radi; ("kvar", opis) = link je pokvaren; ("nepoznato", opis) = nije moglo da se proveri."""
    rez = None
    for pokusaj in range(2):
        kontekst = None
        for _ in range(2):
            try:
                zahtev = urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
                with urllib.request.urlopen(zahtev, timeout=25, context=kontekst) as o:
                    o.read(1)
                    return None
            except urllib.error.HTTPError as e:
                if e.code in (404, 410):
                    rez = ("kvar", "HTTP %d" % e.code)
                    break
                return None   # blokada ili privremena greška servera: ne prijavljuje se
            except Exception as e:  # DNS, veza, sertifikat…
                razlog = getattr(e, "reason", None) or e
                if isinstance(razlog, ssl.SSLCertVerificationError) and kontekst is None:
                    kontekst = BEZ_PROVERE_SERT   # nepotpun lanac ili tuđe ime: proba ponovo
                    continue
                if isinstance(razlog, socket.gaierror):
                    rez = ("kvar", "domen ne postoji (DNS)")
                else:
                    rez = ("nepoznato", str(razlog) or type(razlog).__name__)
                break
    return rez


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--izlaz")
    arg = a.parse_args()
    linkovi = prikupi()
    with concurrent.futures.ThreadPoolExecutor(12) as ex:
        rez = dict(zip(linkovi, ex.map(proveri, linkovi)))
    lose = {u: g[1] for u, g in rez.items() if g and g[0] == "kvar"}
    nepoznato = {u: g[1] for u, g in rez.items() if g and g[0] == "nepoznato"}

    def stavka(u, g):
        return "- %s (%s), na stranicama: %s" % (u, g, ", ".join(sorted(linkovi[u])[:5]) + (" …" if len(linkovi[u]) > 5 else ""))

    red = ["### Spoljni linkovi", "",
           "Provereno spoljnih linkova: %d, ne rade: %d, nije moglo da se proveri: %d." % (len(linkovi), len(lose), len(nepoznato)), ""]
    red += [stavka(u, g) for u, g in sorted(lose.items())]
    if lose:
        red += ["", "Šta uraditi: link je pokvaren na starom sajtu ili je stranica uklonjena. Ili ga zamenite novom adresom u CMS-u, ili dodajte adresu u src/podaci/mrtvi-linkovi.json (ostaje samo tekst bez linka)."]
    if nepoznato:
        red += ["", "<details><summary>Nije moglo da se proveri (sajt ne odgovara serverima GitHub-a; obično radi u pregledaču, ne računa se kao greška)</summary>", ""]
        red += [stavka(u, g) for u, g in sorted(nepoznato.items())]
        red += ["", "</details>"]
    izlaz = "\n".join(red) + "\n"
    if arg.izlaz:
        open(arg.izlaz, "w", encoding="utf-8").write(izlaz)
    print(izlaz)
    sys.exit(1 if lose else 0)


main()
