"""Mesečni bilten mejlom: šalje dist/bilten/mesec-GGGG-MM.html (pravi ga build.py iz vesti tog meseca) preko Resend-a.

Pokreće ga .github/workflows/mesecni-bilten.yml prvog dana u mesecu, za prethodni mesec.
  python3 alati/bilten-mesec.py [GGGG-MM] [--probno]

Podešavanja (GitHub › Settings › Secrets and variables › Actions):
  tajna RESEND_API_KEY               isti ključ kao za mejl o objavi
  promenljiva BILTEN_ADRESE          adrese primalaca odvojene zarezom; svako dobija svoj mejl (ne vidi druge adrese)
  promenljiva OBAVESTI_ADRESE        dok BILTEN_ADRESE nije podešena (ili uz --probno), bilten ide samo ovde, kao pregled
  promenljiva BILTEN_OD              pošiljalac (podrazumevano „ORS <bilten@mail.stefanbaleksic.com>“)
Ako u mesecu nije bilo vesti, ništa se ne šalje. Greška pri slanju se samo prijavi.
"""
import json, os, sys, urllib.parse, urllib.request
from datetime import date

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
telo = open(put, encoding="utf-8").read().replace("{{UNSUBSCRIBE_URL}}", ODJAVA)

kljuc = os.environ.get("RESEND_API_KEY", "").strip()
lista = lambda ime: [a.strip() for a in os.environ.get(ime, "").split(",") if a.strip()]
clanovi, pregled = lista("BILTEN_ADRESE"), lista("OBAVESTI_ADRESE")
if not kljuc:
    print("Bilten je napravljen (%s), ali slanje nije uključeno: nema tajne RESEND_API_KEY." % put)
    sys.exit(0)
if probno or not clanovi:
    primaoci, naslov = pregled, "[Pregled] " + naslov
    print("Šalje se samo pregled (%s)." % ("probno" if probno else "BILTEN_ADRESE nije podešena"))
else:
    primaoci = clanovi
if not primaoci:
    print("Nema adresa za slanje (BILTEN_ADRESE / OBAVESTI_ADRESE).")
    sys.exit(0)

od = os.environ.get("BILTEN_OD", "").strip() or "ORS <bilten@mail.stefanbaleksic.com>"
poslato = 0
for i in range(0, len(primaoci), 100):   # Resend: do 100 poruka po zahtevu, svaka sa jednim primaocem
    paket = [{"from": od, "to": [a], "subject": naslov, "html": telo, "reply_to": "udruzenje@ors.rs",
              "headers": {"List-Unsubscribe": "<%s>" % ODJAVA}} for a in primaoci[i:i + 100]]
    zahtev = urllib.request.Request("https://api.resend.com/emails/batch", data=json.dumps(paket).encode(),
                                    headers={"Authorization": "Bearer " + kljuc, "Content-Type": "application/json", "User-Agent": "ors-bilten/1.0"})
    try:
        with urllib.request.urlopen(zahtev, timeout=60) as o:
            poslato += len(paket)
    except Exception as e:
        print("::warning::Deo biltena nije poslat (%d adresa): %s" % (len(paket), e))
print("%s: poslato %d od %d." % (naslov, poslato, len(primaoci)))
