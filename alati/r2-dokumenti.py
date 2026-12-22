"""Šalje dokumente iz static/ors-fajlovi/ u R2 bucket „ors-fajlovi“ (ključ ors-fajlovi/<putanja>).
Šalje samo nove i promenjene fajlove (poređenje MD5/ETag), ništa ne briše.
Fajl koji ne može u R2 (npr. ime sa „..“, koje Cloudflare API odbija) preskače se i ostaje u statičkim fajlovima:
sa --spisak FAJL upisuje putanje (relativno od static/ors-fajlovi/) koje JESU u R2, pa objava briše samo njih iz dist/.

Potrebno: CLOUDFLARE_API_TOKEN (dozvola Workers R2 Storage: Edit) i CLOUDFLARE_ACCOUNT_ID.
    python3 alati/r2-dokumenti.py            # šalje
    python3 alati/r2-dokumenti.py --suvo     # samo kaže šta bi poslao
Koristi ga objava.yml kad je promenljiva R2_DOKUMENTI=da; vidi cloudflare/SELIDBA.md."""
import hashlib, json, mimetypes, os, sys, urllib.error, urllib.parse, urllib.request

# Tipovi koje pregledač izvršava (HTML, SVG, XML, JS) ne idu u R2: tamo ih ne štiti CSP iz _headers.
IZVRSNI = {".html", ".htm", ".xhtml", ".svg", ".svgz", ".xml", ".js", ".mjs"}

BUCKET = os.environ.get("R2_BUCKET", "ors-fajlovi")
IZVOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "ors-fajlovi")
API = "https://api.cloudflare.com/client/v4/accounts/%s/r2/buckets/%s/objects" % (
    os.environ.get("CLOUDFLARE_ACCOUNT_ID", ""), BUCKET)
TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "")


def zahtev(metod, url, telo=None, tip=None):
    z = urllib.request.Request(url, data=telo, method=metod, headers={"Authorization": "Bearer " + TOKEN})
    if tip:
        z.add_header("Content-Type", tip)
    with urllib.request.urlopen(z, timeout=300) as o:
        return json.load(o)


def postojeci():
    """{ključ: etag} za sve objekte pod ors-fajlovi/."""
    out, kursor = {}, ""
    while True:
        q = {"prefix": "ors-fajlovi/", "per_page": 1000}
        if kursor:
            q["cursor"] = kursor
        r = zahtev("GET", API + "?" + urllib.parse.urlencode(q))
        for o in r.get("result") or []:
            out[o["key"]] = (o.get("etag") or "").strip('"')
        kursor = (r.get("result_info") or {}).get("cursor")
        if not kursor or not (r.get("result_info") or {}).get("is_truncated"):
            return out


def main():
    suvo = "--suvo" in sys.argv
    if not os.path.isdir(IZVOR):
        sys.exit("Nema %s (prvo preuzmite dokumente iz izdanja „dokumenti“)." % IZVOR)
    if not (TOKEN and os.environ.get("CLOUDFLARE_ACCOUNT_ID")):
        sys.exit("Nedostaju CLOUDFLARE_API_TOKEN i/ili CLOUDFLARE_ACCOUNT_ID.")
    ima = postojeci()
    poslato = isti = preskoceno = 0
    u_r2 = []
    for koren, _, fajlovi in os.walk(IZVOR):
        for ime in sorted(fajlovi):
            if ime.startswith("._") or ime == ".DS_Store":
                continue
            put = os.path.join(koren, ime)
            kljuc = "ors-fajlovi/" + os.path.relpath(put, IZVOR).replace(os.sep, "/")
            podaci = open(put, "rb").read()
            rel = kljuc[len("ors-fajlovi/"):]
            if ima.get(kljuc) == hashlib.md5(podaci).hexdigest():
                isti += 1
                u_r2.append(rel)
                continue
            if os.path.splitext(ime)[1].lower() in IZVRSNI:
                print("preskačem (pregledač bi ovaj tip izvršio na adresi sajta; ostaje u statičkim fajlovima, pod zaglavljima iz _headers): " + kljuc)
                preskoceno += 1
                continue
            if ".." in kljuc:
                print("preskačem (ime sa „..“ API ne prima, ostaje u statičkim fajlovima): " + kljuc)
                preskoceno += 1
                continue
            print(("bi poslao " if suvo else "šaljem ") + kljuc)
            if not suvo:
                tip = mimetypes.guess_type(ime)[0] or "application/octet-stream"
                try:
                    zahtev("PUT", API + "/" + urllib.parse.quote(kljuc, safe="/"), podaci, tip)
                except urllib.error.HTTPError as e:
                    print("::warning::R2 nije primio %s (HTTP %s); ostaje u statičkim fajlovima." % (kljuc, e.code))
                    preskoceno += 1
                    continue
            u_r2.append(rel)
            poslato += 1
    if "--spisak" in sys.argv:
        with open(sys.argv[sys.argv.index("--spisak") + 1], "w", encoding="utf-8") as f:
            f.write("\n".join(u_r2) + ("\n" if u_r2 else ""))
    print("R2 %s: %d %s, %d već isto, %d preskočeno." % (BUCKET, poslato, "za slanje" if suvo else "poslato", isti, preskoceno))


if __name__ == "__main__":
    main()
