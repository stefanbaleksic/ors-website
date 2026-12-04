"""Sličice prve strane za sve dokumente sa stranice Materijali (PDF, Word, PowerPoint, slike).

Pokretanje: python3 alati/dokumenti-naslovne.py  (treba pdftoppm, LibreOffice za .doc/.ppt i Pillow)
Pravi static/img/brosure/<ime>.webp (isto ime kao ime_naslovne() u build.py); postojeće sličice se ne diraju.
"""
import json, os, re, subprocess, sys, tempfile, unicodedata
from urllib.parse import unquote
from PIL import Image

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IZVOR = os.path.join(KOREN, 'static', 'ors-fajlovi')
IZLAZ = os.path.join(KOREN, 'static', 'img', 'brosure')


_CIR_LAT = {'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'ђ': 'dj', 'е': 'e', 'ж': 'z', 'з': 'z', 'и': 'i', 'ј': 'j', 'к': 'k', 'л': 'l', 'љ': 'lj', 'м': 'm', 'н': 'n', 'њ': 'nj', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'ћ': 'c', 'у': 'u', 'ф': 'f', 'х': 'h', 'ц': 'c', 'ч': 'c', 'џ': 'dz', 'ш': 's', 'А': 'A', 'Б': 'B', 'В': 'V', 'Г': 'G', 'Д': 'D', 'Ђ': 'Dj', 'Е': 'E', 'Ж': 'Z', 'З': 'Z', 'И': 'I', 'Ј': 'J', 'К': 'K', 'Л': 'L', 'Љ': 'Lj', 'М': 'M', 'Н': 'N', 'Њ': 'Nj', 'О': 'O', 'П': 'P', 'Р': 'R', 'С': 'S', 'Т': 'T', 'Ћ': 'C', 'У': 'U', 'Ф': 'F', 'Х': 'H', 'Ц': 'C', 'Ч': 'C', 'Џ': 'Dz', 'Ш': 'S'}


def ime(put):
    n = unquote(re.sub(r'[?#].*$', '', put)).split('/')[-1]
    n = ''.join(_CIR_LAT.get(c, c) for c in n)  # ćirilična imena fajlova
    n = unicodedata.normalize('NFKD', os.path.splitext(n)[0]).replace('đ', 'dj').replace('Đ', 'Dj')
    n = ''.join(c for c in n if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z0-9]+', '-', n).strip('-')


def prva_strana(izvor, t):
    ext = os.path.splitext(izvor)[1].lower()
    if ext in ('.gif', '.png', '.jpg', '.jpeg', '.webp'):
        return Image.open(izvor).convert('RGB')
    if ext != '.pdf':
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', t, izvor], check=True, capture_output=True, timeout=180)
        izvor = os.path.join(t, os.path.splitext(os.path.basename(izvor))[0] + '.pdf')
    subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-r', '72', '-png', izvor, os.path.join(t, 'p')], check=True, capture_output=True, timeout=120)
    return Image.open([os.path.join(t, x) for x in sorted(os.listdir(t)) if x.startswith('p') and x.endswith('.png')][0]).convert('RGB')


if __name__ == '__main__':
    os.makedirs(IZLAZ, exist_ok=True)
    fajlovi = json.load(open(os.path.join(KOREN, 'src', 'podaci', 'fajlovi.json'), encoding='utf-8'))
    for f in fajlovi:
        izvor = os.path.join(IZVOR, unquote(f['put']))
        cilj = os.path.join(IZLAZ, ime(f['put']) + '.webp')
        if os.path.exists(cilj) or not os.path.exists(izvor):
            continue
        try:
            with tempfile.TemporaryDirectory() as t:
                im = prva_strana(izvor, t)
                im.thumbnail((360, 520))
                im.save(cilj, quality=80, method=6)
                print(os.path.basename(cilj), im.size)
        except Exception as e:
            print('GREŠKA', f['put'], str(e)[:120], file=sys.stderr)
