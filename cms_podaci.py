"""Podaci koji se uređuju u CMS-u: bolesti, lekovi, česta pitanja, prava pacijenata, rečnik.

U fajlovima (src/podaci/*.json) srpski i engleski stoje kao {"sr": …, "en": …}, a blokovi teksta
kao {"vrsta": …, "sr": …, "en": …}, jer CMS uređuje polja po imenu. build.py ih posle učitavanja
vraća u kraći oblik [sr, en] i [vrsta, sr, en] sa kojim radi (iz_cms). u_cms radi obrnuto
(jednom, pri prelasku; i za proveru da se ništa ne gubi).
"""

PAR = "par"            # [sr, en]  <->  {"sr", "en"}
BLOKOVI = "blokovi"    # [[vrsta, sr, en], ...]  <->  [{"vrsta", "sr", "en"}, ...]
LINKOVI = "linkovi"    # [[tekst, link], ...]  <->  [{"tekst", "link"}, ...]
MRVICE = "mrvice"      # [[sr, en, link], ...]  <->  [{"sr", "en", "link"}, ...]

_SEKCIJE = {"naslov": PAR, "blokovi": BLOKOVI}
SEMA = {
    "bolesti.json": {"[]": {"materijali": LINKOVI, "ukratko3": PAR, "seo": {"naslov": PAR, "opis": PAR}}},
    "lekovi.json": {"[]": {"grupa": PAR, "nacin": PAR, "ucestalost": PAR, "ukratko": PAR, "ukratko3": PAR,
                           "sekcije": {"[]": _SEKCIJE}}},
    "pitanja.json": {"naslov": PAR, "opis": PAR, "uvod": PAR, "ukratko3": PAR, "sekcije": {"[]": _SEKCIJE}},
    "prava.json": {"naslov": PAR, "opis": PAR, "uvod": PAR, "ukratko3": PAR, "mrvice": MRVICE,
                   "sekcije": {"[]": _SEKCIJE}},
    "recnik.json": {"naslov": PAR, "opis": PAR, "uvod": PAR,
                    "pojmovi": {"[]": {"termin": PAR, "opis": PAR, "osnove": PAR}}},
}


def _iz(vrsta, v):
    if vrsta == PAR:
        return [v["sr"], v["en"]] if isinstance(v, dict) else v
    if vrsta == BLOKOVI:
        return [[b["vrsta"], b["sr"], b.get("en", "")] if isinstance(b, dict) else b for b in v]
    if vrsta == LINKOVI:
        return [[b["tekst"], b["link"]] if isinstance(b, dict) else b for b in v]
    if vrsta == MRVICE:
        return [[b["sr"], b["en"], b["link"]] if isinstance(b, dict) else b for b in v]


def _u(vrsta, v):
    if vrsta == PAR:
        return {"sr": v[0], "en": v[1]} if isinstance(v, list) else v
    if vrsta == BLOKOVI:
        return [{"vrsta": b[0], "sr": b[1], "en": b[2]} if isinstance(b, list) else b for b in v]
    if vrsta == LINKOVI:
        return [{"tekst": b[0], "link": b[1]} if isinstance(b, list) else b for b in v]
    if vrsta == MRVICE:
        return [{"sr": b[0], "en": b[1], "link": b[2]} if isinstance(b, list) else b for b in v]


def _primeni(sema, podaci, f):
    if "[]" in sema:
        return [_primeni(sema["[]"], x, f) for x in podaci]
    out = dict(podaci)
    for k, vrsta in sema.items():
        if k in out:
            out[k] = _primeni(vrsta, out[k], f) if isinstance(vrsta, dict) else f(vrsta, out[k])
    return out


# Opisi fotografija (alt): u fajlu lista [{"slika": "/static/ors-slike/…", "opis": …}] da bi se u CMS-u
# fotografija birala iz biblioteke; build radi sa rečnikom {putanja unutar ors-slike/: opis}.
_SLIKA_PREFIKS = "/static/ors-slike/"


def _alt_iz(podaci):
    if isinstance(podaci, dict):
        return podaci
    out = {}
    for x in podaci:
        if x.get("slika") and x.get("opis"):
            put = x["slika"]
            out[put[len(_SLIKA_PREFIKS):] if put.startswith(_SLIKA_PREFIKS) else put.lstrip("/")] = x["opis"]
    return out


def _alt_u(podaci):
    if isinstance(podaci, list):
        return podaci
    return [{"slika": _SLIKA_PREFIKS + k, "opis": v} for k, v in podaci.items()]


def iz_cms(ime, podaci):
    if ime == "slike-alt.json":
        return _alt_iz(podaci)
    return _primeni(SEMA[ime], podaci, _iz) if ime in SEMA else podaci


def u_cms(ime, podaci):
    if ime == "slike-alt.json":
        return _alt_u(podaci)
    return _primeni(SEMA[ime], podaci, _u) if ime in SEMA else podaci


if __name__ == "__main__":  # jednokratno: python3 cms_podaci.py  (prebacuje fajlove u oblik za CMS)
    import json, os
    koren = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "podaci")
    for ime in list(SEMA) + ["slike-alt.json"]:
        put = os.path.join(koren, ime)
        stari = json.load(open(put, encoding="utf-8"))
        novi = u_cms(ime, stari)
        assert iz_cms(ime, novi) == iz_cms(ime, stari), ime
        with open(put, "w", encoding="utf-8") as f:
            json.dump(novi, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print(ime, "prebačeno")
