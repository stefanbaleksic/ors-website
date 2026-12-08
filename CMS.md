# Uređivanje vesti i događaja (Pages CMS)

Vesti na početnoj i stranici Vesti (`src/podaci/vesti.json`) i događaji (`src/podaci/dogadjaji.json`)
mogu da se uređuju u pregledaču, kroz obrazac, bez otvaranja koda. Za to služi besplatni
[Pages CMS](https://pagescms.org). Podešavanje je već u fajlu `.pages.yml`.

## Šta je potrebno (jednom)

1. Izvorni kod sajta mora biti u GitHub repozitorijumu (može privatni).
2. Na https://app.pagescms.org se prijavite GitHub nalogom i dozvolite pristup tom repozitorijumu.
3. Za svakog urednika iz udruženja: dodajte ga kao saradnika na repozitorijumu (Settings › Collaborators)
   ili ga pozovite iz Pages CMS-a (Settings › Collaborators), pa ne mora da ima GitHub nalog.

## Svakodnevni rad

1. Otvorite app.pagescms.org › repozitorijum › **Vesti** ili **Događaji i dežurstva**.
2. Dodajte stavku (dugme „Add an entry“), popunite polja i sačuvajte. Redosled na sajtu je redosled u listi:
   najnovija vest ide na vrh.
3. Slike se otpremaju u `static/ors-slike/posts/cms/`. Koristite fotografije široke bar 1200 px.
4. Pages CMS čuva izmenu kao commit u repozitorijumu.

## Stranice od blokova

Početna, stranice iz menija (O nama, Članstvo, Kontakt, Donacije, Podrška, Projekti, Tek ste dobili
dijagnozu), vodiči, Posao, Svakodnevni život, Za porodicu, Materijali, Priprema za pregled, Lako za čitanje,
Privatnost i Pristupačnost čuvaju se u `src/podaci/stranice/*.json` i u CMS-u su raspoređene po stavkama
glavnog menija. Na početnoj je svaka sekcija jedan HTML blok: sekcije se pomeraju i brišu, a oznake `{{…}}`
(vesti, događaji, istaknuti događaj) popunjava build. U HTML-u su ostale stranice-alati i liste (pretraga,
dnevnik simptoma, listići, mobilna aplikacija) i vodiči koje prave skripte iz `alati/` (ishrana,
osteoporoza, priručnik o radu).

Bolesti, lekovi, česta pitanja, prava pacijenata i rečnik su u CMS-u sa poljima za srpski i engleski.
U fajlovima stoje kao `{"sr": …, "en": …}`; `cms_podaci.py` ih pri build-u vraća u oblik sa kojim radi build.py.
Svako polje iz tih fajlova mora biti opisano u `.pages.yml`, jer CMS pri čuvanju briše polja koja ne poznaje.
Svaka stranica ima listu **blokova** (naslov, tekst, koraci, kartice, ljudi, dokumenti, partneri,
podaci za uplatu, najnoviji tekstovi iz teme, HTML…) i **bočnu kolonu** (okvir „Na ovoj stranici“ i okviri
sa dugmetom, telefonom ili e-poštom). Blokovi se dodaju, brišu i pomeraju u CMS-u.

- Od blokova `blokovi.py` pravi isti HTML koji je ranije bio pisan ručno (latinica, ćirilica i engleski).
- Okvir „Na ovoj stranici“ sam navodi naslove koji imaju sidro i popunjeno polje „Tekst u okviru“.
- Helperi (Podrška) i kontakt kartice (Kontakt) imaju svoja polja: ime, grad, adresa, termin, telefon, e-pošta.
- Blok **HTML** je za delove koji još nemaju svoj obrazac (obrazac za prijavu, izbor iznosa donacije,
  izbor grada sa mapom, tabele). Menjajte ga pažljivo.
- Ostale stranice su i dalje u `src/stranice/*.html`. Nova stranica u blokove: `python3 alati/u-blokove.py ime`,
  pa obrisati `src/stranice/ime.html` i dodati je u `.pages.yml`.

## Članci (ceo tekst vesti)

U CMS-u: **Događaji i vesti → Članci**. Svaki članak je poseban fajl (`src/podaci/clanci/<broj>.json`),
a stranica `vest-<broj>.html` se pravi sama. Novi članak:

1. „Novi“, pa upišite naslov i teme. Datum je unapred današnji; **budući datum znači zakazanu objavu**
   (vest se pojavi na sajtu tog dana posle ponoći, a na probnoj adresi odmah). Broj članka se dodeljuje sam pri objavi.
2. Tekst pišite u editoru; fotografije se ubacuju iz biblioteke „Slike za vesti“.
3. Dokumenti (PDF, Word) idu u „Dokumenti za preuzimanje“ i pojavljuju se na kraju članka.
4. Da bi se vest videla i na početnoj, uključite **Istakni na početnoj** (kartica se pravi sama, ispred
   kartica iz odeljka Vesti).

Stariji članci sa posebnim HTML-om (`<figure>`, `<details>`, ukupno 4) mogu pri čuvanju u editoru da izgube
taj deo; njih je bolje menjati direktno na GitHub-u.

## Prijave sa sajta

Prijava za članstvo može da stiže u CMS (**Prijave sa sajta**, vidi je samo vlasnik), umesto da se samo
pripremi mejl. Uključuje se u `build.py`: `OBRASCI_URL = "https://ors-cms.stefanbaleksic.com/api/plugins/ors-obrasci/prijava"`.
Ako slanje ne uspe, obrazac kao i do sada pripremi mejl. Obaveštenje o novoj prijavi mejlom: ors-cms, UPUTSTVO.md.

**Pre uključivanja** treba ispraviti pasus u Privatnosti (sada piše da sajt ne čuva podatke o članovima).
Predlog teksta:

> Prijava za članstvo poslata preko sajta čuva se u sistemu za uređivanje sajta udruženja (Cloudflare), dostupna je
> samo ovlašćenim licima u udruženju i briše se čim se podaci upišu u evidenciju članova, a najkasnije posle 12 meseci.
> Dijagnozu upisujete samo ako želite. Pristanak za obradu dijagnoze možete povući u svakom trenutku porukom na
> udruzenje@ors.rs.

## Prijava na mesečni bilten (pretplatnici)

U podnožju svake stranice i na stranici `bilten.html` posetilac upisuje e-poštu. CMS mu šalje mejl za potvrdu
(stranica `bilten-potvrda.html`), a tek posle klika adresa dobija mesečni bilten (dvostruka potvrda, GDPR/ZZPL).
Svaki bilten ima svoj link za odjavu (`bilten-odjava.html`) i odjavu jednim klikom u Gmail-u i sličnim programima;
odjava briše adresu. Spisak pretplatnika je u CMS-u, meni **Bilten** (vidi samo vlasnik).
Podešavanje: tajna `ORS_BILTEN_KLJUC` u CMS-u i ista vrednost kao GitHub tajna `BILTEN_KLJUC` (vidi UPUTSTVO.md u ors-cms).
Mesečni bilten (`.github/workflows/mesecni-bilten.yml`) šalje svim potvrđenim pretplatnicima prvog dana u mesecu.

## Bilten (HTML mejl za članove)

Za svaki članak iz poslednjih 13 meseci sajt pri objavi napravi gotov HTML mejl u ORS šablonu
(`src/sabloni/bilten.html`): naslov, izvod, glavna slika, ceo tekst i dugme „Pročitajte na sajtu“.

1. U CMS-u otvorite članak, u meniju „⋯“ izaberite **Bilten (HTML mejl)**. Otvara se
   `…/bilten/vest-<broj>.html` (za nacrt na probnoj adresi, za objavljen članak na sajtu).
2. Proverite izgled, pa sačuvajte stranicu (Cmd+S, „Web Page, HTML Only“) ili kopirajte izvorni kod.
3. Ubacite HTML u alat kojim šaljete (Brevo, Mailchimp, MailerLite…). Oznaka `{{UNSUBSCRIBE_URL}}`
   u podnožju je za link za odjavu: većina alata je sama menja; ako Vaš koristi drugu oznaku,
   zamenite je pre slanja. Ako šaljete iz običnog mejla, uklonite red sa odjavom.

Slike u mejlu su JPEG (Outlook ne prikazuje WebP) i vuku se sa sajta, pa članak mora biti objavljen
pre slanja. Adresa sajta u mejlu je `BILTEN_ADRESA` u `build.py`; promenite je kad sajt pređe na ors.rs.
Folder `bilten/` je zabranjen pretraživačima (robots.txt).

## Galerija

U CMS-u: **Događaji i vesti → Galerija**. Novi događaj:

1. Dodajte stavku i prevucite je na vrh liste (prvi događaj je najnoviji i stoji i na početnoj).
2. Upišite naslov, adresu (npr. `dan-artritisa-2026`, stranica će biti `galerija-dan-artritisa-2026.html`), datum i kratak opis.
3. Broj vesti (npr. 832) ako postoji vest o događaju; bez njega nema dugmeta „Pročitajte vest“.
4. Dodajte fotografije (mogu i velike, direktno sa telefona). Prva je velika na stranici događaja.
5. Po želji izaberite naslovnu i fokus (x i y od 0 do 1), ako bi automatski isečak odsekao glave.

Pri objavi se fotografije same smanjuju: za kartice i mozaik na 800–900 px (WebP), a za prikaz u punoj
veličini na najviše 2400 px (`static/ors-slike/_velike/`). Naslovna 3:2 sa ujednačenom obradom boja pravi
se sama (`alati/naslovne-galerije.py --nove`) za svaki događaj koji je još nema. Ako ste fotografiju već
sami obradili, uključite „Naslovna je već obrađena“. Opis fotografije za čitače ekrana je „Naslov, fotografija N“.

## Objava

### Automatska objava (GitHub Actions)

Posle svake izmene u repozitorijumu (i kad Pages CMS sačuva vest) GitHub sam pokreće
`.github/workflows/objava.yml`: pravi sajt (`python3 build.py`), proverava sve linkove (`alati/provera.py`)
i, kad je objava uključena, šalje sajt na Cloudflare (Worker `ors-sajt`, podešavanje u `objava/wrangler.jsonc`).
Tok rada se vidi na GitHub-u, kartica **Actions**. Ako provera linkova ne prođe, sajt se ne objavljuje.

Uključivanje (jednom, radi vlasnik repozitorijuma i Cloudflare naloga):

1. **Dokumenti.** PDF i Word fajlovi arhive (~360 MB) nisu u gitu. Na GitHub-u: Releases › Draft a new release,
   tag `dokumenti`, priložiti fajl `ors-fajlovi.tar` (tar fascikle `static/ors-fajlovi`), Publish.
   Bez toga sajt se i dalje pravi, ali linkovi ka dokumentima vode na stari sajt.
2. **Cloudflare ključ.** Cloudflare › My Profile › API Tokens › Create Token › šablon „Edit Cloudflare Workers“.
   Na GitHub-u: Settings › Secrets and variables › Actions › New repository secret:
   `CLOUDFLARE_API_TOKEN` (taj ključ) i `CLOUDFLARE_ACCOUNT_ID` (Account ID sa početne strane Cloudflare-a).
3. **Uključiti objavu.** Isto mesto, kartica Variables › New repository variable: `OBJAVA_UKLJUCENA` = `da`.
4. Prva objava napravi Worker `ors-sajt` sa adresom `ors-sajt.<nalog>.workers.dev`. Kad je sve provereno,
   domen se dodaje u Cloudflare-u: Workers › ors-sajt › Settings › Domains & Routes.

Ručno pokretanje: Actions › Objava sajta › Run workflow.

### Pregled pre objave (grana „nacrt“)

U CMS-u gore levo izaberite granu **nacrt** i tamo radite izmene. Svaka sačuvana izmena se za par minuta vidi
na probnoj adresi https://ors-sajt-nacrt.stefan-b-aleksi.workers.dev/ (pretraživači je ne indeksiraju;
„Prikaži na sajtu“ na grani nacrt vodi tamo). Kad je sve u redu, u bočnom meniju kliknite
**Objavi nacrt na sajt**: izmene prelaze na glavnu granu i sajt se objavljuje.

Grana nacrt nastaje sama pri prvoj objavi glavne grane i sama prati sajt dok u njoj nema neobjavljenih izmena.
Izmene direktno na glavnoj grani i dalje idu odmah na sajt. Saradnici sa ograničenim pristupom vide samo
granu nacrt i ne vide dugme za objavu (podešavanje u ors-cms, UPUTSTVO.md).

### Pregled pre čuvanja (vesti i događaji)

U CMS-u, kod članka i kod Događaja, dugme **Pregled pre čuvanja** otvara stranicu sa probne adrese
(`cms-pregled-clanka.html` ili `cms-pregled-dogadjaja.html`) i u nju upisuje ono što urednik upravo kuca, bez čuvanja.
Raspored je isti kao na pravoj stranici. Stranice pravi `build.py` (`stranice_cms_pregleda`), a sadržaj upisuje
`static/js/cms-pregled.js`, koji prima poruke samo od adresa CMS-a. Stranice imaju noindex, nisu u pretrazi ni u mapi
sajta i niko ih ne vidi osim kroz CMS. Nova fotografija se u pregledu vidi tek kad stigne na probnu adresu (par minuta).

### Kad objava ne uspe

Ako pravljenje ili provera sajta ne prođe (najčešće neispravan link), sajt ostaje kakav je bio, a na GitHub-u
se otvara Issue „Objava sajta nije uspela“ sa linkom ka grešci; GitHub vlasniku šalje mejl. Sledeće greške
se dopisuju u isti Issue. Kad je popravljeno, Issue zatvorite.

### Engleski prevod

Rečenice koje još nemaju engleski prevod automatska objava šalje u Google Translate (najviše 150.000 znakova
po objavi), ako je na GitHub-u dodata tajna `GOOGLE_TRANSLATE_API_KEY` (Settings › Secrets and variables ›
Actions; ključ se pravi kako piše na vrhu `alati/prevedi.py`). Prevodi se odmah vide na sajtu, a u CMS-u
(**Engleski prevod (pregled)**) se po stranicama ispravljaju i označavaju kao provereni.

### Ručna objava

    python3 build.py
    python3 alati/prevedi.py     # samo ako želite engleski prevod novih tekstova
    python3 build.py

## Napomene

- Polje „Dodaj u kalendar“ popunjavajte samo za događaje koji se ponavljaju svake nedelje. Ako ostane prazno,
  dugme za kalendar se ne prikazuje.
- Nove vesti na engleskoj verziji ostaju na srpskom dok se ne pokrene `alati/prevedi.py`.
- Ostale stranice (`src/stranice/*.html`) i dalje se menjaju u kodu, jer imaju složeniji raspored.

## Obaveštenje o objavi i nedeljna provera linkova

- **Mejl posle objave**: u GitHub-u › Settings › Secrets and variables › Actions dodajte tajnu `RESEND_API_KEY` (isti Resend ključ kao u CMS-u) i promenljivu `OBAVESTI_ADRESE` (adrese odvojene zarezom). Dok jedno od toga nedostaje, mejl se ne šalje, a objava ide normalno. Pošiljalac je `OBAVESTI_OD` (podrazumevano `ORS CMS <cms@mail.stefanbaleksic.com>`).
- **Nedeljna provera**: `nedeljna-provera.yml` ponedeljkom proverava spoljne linkove (`alati/spoljni-linkovi.py`) i da li se svaka stranica otvara na živom sajtu (`alati/zivi-sajt.py`; adresa u promenljivoj `ZIVI_SAJT`, inače probna adresa). Kad nešto ne radi, otvara Issue sa oznakom `linkovi`, a kad je opet sve u redu, sam ga zatvara. Sajtovi koji ne odgovaraju GitHub-u (istek vremena, prekid veze) se samo navode, ne računaju se kao greška. Pokreće se i ručno (Actions › Nedeljna provera linkova › Run workflow).

## Zaštita obrazaca (Turnstile), ocene stranica i bezbednosni izveštaji

- **Turnstile**: javni ključ (Site Key) ide u `build.py`, red `TURNSTILE_SITEKEY = ""`; tajni ključ samo u Worker ors-cms
  (`npx wrangler secret put TURNSTILE_SECRET`). Ceo postupak: repo ors-cms, UPUTSTVO.md, „Zaštita od robota“.
  Turnstile štiti prijavu za članstvo i obrazac „Nešto ne mogu da pročitam“.
- **„Da li vam je ova stranica pomogla?“** stoji na dnu stranica sa sadržajem (ne na vestima i listama; spisak izuzetaka je
  `BEZ_OCENE` u build.py). Šalje se samo stranica i Da/Ne (i razlog sa spiska), zbir je u CMS-u na stranici **Ocene i bezbednost**.
- **CSP izveštaji**: pregledači javljaju blokiran sadržaj na `CSP_IZVESTAJI_URL` (CMS, `/api/ors-csp`); vide se na istoj stranici u CMS-u.
  Nova spoljna usluga (skripta, slika, okvir) mora da se doda u `csp()` u build.py, inače je pregledač blokira.

## Obrasci i prijave na događaje (7. 12. 2026)

- Blok **Obrazac** (na bilo kojoj stranici): polja se biraju u CMS-u (kratak/duži tekst, e-pošta, telefon, broj, izbor, kućice, izbor događaja). Prijave stižu u ORS CMS › Prijave sa sajta i mejlom udruženju; bez veze sa CMS-om obrazac priprema mejl. Koristi se na stranicama `volontiranje`, `za-partnere` i `prijava-na-dogadjaj`.
- Blok **Paketi saradnje**: dugme „Pitajte za ovaj paket“ bira isti po redu paket u prvom padajućem spisku obrasca.
- **Događaji i dežurstva**: „Prima prijave preko sajta“, broj mesta i rok. Dugme „Prijavite se“ se pojavi ispod događaja; CMS odbija prijave posle roka ili kad se mesta popune i šalje potvrdu mejlom.

## Priče članova

Stranica `price-clanova.html` (meni Podrška) prikazuje priče članova, a dok ih nema, prazno stanje sa pozivom da član
pošalje svoju. Ispod je obrazac za slanje priče.

1. Priča stiže u CMS: **Prijave sa sajta**, vrsta „Priča za sajt“ (i mejlom, kao ostale prijave). CMS je prima samo
   ako je osoba potvrdila saglasnost za objavu; uz priču se čuva i tačan tekst saglasnosti koji je videla.
2. Ako tekst skraćujete ili uređujete, pošaljite autoru konačnu verziju pre objave (tako piše u saglasnosti).
3. Objava: **Podrška › Priče članova (priče)**, nova stavka. Potpis upišite onako kako je autor izabrao (puno ime,
   samo ime, inicijali ili prazno za „Član ORS-a“). Polje **Saglasnost dobijena** = datum prijave; bez njega build
   priču preskače. Svaka priča dobija svoju stranicu `prica-<naslov>.html`.
4. Prijavu sa pričom **ne brišite dok je priča objavljena**: ona je dokaz saglasnosti („Obriši starije od 12 meseci“
   je ne dira).
5. Ako autor povuče saglasnost: uključite **Autor je povukao saglasnost** (priča se sklanja sa sajta pri sledećoj
   objavi), a zatim obrišite i stavku i prijavu.
