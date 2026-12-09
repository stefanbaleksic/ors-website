# Novi sajt ORS — statička verzija 1

Sajt Udruženja obolelih od reumatskih bolesti Srbije. Ćirilica je podrazumevano pismo i stoji u korenu sajta, latinica je u folderu `lat/`, engleski u `en/` (od 8. 12. 2026; stare adrese `/cir/...` trajno vode na koren). Tekst se i dalje piše latinicom, a ćirilica se pravi automatski, pa se piše samo jednom. Glavno pismo se menja na jednom mestu: `GLAVNO` i `PREFIKS` u build.py.

## Brzi početak

1. Instaliran Python 3 (na Mac-u već postoji).
2. U ovom folderu pokrenite `python3 build.py`.
3. Otvorite `dist/index.html` u pregledaču. Folder `dist/` je ceo sajt i on se postavlja na hosting.

## Mesečno održavanje

| Šta menjate | Gde |
|---|---|
| Vesti | `src/podaci/vesti.json` (nova vest ide na vrh liste) |
| Događaji | `src/podaci/dogadjaji.json` |
| Stranice o bolestima | `src/podaci/bolesti.json` |
| Tekst ostalih stranica | `src/stranice/*.html` |
| Boje i izgled | `static/css/style.css` (boje su na vrhu fajla) |

Posle svake izmene pokrenite `python3 build.py` i postavite novi `dist/` na hosting.

Pravila:
- Pišite samo latinicom. Ćirilica se pravi sama.
- Ako nešto ne sme da se prebaci u ćirilicu (strani naziv, broj računa), dodajte elementu atribut `data-notr`, ili dodajte reč u listu `ZADRZI` u `build.py`.
- Rečenice na engleskom (pismo, poziv, naslov rada) same ostaju latinicom. Strani naziv od više reči (bolnica, časopis, nagrada, ime), npr. „Southmead Hospital“, dodajte u listu `ZADRZI_FRAZE` u `build.py`.
- Telefone pišite kao `<a class="tel" href="tel:+3816..." data-notr>060 ...</a>`, da se pozivaju jednim dodirom.

## Merenje poseta (Cloudflare Web Analytics, bez kolačića)

Google Analytics je izbačen. Merenje je Cloudflare Web Analytics, koje ne koristi kolačiće, pa sajt nema traku za pristanak.
1. U Cloudflare nalogu: Analytics & Logs → Web Analytics → Add a site, upišite adresu sajta.
2. Kopirajte token iz ponuđenog koda (`"token": "..."`) u `CF_ANALITIKA_TOKEN` na vrhu `build.py` i pokrenite `python3 build.py`.
Dok je token prazan, skripta se ne dodaje.

## Provera pre objave

```
python3 build.py
python3 alati/provera.py                 # mrtvi unutrašnji linkovi i sidra (bez dodatnih programa)
python3 alati/provera.py --axe           # + pristupačnost (axe) na glavnim stranicama, svetla i tamna tema
python3 alati/provera.py --lighthouse    # + Lighthouse izveštaj za početnu (lighthouse.html)
```
Za `--axe` i `--lighthouse` jednom u folderu `alati/`: `npm install axe-core playwright lighthouse && npx playwright install chromium`.
Skripta vraća grešku ako nešto nije u redu, pa se ništa ne objavljuje dok sve ne bude „U redu.“

## Rad bez interneta, štampa, čitanje naglas

- `build.py` pravi `dist/sw.js`: stranice o bolestima i lekovima, pitanja, rečnik i kontakt rade i bez interneta; ostale stranice koje je posetilac otvarao takođe. Bez veze se prikazuje `offline.html`.
- Svaka stranica se lepo štampa (bez menija; spoljni linkovi dobijaju adresu u zagradi). Listići za štampu su na `listici.html`.
- Duži tekstovi imaju dugme „Čitaj naglas“ (glas uređaja, bez spoljnih servisa).

## Deljenje na društvenim mrežama

- **Dugmad „Podelite“** ispod svake vesti (`vest-*`) i brošure (`vodic-*`): Facebook, WhatsApp, Viber, e-pošta, „Kopirajte link“ i na telefonu „Podelite…“ (sistemski meni). To su obični linkovi, bez skripti i piksela mreža: niko ne saznaje za posetu dok posetilac sam ne klikne. Kod: `deli_html` / `deli_popuni` u `build.py`, `static/css/components/share-buttons.css`, kraj `static/js/site.js`.
- **Gotove slike za mreže**: za svaku vest od `MREZE_OD_GODINE` (podrazumevano pre dve godine) build pravi objavu za Instagram (1080×1350), priču (1080×1920) i Facebook objavu (1200×630) u `dist/static/mreze/`. Šabloni su u `slike_za_mreze.py`, fontovi u `alati/fontovi/` (napravljeni skriptom `alati/fontovi-za-slike.py` od fontova sajta). Slike se čuvaju u `avif-kes/mreze/`, pa se prave samo za nove ili izmenjene vesti.
- Stranica **`za-mreze.html`** (noindex, nije u meniju) ima sve slike za preuzimanje i gotov tekst za objavu sa dugmetom „Kopirajte tekst“.

## Slike

- Sve slike sa ors.rs su preuzete i pretvorene u WebP (`static/ors-slike/`, 286 naslovnih slika vesti). Ponovno preuzimanje: `python3 alati/preuzmi.py` (koristi `cwebp` ako postoji, inače Pillow: `pip install pillow`).
- Za kartice vesti `build.py` sam pravi umanjene kopije širine 800 px u `static/ors-slike/_male/` (potreban Pillow). Ako promenite sliku, obrišite njenu umanjenu kopiju.
- **AVIF**: pri svakom build-u fotografije sa stranica dobijaju i AVIF kopiju (~30 % manju), a `<img>` se umotava u `<picture>`; pregledač koji ne zna AVIF uzima WebP/JPG kao i ranije. Kopije su u `avif-kes/` (nije u gitu, GitHub Actions ga pamti), ime sadrži heš fotografije, pa se zamenjena fotografija sama obnovi. Prvi build na novom računaru traje ~5 minuta duže. Bez AVIF-a: `ORS_BEZ_AVIF=1 python3 build.py`. Slika koja ne sme u `<picture>` dobija atribut `data-bez-avif`.
- `src/podaci/slike-opis.json`: spisak naslovnih slika koje su samo ORS logo (na kartici se umesto njih prikazuju dva kruga iz logotipa) i spisak grafika/plakata (prikazuju se od vrha, a mali logoi celi).

## Tekstovi o bolestima

Prošireni tekstovi za 9 bolesti su u `src/podaci/bolesti-tekst/*.txt`, srpski i engleski zajedno. Format: `== slug`, pa `## id | SR naslov | EN naslov` za odeljak, pa redovi `p:` (pasus), `li:` (stavka), `q:`/`a:` (pitanje i odgovor), svaki praćen redom `= engleski prevod`. Korisni linkovi: `link: adresa | SR naziv | EN naziv | SR opis | EN opis`. **Tekstove treba da pregleda lekar pre objave.**

## Opisi fotografija, sinonimi, teme
- Opisi fotografija u starim vestima su u `src/podaci/slike-alt.json` (putanja slike → opis). Tekst vesti se ne menja; `build.py` dopisuje opis samo gde ga nema.
- Sinonimi i skraćenice za pretragu (RA, SLE, Behterev, Humira…) su na vrhu `static/js/site.js` (`ORS_SINONIMI`).
- Dodatne teme starih vesti po reči u naslovu: `TEME_PO_NASLOVU` u `build.py`.
- Događaji sa stalnim datumom (npr. 12. oktobar) sami dobijaju dugme „Dodaj u kalendar“ (godišnji .ics).

## Hosting

Bilo koji statički hosting radi: Netlify, Cloudflare Pages, GitHub Pages ili postojeći hosting udruženja (samo kopirate sadržaj `dist/`).

## Arhiva vesti (sve sa starog sajta)

- Sav sadržaj starog sajta prenet je 25. 11. 2026: 426 tekstova (2015–2026), 119 dokumenata i stalne stranice.
- Tekstovi su u `src/podaci/clanci/<id>.json`, jedan fajl po članku (polja: id, naslov, datum u obliku 2026-12-01, teme, slika, izvod, html, dokumenti). Najlakše se dodaju u CMS-u (Događaji i vesti → Članci); redosled je po datumu.
- Svaki tekst dobija svoju stranicu `vest-ID.html`; teme su na `tema-*.html`, a sve zajedno na `arhiva.html` (sa pretragom).
- Istaknute vesti na početnoj su i dalje u `vesti.json`; link `https://www.ors.rs/vesti/ID` se automatski pretvara u novu stranicu.
- `dist/.htaccess` preusmerava stare adrese (`/vesti/832/...`, `/stranica/...`, `/kategorija/...`) na nove, da linkovi sa Fejsbuka i iz Gugla nastave da rade (Apache server).
- `alati/uvoz_arhive.py` je jednokratni uvoz; ne pokrećite ga ponovo, jer bi pregazio ručne izmene u člancima. Sirovi izvoz je u `alati/`.

## Prikaz i pristupačnost
Dugme „Prikaz“ (ikonica pristupačnosti) u gornjoj traci otvara panel sa desne strane (`PRIKAZ_PROZOR` u `build.py`, `<dialog>` sa `showModal()`: fokus ostaje u panelu, Esc zatvara, fokus se vraća na dugme). Grupe:
- **Tekst:** veličina u tri koraka (A, A+, A++), font za disleksiju, veći razmak (WCAG 1.4.12), poravnanje levo.
- **Boje:** tamni režim, visok kontrast, istaknuti linkovi.
- **Kretanje i fokus:** smanji pokrete, veći kursor i jači okvir fokusa.
- **Čitanje:** lenjir za čitanje, sakrij slike.
- **Brzi izbor** (na vrhu panela): „Slabiji vid“, „Disleksija“, „Migrena i vrtoglavica“ uključuju grupu opcija jednim klikom. Spisak opcija po profilu je `PROFILI` u `static/js/site.js`; dugme je „pritisnuto“ kad su sve opcije profila uključene.
- Dugme „Vrati podrazumevano“ briše sve izbore.
- **Smanji pokrete:** ako ga posetilac sam isključi, klasa `pokreti` poništava i sistemsko „smanji pokrete“ (pravila `@media (prefers-reduced-motion: reduce)` važe samo za `html:not(.pokreti)`).
- **Čitaj naglas** (glas uređaja) čita deo po deo, ističe deo koji se čita (`.citam-naglas`), ima pauzu i brzinu (Sporije, Obično, Brže; pamti se kao `ors-brzina`).

## Automatska provera pristupačnosti
`.github/workflows/provera-pristupacnosti.yml` posle svake izmene na `main` (i na svakom pull request-u) pravi sajt i pokreće axe (WCAG 2.2 AA) na glavnim stranicama i 8 najnovijih vesti, u svetloj i tamnoj temi. Objavu ne zaustavlja: kad nađe problem, otvara Issue „Problemi sa pristupačnošću“ (oznaka `pristupacnost`), a kad je sve u redu, zatvara ga. Ručno: `python3 alati/provera.py --axe --nove 8`.

Svaka opcija je klasa na `<html>` (stilovi na dnu `static/css/primer/ors-primer.css`), a izbor se pamti u localStorage (`ors-velicina`, `ors-disleksija`, `ors-razmak`, `ors-levo`, `ors-tema`, `ors-kontrast`, `ors-linkovi`, `ors-mirno`, `ors-kursor`, `ors-lenjir`, `ors-slike`). `TEMA_SKRIPTA` u `<head>` postavlja klase pre crtanja stranice, pa nema treptanja.
- Tamni režim i „smanji pokrete“ prate podešavanje uređaja dok posetilac sam ne izabere. Boje su tokeni u `static/css/style.css` (blok `html[data-tema="tamna"]`).
- Font za disleksiju je OpenDyslexic (SIL OFL licenca, `static/fonts/LICENCA-OpenDyslexic.txt`). Fajlovi se učitavaju samo kad je opcija uključena.

## Provera izgleda i brzine na svakom pull request-u
- **Vizuelna provera** (`.github/workflows/vizuelna-provera.yml`, `alati/vizuelna-provera.js`): sajt se pravi pre izmene (main) i posle izmene (PR), pa se 19 glavnih stranica snima na računaru i telefonu, u svetloj i tamnoj temi (76 snimaka), i poredi piksel po piksel. Animacije su ugašene, slike se čekaju dok se ne iscrtaju. Ako se izgled promenio, provera pada, a na PR-u se pojavi komentar sa spiskom i vezom ka slikama „pre | posle | razlika“. **Namerna promena**: dodajte PR-u oznaku `izgled-odobren` i provera se sama ponovi i prođe. Spisak stranica je u `STRANICE` na vrhu skripte.
- **Lighthouse budžet** (`.github/workflows/lighthouse.yml`, granice u `lighthouserc.json`): 10 glavnih stranica, telefon, 3 merenja po stranici. Provera pada ako ocena brzine padne ispod 92, LCP > 2,7 s, FCP > 1,8 s, TBT > 400 ms (na GitHub-u TBT naslovne skače 90–280 ms između pokretanja, pa je granica šira; ukupna ocena ga i dalje hvata), CLS > 0,05, Speed Index > 2,5 s, stranica teža od 600 KB ili ima više od 30 zahteva (7. 12. 2026: ocena 98–100, LCP do 2,2 s, najteža stranica 411 KB, najviše 22 zahteva). Sajt se služi kompresovan brotlijem kao na Cloudflare-u (`alati/server-brotli.js`). Rezultati su u komentaru na PR-u.
- Lokalno: `node alati/server-brotli.js dist 8770`, pa `npx @lhci/cli@0.15.1 autorun`; za snimke dva servera (8771 stara, 8772 nova verzija) i `cd alati && node vizuelna-provera.js http://127.0.0.1:8771/ http://127.0.0.1:8772/ ../vizuelno`.

## Engleska verzija (/en/)
Engleske stranice su mašinski prevod sa srpskog. Rečnik prevoda je `src/prevodi/en.json` (srpski segment → engleski).
Posle svake izmene teksta `build.py` upisuje neprevedene segmente u `src/prevodi/en-nedostaje.json`. Stranica sa neprevedenim delovima dobija napomenu i `noindex`.
Za mašinski prevod onoga što nedostaje (Google Cloud Translation, prvih 500.000 znakova mesečno je besplatno):
```
export GOOGLE_TRANSLATE_API_KEY=...    # ključ iz Google Cloud konzole, API "Cloud Translation"
python3 alati/prevedi.py --probno      # prevede nekoliko segmenata za proveru
python3 alati/prevedi.py               # prevede sve, čuva posle svake grupe
python3 build.py
```
Ključ se ne upisuje u fajlove. Prevod se može ručno ispraviti direktno u `en.json`.

Brojevi u oznakama ⟦n⟧ na engleskom dobijaju engleski zapis sami (1.500 → 1,500, 2,5 → 2.5). Za redni broj („14. put“) u prevodu se piše `⟦n⟧{ord}`, što daje „14th“. Pazite na jedninu i množinu uz broj („2 weeks“, „1 hour“), jer oznaka ne zna koji je broj.
Engleski pojmovi (pregled 5. 12. 2026): Association of People with Rheumatic Diseases of Serbia, Republic Health Insurance Fund (RFZO), Serbian Association of Rheumatologists (UReS), Edgar Stene Prize, self-management course, GP (izabrani lekar), conventional synthetic medicines (hemijski lekovi), britanski pravopis (colour, centre, programme).

## Za proveru pre objave

- Helper u Jodnoj banji: stari sajt navodi dva imena za isti broj (Julijana Belić i Ljiljana Stupar). Zato je na novom sajtu samo broj.
- Radno vreme helpera u Beogradu: stranica Kontakt kaže pon/sre/pet, stranica O nama kaže četvrtak. Na novom sajtu je pon/sre/pet.
- Termini Tai-Chi i joge su iz 2024. godine.
- Isti račun je naveden i za članarinu i za donacije. Potvrditi sa udruženjem.
- Tekstove o bolestima treba da pregleda lekar (polje `pregledao` u `bolesti.json`).
- Logo u zaglavlju je vektorska rekonstrukcija originala. Ako postoji originalni vektorski fajl, zamenite ga.
- Brošure, dokumenti i slike iz arhive i dalje se učitavaju sa ors.rs/storage/. Pre gašenja starog sajta pokrenite `sh preuzmi-slike.sh --fajlovi` (sve se kopira u static/) ili zadržite folder storage/ na serveru.
- 7 starih tekstova imalo je galerije ili slike ugrađene direktno u tekst; one nisu prenete (tekst to navodi). Spisak: polje `slike_na_starom_sajtu` u člancima.
- Na starom sajtu stranica Vežbe navodi Tai-Chi utorkom i četvrtkom 17.30–18.30 i jogu pon/sre/pet 17.30–18.30, a vesti iz 2024. druge termine. Proveriti koji važe.

## Pristupačnost (provereno 25. 11. 2026)

- Automatska provera axe-core (WCAG 2.2 AA + preporuke) na svim latiničnim i delu ćiriličnih i engleskih stranica, u svetloj i tamnoj temi: 0 grešaka.
- Tastatura: prvi TAB vodi na „Preskoči na sadržaj“, pa traka za kolačiće (dok nije odgovoreno), pa meni. Svaki element ima vidljiv fokus i ne zaklanja ga zaglavlje ni traka za kolačiće.
- Reading Mode (Safari čitač, Firefox Reader View): radi na stranicama bolesti, lekovima, podršci, „O nama“, članstvu i na svim dužim vestima (303 od 426; ostalo su kratka obaveštenja sa jednim linkom).
- Posle većih izmena dizajna ponovite proveru, na primer dodatkom „axe DevTools“ za Chrome ili `npx @axe-core/cli`.

## Dodato 26. 11. 2026
- **Lekovi:** svaki lek ima stranicu `lek-<slug>.html`, sadržaj je u `src/podaci/lekovi.json` (srpski i engleski tekst jedan pored drugog). Novi lek = novi zapis u tom fajlu.
- **Društvene mreže:** lista `MREZE` u `build.py`. Za novi profil (X, Threads, TikTok…) dodajte jedan red; pojavljuje se u podnožju, na početnoj i u podacima za Google.
- **Meni:** `MENI` u `build.py` ima podmenije (naziv, link).
- **Redovne aktivnosti u kalendaru:** polje `ics` u `src/podaci/dogadjaji.json` pravi fajl `static/kalendar/<ime>.ics`.
- **Pretraga na početnoj:** `pretraga.json` za svaki jezik pravi se automatski pri izradi.
- **Slika za deljenje i ikonice:** `static/img/og-*.jpg`, `apple-touch-icon.png`, `icon-*.png`.
- CSS i JS se pri izradi umanjuju i dobijaju verziju u adresi (`style.css?v=…`), pa izmene stižu odmah.

## Dodato 26. 11. 2026 (drugi deo)

- `src/podaci/pitanja.json`, `prava.json`, `recnik.json`: stranice Najčešća pitanja, Prava pacijenata i Rečnik pojmova
  (srpski i engleski u istom fajlu). Pojmovi iz rečnika se automatski povezuju u tekstovima o bolestima i lekovima
  (prvo pojavljivanje; polje `osnove` su regex osnove reči).
- Napomena „ORS ne daje medicinske savete … 194“ na početnoj, bolestima, lekovima, rečniku i pitanjima (`MED_STRANE`).
- Kontakt: izbor grada (`data-grad` na karticama).
- IPS QR kodovi: `static/img/ips/*.svg`, pravi ih `alati/ips_qr.py` (treba `pip install segno`, samo kad se promeni račun ili iznos).
- Članstvo: obrazac za prijavu koji priprema poruku u programu za e-poštu (sajt ništa ne čuva); dopuna u privatnost.html#clanstvo.
- Donacije: izbor iznosa sa značenjem i QR kodom.
- Pages CMS za vesti i događaje: `.pages.yml`, uputstvo u `CMS.md`.
- Slike u člancima: width/height, srcset sa kopijom od 800 px (`_male/`), lenjo učitavanje.
- `PRISTUPACNOST.md`: rezultati automatskih provera, ručni test sa čitačem ekrana i plan za titlove.

## Dodato 26. 11. 2026 (treći deo)

- **Mesečni bilten:** `bilten.html` se pravi automatski (vesti iz poslednjih 12 meseci, po mesecima).
- **RSS:** `rss.xml` (ćirilica) i `lat/rss.xml` (latinica), poslednjih 30 vesti; `en/rss.xml` je kopija latiničnog.
- **Pretraga punog teksta:** `pretraga-tekst.json` (jedinstvene reči iz glavnog teksta svake stranice, bez kvačica).
  Arhiva i pretraga na početnoj ga učitavaju tek kad zatreba (oko 270 KB zipovano).
- **Stare vesti:** vesti starije od 3 godine dobijaju žuti okvir sa upozorenjem (`stranica_clanka` u `build.py`).
- **„Ukratko“ na vestima:** `src/podaci/vesti-ukratko.json` (id vesti → [srpski, engleski]).
- **Priručnik o poslu:** `src/stranice/posao-prirucnik.html`.
- **Prava pacijenata:** u `prava.json` blok tipa `"ol"` pravi numerisanu listu koraka.
- **Engleski:** 115 vesti prevedeno (`src/prevodi/en-vesti.json`).

## Dodato 26. 11. 2026 (početna, 65–72)
- Početna: Alati za pacijente, Brzo do odgovora (izbor leka i grada), 3 najčešća pitanja ({{PITANJA:3}}), Preporuka meseca ({{PREPORUKA}}, menja se po mesecu, PREPORUKA_IDS u build.py), traka partnera, dugme Mesečni bilten.
- Slajder događaja na početnoj: do 5 najnovijih iz `galerija.json` (`SLAJDER_BROJ`, `SLAJDER_SEKUNDE` u `build.py`), niz kartica sa istaknutom u sredini i zatamnjenim susednim. Menja se sam na 8 s, tačkice i strelice kruže, pauza na miš/fokus i dugme Zaustavi; uz „Smanji pokrete“ ne kreće sam. Događaj sa `bez_galerije` je samo u slajderu (bez stranice u Galeriji).
- Baner za svetski dan: `data-svetski-dani` na vrhu početne, prikazuje se 7 dana pre datuma (datumi u data-od/data-do, MM-DD).
- ORS u medijima: monohromatski SVG logotipi u static/img/mediji/ (N1 sa sajta n1info.rs; Danas i Novosti vektorizovani iz zvaničnih PNG logotipa). Kad stignu zvanični SVG fajlovi, samo zameniti fajlove.
