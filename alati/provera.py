"""Provera pre objave: mrtvi unutrašnji linkovi, a po želji i axe (pristupačnost) i Lighthouse.

Pokretanje (iz foldera sajta, posle `python3 build.py`):
    python3 alati/provera.py              # samo linkovi (bez dodatnih programa)
    python3 alati/provera.py --axe        # + axe na izabranim stranicama (svetla i tamna tema)
    python3 alati/provera.py --axe --nove 8   # + i 8 najnovijih vesti (automatska provera na GitHub-u)
    python3 alati/provera.py --lighthouse # + Lighthouse za početnu stranu
Za --axe i --lighthouse potreban je Node.js; jednom pokrenite u folderu alati/:
    npm install axe-core playwright lighthouse && npx playwright install chromium
Izlazni kod je 1 ako ima grešaka, pa skripta može da stoji i u automatskoj proveri.
"""
import argparse, html, os, re, subprocess, sys, threading, time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(KOREN, "dist")
AXE_STRANE = ["index.html", "bolest-reumatoidni-artritis.html", "lek-etanercept.html", "cesta-pitanja.html",
              "kontakt.html", "clanstvo.html", "arhiva.html", "privatnost.html", "pristupacnost.html",
              "vodic-t2t.html", "lat/index.html", "en/index.html"]


def linkovi():
    greske, ids = [], {}
    strane = []
    for d, _, fajlovi in os.walk(DIST):
        if os.path.relpath(d, DIST).split(os.sep)[0] == "bilten":   # mejlovi: pune adrese i oznaka za odjavu
            continue
        for f in fajlovi:
            if f.endswith(".html"):
                strane.append(os.path.join(d, f))
    for p in strane:
        ids[p] = set(re.findall(r'\sid="([^"]+)"', open(p, encoding="utf-8").read()))
    for p in strane:
        s = open(p, encoding="utf-8").read()
        s = re.sub(r"<script\b.*?</script>", "", s, flags=re.S)
        for atr, url in re.findall(r'\s(href|src)="([^"]*)"', s):
            url = html.unescape(url).strip()
            if not url or re.match(r"^(https?:|mailto:|tel:|data:|javascript:|//)", url):
                continue
            u = urlsplit(url)
            osnova = DIST if u.path.startswith("/") else os.path.dirname(p)
            cilj = os.path.normpath(os.path.join(osnova, unquote(u.path).lstrip("/"))) if u.path else p
            if os.path.isdir(cilj):
                cilj = os.path.join(cilj, "index.html")
            rel = os.path.relpath(p, DIST)
            if not os.path.exists(cilj):
                greske.append("%s: ne postoji %s" % (rel, url))
            elif u.fragment and cilj.endswith(".html") and cilj in ids and unquote(u.fragment) not in ids[cilj]:
                greske.append("%s: nema sidra #%s u %s" % (rel, u.fragment, os.path.relpath(cilj, DIST)))
    return len(strane), sorted(set(greske))


def nove_vesti(n):
    """N vesti sa najvećim brojem (najnovije), da automatska provera uhvati grešku u tek objavljenom tekstu."""
    if n <= 0:
        return []
    ids = sorted((int(m.group(1)) for f in os.listdir(DIST) for m in [re.match(r"vest-(\d+)\.html$", f)] if m), reverse=True)
    return ["vest-%d.html" % i for i in ids[:n]]


def server():
    h = partial(SimpleHTTPRequestHandler, directory=DIST)
    h.log_message = lambda *a: None
    srv = ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, "http://127.0.0.1:%d/" % srv.server_address[1]


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--axe", action="store_true")
    a.add_argument("--lighthouse", action="store_true")
    a.add_argument("--nove", type=int, default=0, help="axe proverava i N najnovijih vesti (vest-ID.html)")
    o = a.parse_args()
    if not os.path.isdir(DIST):
        sys.exit("Nema foldera dist/. Prvo pokrenite: python3 build.py")
    n, greske = linkovi()
    print("Linkovi: %d stranica, %d grešaka" % (n, len(greske)))
    for g in greske[:200]:
        print("  ", g)
    lose = bool(greske)
    if o.axe or o.lighthouse:
        srv, adresa = server()
        alati = os.path.dirname(os.path.abspath(__file__))
        if o.axe:
            r = subprocess.run(["node", os.path.join(alati, "provera-axe.js"), adresa] + AXE_STRANE + nove_vesti(o.nove), cwd=alati)
            lose |= r.returncode != 0
        if o.lighthouse:
            izvestaj = os.path.join(KOREN, "lighthouse.html")
            r = subprocess.run(["npx", "--no-install", "lighthouse", adresa, "--quiet", "--chrome-flags=--headless",
                                "--only-categories=performance,accessibility,best-practices,seo",
                                "--output=html", "--output-path=" + izvestaj], cwd=alati)
            print("Lighthouse izveštaj: %s" % izvestaj if r.returncode == 0 else "Lighthouse nije uspeo.")
            lose |= r.returncode != 0
        srv.shutdown()
    print("U redu." if not lose else "Ima problema (vidi iznad).")
    sys.exit(1 if lose else 0)


if __name__ == "__main__":
    main()
