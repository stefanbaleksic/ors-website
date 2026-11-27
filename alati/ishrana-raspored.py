"""Raspoređuje ravan tekst Vodiča za ishranu u blokove i harmonike (details).

Ulaz:  alati/vodic-ishrana-ravno.html  (ceo tekst, jedan element po redu)
Slike: static/img/ishrana/izvori.json (ako postoji) -> fotografije sa Unsplash-a uz autora
Izlaz: src/stranice/vodic-ishrana.html

Tekst se ne menja: samo se dodaju omotači, slike i kratki pregled na vrhu.
"""
import json, os, re, html

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ULAZ = os.path.join(KOREN, 'alati', 'vodic-ishrana-ravno.html')
IZLAZ = os.path.join(KOREN, 'src', 'stranice', 'vodic-ishrana.html')
IZVORI = os.path.join(KOREN, 'static', 'img', 'ishrana', 'izvori.json')

# id naslova -> (ime slike, alt na srpskom)
SLIKE = {
    'ishrana': ('povrce-pijaca', 'Sveže povrće na tezgi'),
    'losa-ishrana': ('preradjena-hrana', 'Brza hrana: hamburger i pomfrit'),
    'meso': ('meso', 'Komadi sirovog crvenog mesa'),
    'mleko': ('mleko', 'Čaša mleka'),
    'jaja': ('jaja', 'Jaja'),
    'preradjena-hrana': ('so', 'So'),
    'dobra-ishrana': ('salata-sareno', 'Šarena činija sa povrćem i žitaricama'),
    'superhrana-1': ('bobicasto', 'Činija bobičastog voća'),
    'superhrana-2': ('voce', 'Sveže voće'),
    'superhrana-3': ('zeleno-lisnato', 'Zeleno lisnato povrće'),
    'superhrana-4': ('krstasice', 'Brokoli i karfiol'),
    'superhrana-5': ('povrce', 'Šargarepa, cvekla i drugo povrće'),
    'superhrana-6': ('mahunarke', 'Sočivo, pasulj i leblebije'),
    'superhrana-7': ('laneno-seme', 'Laneno seme'),
    'superhrana-8': ('orasasto', 'Orasi i bademi'),
    'superhrana-9': ('zacini', 'Kurkuma i drugi začini'),
    'superhrana-10': ('zitarice', 'Ovsena kaša'),
    'superhrana-11': ('zeleni-caj', 'Šolja zelenog čaja'),
    'superhrana-12': ('crna-cokolada', 'Crna čokolada'),
    'crevne-bakterije': ('kiseli-kupus', 'Kiseli kupus u tegli'),
    'preporuke': ('obrok', 'Mali tanjir sa zdravim obrokom'),
}
KARTICE = {'meso', 'mleko', 'jaja', 'preradjena-hrana'} | {'superhrana-%d' % i for i in range(1, 13)}
PREGLED = [  # kratak pregled na vrhu: (id, naslov, opis, slika)
    ('losa-ishrana', 'Loša ishrana', 'Meso, mleko, jaja, prerađena hrana i so', 'preradjena-hrana'),
    ('dobra-ishrana', 'Dobra ishrana', 'Vlakna, boje, ukusi i mirisi hrane', 'salata-sareno'),
    ('superhrana', '12 grupa superhrane', 'Od bobičastog voća do crne čokolade', 'bobicasto'),
    ('crevne-bakterije', 'Crevne bakterije', 'Prebiotici, probiotici i fermentisana hrana', 'kiseli-kupus'),
    ('preporuke', 'Opšte preporuke', 'Kako i koliko jesti', 'obrok'),
    ('istrazivanje', 'Naše istraživanje', 'Ishrana bolesnika sa reumatoidnim artritisom', None),
]

izvori = {}
if os.path.exists(IZVORI):
    for s in json.load(open(IZVORI, encoding='utf-8')):
        if os.path.exists(os.path.join(KOREN, 'static', 'img', 'ishrana', s['ime'] + '.jpg')):
            izvori[s['ime']] = s


def e(t):
    return html.escape(t, quote=True)


def figura(ime, alt, klasa='hrana-slika'):
    s = izvori.get(ime)
    if not s:
        return ''
    utm = '?utm_source=ors_rs&utm_medium=referral'
    return ('<figure class="%s"><img src="static/img/ishrana/%s.jpg" alt="%s" width="1200" height="800" loading="lazy" decoding="async">'
            '<figcaption>Foto: <a href="%s" rel="noopener"><span data-notr>%s</span></a>, <a href="https://unsplash.com/%s" rel="noopener">Unsplash</a></figcaption></figure>'
            % (klasa, ime, e(alt), e(s['autor_url'] + utm), e(s['autor']), utm))


def naslov_tekst(red):
    return re.sub(r'<[^>]+>', '', red).strip()


def vise(redovi, tema, ind='    '):
    if not redovi:
        return []
    return ([ind + '<details class="vise"><summary>Pročitajte ceo tekst<span class="vidljivo-samo-citacu">: %s</span></summary>' % e(tema)]
            + [ind + '  ' + r.strip() for r in redovi] + [ind + '</details>'])


tekst = open(ULAZ, encoding='utf-8').read()
poc = tekst.index('    <h2 id="autor">')
kraj = tekst.index('    <section class="vezbe-pdf"')
glava, telo, rep = tekst[:poc], tekst[poc:kraj], tekst[kraj:]

# Delovi: (naslov, [redovi tela])
delovi = []
for red in telo.rstrip('\n').split('\n'):
    if re.match(r'\s*<h[23][ >]', red):
        delovi.append([red, []])
    elif red.strip():
        delovi[-1][1].append(red)

out = []
superhrana_otvorena = False
for naslov, redovi in delovi:
    m = re.search(r'id="([^"]+)"', naslov)
    hid = m.group(1) if m else ''
    tema = re.sub(r'^[\d.]+\s*', '', naslov_tekst(naslov))
    nivo = naslov.strip()[:3]
    if nivo == '<h2' and superhrana_otvorena:
        out.append('    </div>')
        superhrana_otvorena = False

    if hid in KARTICE:
        vidljivo, ostalo, prvi = [], [], False
        for r in redovi:
            if 'class="namirnice"' in r or 'class="preporuka"' in r:
                vidljivo.append(r.strip())
            elif not prvi and r.strip().startswith('<p>'):
                vidljivo.append(r.strip()); prvi = True
            else:
                ostalo.append(r)
        ime, alt = SLIKE[hid]
        out.append('    <section class="hrana-kartica" aria-labelledby="%s">' % hid)
        f = figura(ime, alt)
        if f:
            out.append('      ' + f)
        out.append('      <div class="hrana-telo">')
        out.append('        ' + naslov.strip())
        out += ['        ' + r for r in vidljivo]
        out += vise(ostalo, tema, '        ')
        out.append('      </div>')
        out.append('    </section>')
        continue

    out.append(naslov)
    if hid in SLIKE:
        f = figura(*SLIKE[hid], klasa='hrana-slika hrana-slika-siroka')
        if f:
            out.append('    ' + f)

    if hid == 'superhrana':
        out.append('    <p>Dvanaest grupa namirnica, svaka sa preporučenom količinom. Izaberite grupu:</p>')
        out.append('    <ul class="superhrana-izbor">' + ''.join(
            '<li><a href="#superhrana-%d">%s</a></li>' % (i, n) for i, n in enumerate(
                ['Bobičasto voće', 'Ostalo voće', 'Zeleno lisnato povrće', 'Krstašice', 'Ostalo povrće', 'Mahunarke',
                 'Laneno seme', 'Orašasto voće i semenke', 'Začini', 'Integralne žitarice', 'Napici', 'Prirodni zaslađivači'], 1)) + '</ul>')
        out.append('    <div class="hrana-mreza">')
        superhrana_otvorena = True
        continue
    if hid == 'literatura':
        out += ['    <details class="vise"><summary>Prikažite literaturu</summary>'] + ['      ' + r.strip() for r in redovi] + ['    </details>']
        continue
    if hid == 'preporuke':
        prvi = True
        for r in redovi:
            if prvi and r.strip() == '<ul>':
                r = r.replace('<ul>', '<ul class="saveti-mreza">'); prvi = False
            out.append(r)
        continue
    if hid in ('zavrsna-rec',) or len(redovi) <= 2:
        out += redovi
        continue
    # vidljiv početak: citat i ime (autor), autori + cilj (istraživanje) ili prvi pasus
    if hid == 'autor':
        n = 2
    elif hid == 'istrazivanje':
        n = 2
    else:
        n = 1
    out += redovi[:n]
    out += vise(redovi[n:], tema)

if superhrana_otvorena:
    out.append('    </div>')

pregled = ['    <nav class="ishrana-pregled" aria-labelledby="pregled-naslov">',
           '      <h2 id="pregled-naslov">Kratak pregled</h2>',
           '      <p>Priručnik je dug. Izaberite temu ili čitajte redom; duži delovi teksta otvaraju se na „Pročitajte ceo tekst“.</p>',
           '      <ul>']
for hid, n, opis, ime in PREGLED:
    slika = ''
    if ime and ime in izvori:
        slika = '<img src="static/img/ishrana/%s.jpg" alt="" width="1200" height="800" loading="lazy" decoding="async">' % ime
    pregled.append('        <li><a href="#%s">%s<span class="pregled-naslov">%s</span><span class="pregled-opis">%s</span></a></li>' % (hid, slika, n, opis))
pregled += ['      </ul>', '      <button type="button" class="dugme dugme-obrub dugme-mali otvori-sve" hidden>Otvorite sve delove teksta</button>', '    </nav>', '']

novo = glava + '\n'.join(pregled) + '\n'.join(out) + '\n\n' + rep
open(IZLAZ, 'w', encoding='utf-8').write(novo)
print('slika:', len(izvori), 'harmonika:', novo.count('<details class="vise"'), 'kartica:', novo.count('hrana-kartica"'))
