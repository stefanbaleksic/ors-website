"""Raspoređuje vodič za osteoporozu u blokove i harmonike (details).

Ulaz:  alati/vodic-osteoporoza-ravno.html  (ceo tekst; <!--SLIKA:ime--> i <!--DODATAK--> oznake)
Slike: static/img/osteoporoza/izvori.json (ako postoji) -> fotografije sa Unsplash-a uz autora
Izlaz: src/stranice/vodic-osteoporoza.html

Tekst se ne menja: samo se dodaju omotači, slike i kratki pregled na vrhu.
"""
import json, os, re, html

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ULAZ = os.path.join(KOREN, 'alati', 'vodic-osteoporoza-ravno.html')
IZLAZ = os.path.join(KOREN, 'src', 'stranice', 'vodic-osteoporoza.html')
DIR = os.path.join(KOREN, 'static', 'img', 'osteoporoza')
IZVORI = os.path.join(DIR, 'izvori.json')

ALT = {  # ime slike -> alt na srpskom (opisuje ono što se stvarno vidi)
    'kost': 'Anatomski model kičme i grudnog koša',
    'setnja': 'Stariji par šeta stazom kroz brezovu šumicu u parku',
    'rendgen': 'Rendgenski snimak karlice, kukova i donjeg dela kičme',
    'ruke': 'Izborane ruke starije osobe',
    'lekar': 'Lekar u belom mantilu razgovara sa pacijentkinjom za stolom',
    'lekovi': 'Ruka uzima tabletu iz nedeljne kutije za lekove',
    'mlecni': 'Flaše mleka i tegla kiselog mleka na travi',
    'tegovi': 'Grupa starijih ljudi vežba sa elastičnim trakama sedeći na stolicama',
    'dom': 'Svetlo stepenište sa čeličnim rukohvatom',
    'fizioterapija': 'Fizioterapeut vodi ruku žene dok vežba sa elastičnom trakom',
}
# Delovi koji ostaju ceo vidljivi; za ostale je vidljiv prvi blok (za 'test' prva dva)
CEO = {'ukratko-koraci', 'koraci-dodatak', 'mitovi', 'pitanja-lekaru'}
VIDLJIVO = {'test': 2}
PREGLED = [  # (id, naslov, opis, slika)
    ('sta-je', 'Šta je osteoporoza', 'Tekst brošure i jednominutni test', 'kost'),
    ('faktori-rizika', 'Ko je u riziku', 'Godine, navike, bolesti i lekovi', 'ruke'),
    ('dijagnoza', 'Merenje gustine', 'DXA, T-skor i procena rizika', 'lekar'),
    ('lecenje', 'Lekovi', 'Kako deluju i kako se pravilno uzimaju', 'lekovi'),
    ('kalcijum-vitamin-d', 'Kalcijum i vitamin D', 'Koliko je potrebno i gde ga ima', 'mlecni'),
    ('vezbanje', 'Vežbanje', 'Snaga, ravnoteža i šta izbegavati', 'tegovi'),
    ('pad', 'Sprečavanje pada', 'Spisak za bezbedan dom', 'dom'),
    ('posle-preloma', 'Posle preloma', 'Rehabilitacija i povratak kretanju', 'fizioterapija'),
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
    p = '{{ROOT}}static/img/osteoporoza/'
    return ('<figure class="%s"><img src="%s%s.jpg" srcset="%s%s-640.jpg 640w, %s%s.jpg 1200w" sizes="(min-width: 1000px) 760px, 100vw" alt="%s" width="1200" height="800" loading="lazy" decoding="async">'
            '<figcaption>Foto: <a href="%s" rel="noopener"><span data-notr>%s</span></a>, <a href="https://unsplash.com/%s" rel="noopener">Unsplash</a></figcaption></figure>'
            % (klasa, p, ime, p, ime, p, ime, e(ALT[ime]), e(s['autor_url'] + utm), e(s['autor']), utm))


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
           '      <p>Izaberite temu ili čitajte redom; duži delovi teksta otvaraju se na „Pročitajte ceo tekst“.</p>',
           '      <ul>']
for hid, n, opis, ime in PREGLED:
    slika = ''
    if ime in izvori:
        slika = '<img src="{{ROOT}}static/img/osteoporoza/%s-640.jpg" alt="" width="640" height="427" loading="lazy" decoding="async">' % ime
    pregled.append('        <li><a href="#%s">%s<span class="pregled-naslov">%s</span><span class="pregled-opis">%s</span></a></li>' % (hid, slika, n, opis))
pregled += ['      </ul>', '      <button type="button" class="dugme dugme-obrub dugme-mali otvori-sve" hidden>Otvorite sve delove teksta</button>', '    </nav>']

novo = glava + '\n'.join(pregled) + '\n'.join(out) + '\n' + rep
open(IZLAZ, 'w', encoding='utf-8').write(novo)
print('slika:', len(izvori), 'harmonika:', novo.count('<details class="vise"'), 'dodataka:', novo.count('dodatak-oznaka'))
