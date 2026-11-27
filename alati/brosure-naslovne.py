"""Pravi sličice prve strane PDF brošura: static/img/brosure/<ime>.webp (širina 360 px).

Pokretanje: python3 alati/brosure-naslovne.py  (treba pdftoppm i Pillow)
Ime sličice = ime PDF fajla bez nastavka, malim slovima, razmaci i znaci u crtice.
"""
import os, re, subprocess, sys, tempfile, unicodedata
from PIL import Image

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IZVOR = os.path.join(KOREN, 'static', 'ors-fajlovi', 'files')
IZLAZ = os.path.join(KOREN, 'static', 'img', 'brosure')


def ime(pdf):
    s = unicodedata.normalize('NFKD', os.path.splitext(os.path.basename(pdf))[0])
    s = s.replace('đ', 'dj').replace('Đ', 'Dj')
    s = ''.join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


if __name__ == '__main__':
    os.makedirs(IZLAZ, exist_ok=True)
    fajlovi = sys.argv[1:] or [f for f in os.listdir(IZVOR) if f.lower().endswith('.pdf')]
    for f in fajlovi:
        cilj = os.path.join(IZLAZ, ime(f) + '.webp')
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-r', '60', '-png', os.path.join(IZVOR, f), os.path.join(t, 'p')], check=True)
            png = [os.path.join(t, x) for x in os.listdir(t)][0]
            im = Image.open(png).convert('RGB')
            im.thumbnail((360, 520))
            im.save(cilj, quality=80, method=6)
            print(os.path.basename(cilj), im.size)
