"""Mejl „Sajt je objavljen“ posle uspešne objave na pravi sajt (Resend).

Šalje se samo ako postoje tajna RESEND_API_KEY i promenljiva OBAVESTI_ADRESE (adrese odvojene zarezom).
Ostale promenljive: OBAVESTI_OD (podrazumevano „ORS CMS <cms@mail.stefanbaleksic.com>“), SAJT_ADRESA,
POSLEDNJA_IZMENA (poruka izmene), AUTOR_IZMENE. Greška pri slanju nikad ne obara objavu.
"""
import html, json, os, sys, urllib.request

kljuc = os.environ.get("RESEND_API_KEY", "").strip()
adrese = [a.strip() for a in os.environ.get("OBAVESTI_ADRESE", "").split(",") if a.strip()]
if not kljuc or not adrese:
    print("Obaveštenje o objavi nije uključeno (nema RESEND_API_KEY ili OBAVESTI_ADRESE).")
    sys.exit(0)

sajt = os.environ.get("SAJT_ADRESA", "https://www.ors.rs")
izmena = html.escape(os.environ.get("POSLEDNJA_IZMENA", "").strip().splitlines()[0] if os.environ.get("POSLEDNJA_IZMENA", "").strip() else "izmena sadržaja")
autor = html.escape(os.environ.get("AUTOR_IZMENE", "").strip())
telo = ("<p>Sajt udruženja ORS je upravo ažuriran.</p><p><strong>Izmena:</strong> %s%s</p>"
        "<p><a href=\"%s\">Otvorite sajt</a></p>"
        "<p style=\"color:#666;font-size:13px\">Automatska poruka CMS-a. Ako izmena nije trebalo da ode uživo, otvorite istoriju u CMS-u i vratite prethodnu verziju.</p>") % (
    izmena, (" (%s)" % autor) if autor else "", html.escape(sajt))
zahtev = urllib.request.Request(
    "https://api.resend.com/emails",
    data=json.dumps({"from": os.environ.get("OBAVESTI_OD", "ORS CMS <cms@mail.stefanbaleksic.com>"), "to": adrese,
                     "subject": "ORS sajt je objavljen", "html": telo}).encode(),
    headers={"Authorization": "Bearer " + kljuc, "Content-Type": "application/json", "User-Agent": "ors-cms-obavestenje/1.0"})
try:
    with urllib.request.urlopen(zahtev, timeout=30) as o:
        print("Obaveštenje poslato na %d adresa (HTTP %d)." % (len(adrese), o.status))
except Exception as e:
    print("::warning::Obaveštenje o objavi nije poslato: %s" % e)
