"""Raspoređuje priručnik o poslu (posao-prirucnik) u blokove i harmonike, po uzoru na vodic-ishrana.

Ulaz:  alati/posao-prirucnik-ravno.html  (ceo tekst; <!--SLIKA:ime--> i <!--DODATAK--> oznake)
Slike: static/img/posao/izvori.json (ako postoji) -> fotografije sa Unsplash-a uz autora
Izlaz: src/stranice/posao-prirucnik.html

Tekst se ne menja: samo se dodaju omotači, slike i kratki pregled na vrhu.
"""
import json, os, re, html

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ULAZ = os.path.join(KOREN, 'alati', 'posao-prirucnik-ravno.html')
IZLAZ = os.path.join(KOREN, 'src', 'stranice', 'posao-prirucnik.html')
DIR = os.path.join(KOREN, 'static', 'img', 'posao')
IZVORI = os.path.join(DIR, 'izvori.json')

ALT = {}  # alt na srpskom dolazi iz izvori.json (alt_sr)
# Delovi koji ostaju ceo vidljivi; za ostale je vidljiv prvi blok
CEO = {'korisno'}
VIDLJIVO = {}
PREGLED = [  # (id, naslov, opis, slika)
    ('otkriti', 'Da li reći poslodavcu', 'Šta morate, a šta smete da kažete', 'posao-razgovor'),
    ('poslodavac', 'Razgovor sa poslodavcem', 'Vaše potrebe i moguća rešenja', 'posao-raspored'),
    ('saradnici', 'Razgovor sa saradnicima', 'Kako i koliko reći kolegama', 'posao-kolege'),
    ('lekar', 'Pomoć lekara', 'Pregledi, pogoršanja, bol i umor', 'posao-lekar'),
    ('prilagodjavanje', 'Prilagođavanje posla', 'Oprema, radno vreme i zadaci', 'posao-radno-mesto'),
    ('promena-posla', 'Promena posla', 'Veštine, prekvalifikacija i kursevi', 'posao-ucenje'),
]

izvori = {}
if os.path.exists(IZVORI):
    for s in json.load(open(IZVORI, encoding='utf-8')):
        if os.path.exists(os.path.join(DIR, s['ime'] + '.jpg')):
            izvori[s['ime']] = s


def e(t):
    return html.escape(t, quote=True)


def figura(ime, klasa='hrana-slika hrana-slika-siroka'):
    s = izvori.get(ime)
    if not s:
        return ''
    utm = '?utm_source=ors_rs&utm_medium=referral'
    p = '{{ROOT}}static/img/posao/'
    return ('<figure class="%s"><img src="%s%s.jpg" srcset="%s%s-640.jpg 640w, %s%s.jpg 1200w" sizes="(min-width: 1000px) 760px, 100vw" alt="%s" width="1200" height="800" loading="lazy" decoding="async">'
            '<figcaption>Foto: <a href="%s" rel="noopener"><span data-notr>%s</span></a>, <a href="https://unsplash.com/%s" rel="noopener">Unsplash</a></figcaption></figure>'
            % (klasa, p, ime, p, ime, p, ime, e(ALT.get(ime) or s['alt_sr']), e(s['autor_url'] + utm), e(s['autor']), utm))


def blokovi(redovi):
    """Grupiše redove u blokove (p, h3, ul/ol/dl sa svim stavkama)."""
    out, i = [], 0
    while i < len(redovi):
        r = redovi[i]
        m = re.match(r'\s*<(ul|ol|dl)[ >]', r)
        if m and '</%s>' % m.group(1) not in r:
            kraj = '</%s>' % m.group(1)
            j = i
            while kraj not in redovi[j]:
                j += 1
            out.append(redovi[i:j + 1]); i = j + 1
        else:
            out.append([r]); i += 1
    return out


tekst = open(ULAZ, encoding='utf-8').read()
poc = tekst.index('<!--PREGLED-->')
kraj = tekst.index('  </article>')
glava, telo, rep = tekst[:poc], tekst[poc + len('<!--PREGLED-->'):kraj], tekst[kraj:]

delovi = []
for red in telo.strip('\n').split('\n'):
    if re.match(r'\s*<h2[ >]', red):
        delovi.append([red, []])
    elif red.strip() and delovi:
        delovi[-1][1].append(red)

out = []
for naslov, redovi in delovi:
    hid = re.search(r'id="([^"]+)"', naslov).group(1)
    tema = re.sub(r'<[^>]+>', '', naslov).strip()
    dodatak = any('<!--DODATAK-->' in r for r in redovi)
    slike = [re.search(r'SLIKA:([a-z0-9]+(?:-[a-z0-9]+)*)', r).group(1) for r in redovi if '<!--SLIKA:' in r]
    redovi = [r for r in redovi if '<!--' not in r]
    out.append('')
    out.append(naslov)
    if dodatak:
        out.append('    <p class="dodatak-oznaka">Dodatak ORS sajta · nacrt za stručnu proveru</p>')
    for ime in slike:
        f = figura(ime)
        if f:
            out.append('    ' + f)
    b = blokovi(redovi)
    n = len(b) if hid in CEO else VIDLJIVO.get(hid, 1)
    for blok in b[:n]:
        out += blok
    if b[n:]:
        out.append('    <details class="vise"><summary>Pročitajte ceo tekst<span class="vidljivo-samo-citacu">: %s</span></summary>' % e(tema))
        for blok in b[n:]:
            out += ['  ' + r for r in blok]
        out.append('    </details>')

pregled = ['    <nav class="ishrana-pregled" aria-labelledby="pregled-naslov">',
           '      <h2 id="pregled-naslov">Kratak pregled</h2>',
           '      <p>Priručnik je dug. Izaberite temu ili čitajte redom; duži delovi teksta otvaraju se na „Pročitajte ceo tekst“.</p>',
           '      <ul>']
for hid, n, opis, ime in PREGLED:
    slika = ''
    if ime in izvori:
        slika = '<img src="{{ROOT}}static/img/posao/%s-640.jpg" alt="" width="640" height="427" loading="lazy" decoding="async">' % ime
    pregled.append('        <li><a href="#%s">%s<span class="pregled-naslov">%s</span><span class="pregled-opis">%s</span></a></li>' % (hid, slika, n, opis))
pregled += ['      </ul>', '      <button type="button" class="dugme dugme-obrub dugme-mali otvori-sve" hidden>Otvorite sve delove teksta</button>', '    </nav>']

novo = glava + '\n'.join(pregled) + '\n'.join(out) + '\n' + rep
open(IZLAZ, 'w', encoding='utf-8').write(novo)
print('slika:', len(izvori), 'harmonika:', novo.count('<details class="vise"'), 'dodataka:', novo.count('dodatak-oznaka'))
