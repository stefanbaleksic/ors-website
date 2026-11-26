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

## Objava

Posle izmene treba ponovo napraviti sajt i objaviti ga:

    python3 build.py
    python3 alati/prevedi.py     # samo ako želite engleski prevod novih tekstova
    python3 build.py

Dok objava ne bude automatska (npr. Cloudflare Workers Builds povezan sa repozitorijumom, komanda
`python3 build.py`, izlazna fascikla `dist`), ovo radi osoba koja održava sajt, jednom mesečno.

## Napomene

- Polje „Dodaj u kalendar“ popunjavajte samo za događaje koji se ponavljaju svake nedelje. Ako ostane prazno,
  dugme za kalendar se ne prikazuje.
- Nove vesti na engleskoj verziji ostaju na srpskom dok se ne pokrene `alati/prevedi.py`.
- Ostale stranice (`src/stranice/*.html`) i dalje se menjaju u kodu, jer imaju složeniji raspored.
