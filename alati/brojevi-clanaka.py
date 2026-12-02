#!/usr/bin/env python3
"""Novim člancima iz CMS-a dodeljuje broj (najveći + 1) i preimenuje fajl u src/podaci/clanci/<broj>.json.

U CMS-u se nov članak čuva bez broja (npr. 2026-12-02-naslov.json). Automatska objava pokreće ovu skriptu
pre build-a i čuva promenu u repozitorijumu, pa adresa vest-<broj>.html posle ostaje ista.
Ispisuje imena promenjenih fajlova (prazno ako nema novih članaka).
"""
import json, os, re, subprocess, sys

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FASC = os.path.join(KOREN, "src", "podaci", "clanci")


def main():
    fajlovi = sorted(f for f in os.listdir(FASC) if f.endswith(".json"))
    podaci = {f: json.load(open(os.path.join(FASC, f), encoding="utf-8")) for f in fajlovi}
    brojevi = [int(d["id"]) for d in podaci.values() if str(d.get("id", "")).strip() not in ("", "None")]
    sledeci = max(brojevi, default=0) + 1
    novi = [f for f in fajlovi if str(podaci[f].get("id", "")).strip() in ("", "None")]
    novi.sort(key=lambda f: (podaci[f].get("datum", ""), f))
    for f in novi:
        d = podaci[f]
        d = {"id": sledeci, **{k: v for k, v in d.items() if k != "id"}}
        cilj = "%d.json" % sledeci
        with open(os.path.join(FASC, f), "w", encoding="utf-8") as o:
            json.dump(d, o, ensure_ascii=False, indent=1)
            o.write("\n")
        if f != cilj:
            if subprocess.run(["git", "mv", f, cilj], cwd=FASC).returncode != 0:
                os.rename(os.path.join(FASC, f), os.path.join(FASC, cilj))
        print("%s -> %s" % (f, cilj))
        sledeci += 1
    # fajl sa brojem, ali pogrešnim imenom (npr. ručno napravljen)
    for f in fajlovi:
        d = podaci[f]
        if f in novi or str(d.get("id", "")).strip() in ("", "None"):
            continue
        cilj = "%d.json" % int(d["id"])
        if f != cilj and not os.path.exists(os.path.join(FASC, cilj)):
            if subprocess.run(["git", "mv", f, cilj], cwd=FASC).returncode != 0:
                os.rename(os.path.join(FASC, f), os.path.join(FASC, cilj))
            print("%s -> %s" % (f, cilj))


if __name__ == "__main__":
    main()
