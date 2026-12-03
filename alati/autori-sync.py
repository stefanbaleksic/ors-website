#!/usr/bin/env python3
"""Novi autor upisan u vesti (polje „Novi autor“) automatski ulazi na spisak autora (src/podaci/autori/),
pa se sledeći put bira sa liste. Ispisuje imena napravljenih fajlova (prazno ako nema novih autora).
Autor se prepoznaje po imenu; ako već postoji na spisku, ništa se ne menja."""
import json, os, re

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLANCI = os.path.join(KOREN, "src", "podaci", "clanci")
AUTORI = os.path.join(KOREN, "src", "podaci", "autori")


def slug(s):
    s = s.lower()
    for a, b in (("đ", "dj"), ("č", "c"), ("ć", "c"), ("š", "s"), ("ž", "z")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def main():
    os.makedirs(AUTORI, exist_ok=True)
    poznati = set()
    for f in os.listdir(AUTORI):
        if f.endswith(".json"):
            poznati.add(slug(json.load(open(os.path.join(AUTORI, f), encoding="utf-8")).get("ime", "")))
    napravljeni = []
    for f in sorted(os.listdir(CLANCI)):
        if not f.endswith(".json"):
            continue
        au = json.load(open(os.path.join(CLANCI, f), encoding="utf-8")).get("autor") or {}
        ime = (au.get("ime") or "").strip()
        if not ime or slug(ime) in poznati or not slug(ime):
            continue
        poznati.add(slug(ime))
        ime_fajla = slug(ime) + ".json"
        d = {k: (au.get(k) or "").strip() for k in ("uloga", "slika", "link")}
        json.dump({"ime": ime, **d}, open(os.path.join(AUTORI, ime_fajla), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        napravljeni.append(ime_fajla)
    print("\n".join(napravljeni))


main()
