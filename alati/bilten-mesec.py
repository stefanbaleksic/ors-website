"""Mesečni bilten mejlom: šalje dist/bilten/mesec-GGGG-MM.html (pravi ga build.py iz vesti tog meseca) preko Resend-a.

Pokreće ga .github/workflows/mesecni-bilten.yml prvog dana u mesecu, za prethodni mesec.
  python3 alati/bilten-mesec.py [GGGG-MM] [--probno]

Primaoci su posetioci koji su se prijavili na sajtu i potvrdili prijavu mejlom (CMS, plugin ors-bilten);
svako dobija svoj mejl sa svojim linkom za odjavu i odjavom jednim klikom (List-Unsubscribe-Post, RFC 8058).

Podešavanja (GitHub › Settings › Secrets and variables › Actions):
  tajna RESEND_API_KEY               isti ključ kao za mejl o objavi
  tajna BILTEN_KLJUC                 ista vrednost kao ORS_BILTEN_KLJUC u CMS-u; bez nje se pretplatnici iz CMS-a ne preuzimaju
  promenljiva BILTEN_ADRESE          (nije obavezno) dodatne adrese odvojene zarezom, npr. ljudi koji su pristanak dali
                                     pismeno; oni se odjavljuju mejlom udruženju
  promenljiva OBAVESTI_ADRESE        dok nema nijednog primaoca (ili uz --probno), bilten ide samo ovde, kao pregled
  promenljiva BILTEN_OD              pošiljalac (podrazumevano „ORS <bilten@mail.stefanbaleksic.com>“)
Ako u mesecu nije bilo vesti, ništa se ne šalje. Greška pri slanju se samo prijavi.
"""
import json, os, re, sys, urllib.parse, urllib.request
from datetime import date

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_build = open(os.path.join(KOREN, "build.py"), encoding="utf-8").read()
SAJT = re.search(r'^BILTEN_ADRESA = "([^"]+)"', _build, re.M).group(1)          # npr. https://www.ors.rs/
_obrasci = re.search(r'^OBRASCI_URL = "([^"]*)"', _build, re.M).group(1)
CMS_BILTEN = _obrasci.replace("/ors-obrasci/prijava", "/ors-bilten/") if _obrasci else ""
PUTANJA_JEZIKA = {"sr": "lat/", "en": "en/"}   # jezik iz CMS-a: sr = latinica, cir = ćirilica (koren sajta)
MESECI = ["januar", "februar", "mart", "april", "maj", "jun", "jul", "avgust", "septembar", "oktobar", "novembar", "decembar"]
ODJAVA = "mailto:udruzenje@ors.rs?subject=" + urllib.parse.quote("Odjava sa mesečnog biltena")

argumenti = [a for a in sys.argv[1:] if not a.startswith("--")]
probno = "--probno" in sys.argv
if argumenti:
    mesec = argumenti[0]
else:
    d = date.today().replace(day=1)
    mesec = "%d-%02d" % ((d.year, d.month - 1) if d.month > 1 else (d.year - 1, 12))
naslov = "Bilten ORS-a: %s %s." % (MESECI[int(mesec[5:]) - 1], mesec[:4])

put = os.path.join(KOREN, "dist", "bilten", "mesec-%s.html" % mesec)
if not os.path.exists(put):
    print("U mesecu %s nema vesti; bilten se ne šalje." % mesec)
    sys.exit(0)
telo = open(put, encoding="utf-8").read()

kljuc = os.environ.get("RESEND_API_KEY", "").strip()
lista = lambda ime: [a.strip() for a in os.environ.get(ime, "").split(",") if a.strip()]
pregled = lista("OBAVESTI_ADRESE")
if not kljuc:
    print("Bilten je napravljen (%s), ali slanje nije uključeno: nema tajne RESEND_API_KEY." % put)
    sys.exit(0)


def pretplatnici():
    """Potvrđeni pretplatnici iz CMS-a: [(adresa, link za odjavu na sajtu, adresa za odjavu jednim klikom)]."""
    tajna = os.environ.get("BILTEN_KLJUC", "").strip()
    if not tajna or not CMS_BILTEN:
        print("Pretplatnici iz CMS-a se ne preuzimaju (nema tajne BILTEN_KLJUC ili OBRASCI_URL u build.py).")
        return []
    z = urllib.request.Request(CMS_BILTEN + "primaoci", headers={"Authorization": "Bearer " + tajna, "User-Agent": "ors-bilten/1.0"})
    try:
        with urllib.request.urlopen(z, timeout=60) as o:
            redovi = json.load(o).get("primaoci", [])
    except Exception as e:
        print("::warning::Spisak pretplatnika iz CMS-a nije preuzet: %s" % e)
        return []
    return [(r["eposta"], "%s%sbilten-odjava.html#t=%s" % (SAJT, PUTANJA_JEZIKA.get(r.get("jezik"), ""), r["odjava"]),
             "%sodjava?t=%s" % (CMS_BILTEN, r["odjava"])) for r in redovi]


# (adresa, link „Odjavite se“ u mejlu, zaglavlje List-Unsubscribe)
clanovi = [(a, sajt, "<%s>, <%s>" % (klik, ODJAVA)) for a, sajt, klik in pretplatnici()]
vec = {a for a, _, _ in clanovi}
clanovi += [(a, ODJAVA, "<%s>" % ODJAVA) for a in lista("BILTEN_ADRESE") if a.lower() not in vec]
print("Pretplatnika: %d" % len(clanovi))
if probno or not clanovi:
    primaoci, naslov = [(a, ODJAVA, "<%s>" % ODJAVA) for a in pregled], "[Pregled] " + naslov
    print("Šalje se samo pregled (%s)." % ("probno" if probno else "još nema pretplatnika"))
else:
    primaoci = clanovi
if not primaoci:
    print("Nema adresa za slanje (pretplatnici / OBAVESTI_ADRESE).")
    sys.exit(0)

od = os.environ.get("BILTEN_OD", "").strip() or "ORS <bilten@mail.stefanbaleksic.com>"
poslato = 0
for i in range(0, len(primaoci), 100):   # Resend: do 100 poruka po zahtevu, svaka sa jednim primaocem
    paket = []
    for a, odjava, zaglavlje in primaoci[i:i + 100]:
        h = {"List-Unsubscribe": zaglavlje}
        if zaglavlje.startswith("<https"):
            h["List-Unsubscribe-Post"] = "List-Unsubscribe=One-Click"
        paket.append({"from": od, "to": [a], "subject": naslov, "reply_to": "udruzenje@ors.rs", "headers": h,
                      "html": telo.replace("{{UNSUBSCRIBE_URL}}", odjava.replace("&", "&amp;"))})
    zahtev = urllib.request.Request("https://api.resend.com/emails/batch", data=json.dumps(paket).encode(),
                                    headers={"Authorization": "Bearer " + kljuc, "Content-Type": "application/json", "User-Agent": "ors-bilten/1.0"})
    try:
        with urllib.request.urlopen(zahtev, timeout=60) as o:
            poslato += len(paket)
    except Exception as e:
        print("::warning::Deo biltena nije poslat (%d adresa): %s" % (len(paket), e))
print("%s: poslato %d od %d." % (naslov, poslato, len(primaoci)))
