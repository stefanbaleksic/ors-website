"""Paket za probnu objavu u podfolderu (npr. stefanbaleksic.com/temp/ors/).

Pokretanje (posle `python3 build.py`):  python3 alati/test_paket.py
Pravi dist-test/ i ors-test.zip: bez .htaccess/sitemap-a, sa noindex (bez trake "Probna verzija").
Svi linkovi na sajtu su relativni, pa radi u bilo kom podfolderu.
"""
import os, shutil, glob, zipfile

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(KOREN, "dist")
T = os.path.join(KOREN, "dist-test")
TRAKA = {
    "lat": "Probna verzija novog sajta ORS-a. Zvanični sajt udruženja je ors.rs.",
    "cir": "Пробна верзија новог сајта ОРС-а. Званични сајт удружења је ors.rs.",
    "en": "Test version of the new ORS website. The official site of the association is ors.rs.",
}
STIL = 'style="background:#FFF1DC;color:#5A3700;text-align:center;font-size:.85rem;padding:8px 16px;font-weight:700"'

shutil.rmtree(T, ignore_errors=True)
shutil.copytree(D, T)
for x in (".htaccess", "sitemap.xml", "_redirects"):
    p = os.path.join(T, x)
    if os.path.exists(p):
        os.remove(p)
with open(os.path.join(T, "robots.txt"), "w") as f:
    f.write("User-agent: *\nDisallow: /\n")
PROBNA = "https://stefanbaleksic.com/temp/ors"
n = 0
for f in glob.glob(T + "/*.html") + glob.glob(T + "/lat/*.html") + glob.glob(T + "/en/*.html"):
    s = open(f, encoding="utf-8").read()
    jez = "lat" if "/lat/" in f else "en" if "/en/" in f else "cir"
    if 'name="robots"' not in s:
        s = s.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n<meta name="viewport"', 1)
    # slika za deljenje i og:url vode na probnu adresu, da pregled radi na Viberu/Fejsbuku
    s = s.replace('content="https://www.ors.rs/static/img/og-', 'content="' + PROBNA + '/static/img/og-')
    s = s.replace('<meta property="og:url" content="https://www.ors.rs/', '<meta property="og:url" content="' + PROBNA + '/')
    # stranica 404 koristi <base href="/">; na probnoj adresi sajt je u podfolderu
    s = s.replace('<base href="/', '<base href="/temp/ors/', 1)
    # traka "Probna verzija" uklonjena na Stefanov zahtev (25. 11. 2026); noindex i robots ostaju
    open(f, "w", encoding="utf-8").write(s)
    n += 1
z = os.path.join(KOREN, "ors-test.zip")
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for kor, _, fajlovi in os.walk(T):
        for ime in fajlovi:
            p = os.path.join(kor, ime)
            zf.write(p, os.path.relpath(p, T))
print("dist-test/: %d stranica, paket %s (%.0f MB)" % (n, z, os.path.getsize(z) / 1e6))
# Napomena: za probni sajt sa demo asistentom, posle ovoga pokrenuti
#   python3 ../asistent/pripremi.py --demo --dist dist-test --indeks /tmp/indeks.json
# pa ponovo zipovati dist-test (vidi asistent/README.md).
