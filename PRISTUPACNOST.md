# Pristupačnost: provera čitačem ekrana i titlovi

## Šta je provereno automatski (26. 11. 2026)

- axe-core (WCAG 2.0, 2.1, 2.2 AA i dobra praksa), svetla i tamna tema, 16 stranica na latinici, ćirilici i engleskom:
  0 grešaka.
- Struktura za čitače ekrana na 15 stranica: tačno jedan h1, bez preskakanja nivoa naslova, svi delovi navigacije
  imaju različit naziv, sva polja imaju labelu, svi linkovi i dugmad imaju ime, nema duplih id-jeva, jezik stranice
  je tačan (sr-Latn, sr-Cyrl, en).
- Obrazac za članstvo: posle slanja praznog obrasca fokus ide na prvo pogrešno polje, greške su povezane sa poljem
  (aria-describedby, aria-invalid) i prikazuju se tekstom, ne samo bojom.
- Izbor grada (Kontakt): rezultat se najavljuje (aria-live), a bez JavaScript-a ceo spisak podružnica ostaje vidljiv.

Automatski alati ne zamenjuju stvarno slušanje sajta. Ovo treba da proveri osoba koja koristi čitač ekrana.

## Ručni test (oko 30 minuta po čitaču)

Čitači: **NVDA** sa Firefox-om ili Chrome-om na Windows-u i **VoiceOver** sa Safari-jem na iPhone-u.
Ako u udruženju postoji član koji svakodnevno koristi čitač ekrana, njegov utisak vredi više od bilo koje liste.

| # | Zadatak | Šta treba da se čuje ili desi |
|---|---|---|
| 1 | Otvoriti početnu, pritisnuti Tab | Prvo „Preskoči na sadržaj“, Enter vodi na glavni sadržaj |
| 2 | Lista naslova (NVDA: Insert+F7, VoiceOver: rotor › Naslovi) | Naslovi imaju smisla i bez okolnog teksta |
| 3 | Glavni meni, otvoriti podmeni „Podrška“ | Dugme najavljuje „Podmeni: Podrška, skupljeno/prošireno“, Esc zatvara |
| 4 | Promeniti pismo u ćirilicu i jezik u engleski | Čitač menja izgovor (srpski/engleski glas) |
| 5 | Kontakt › Vaš grad › izabrati Niš | Čita se kartica podružnice u Nišu |
| 6 | Članstvo › poslati prazan obrazac | Fokus na „Ime i prezime“, čita se poruka o grešci |
| 7 | Članstvo › popuniti i poslati | Otvara se program za e-poštu ili se najavljuje „Poruka je pripremljena“ |
| 8 | Donacije › izabrati 2.000 din strelicama | Izbor se najavljuje, QR kod ima opis sa iznosom |
| 9 | Stranica leka, link iz rečnika (npr. „biosimilar“) | Link vodi na objašnjenje u rečniku |
| 10 | Vest sa videom › „Pustite video“ | Plejer dobija fokus i može da se pokrene tastaturom |
| 11 | Dugme „Prikaz i pristupačnost“ › A+ i Tamni režim | Najavljuje se dijalog „Prikaz i pristupačnost“; dugmad najavljuju da li su uključena („pritisnuto“); Tab ne izlazi iz panela, Esc ga zatvara i fokus se vraća na dugme |
| 12 | Panel › „Vrati podrazumevano“ | Najavljuje se „Prikaz je vraćen na podrazumevani.“ i sve opcije su isključene |

Zapišite šta je nejasno ili se ne čuje i pošaljite na udruzenje@ors.rs.

## Titlovi za YouTube video

Sajt pri puštanju videa sada traži titlove na jeziku stranice (cc_load_policy=1, cc_lang_pref=sr ili en).
Titlove na samom videu može da doda samo vlasnik YouTube kanala ORS-a:

1. YouTube Studio › Titlovi › izabrati video. YouTube za srpski obično sam pravi automatske titlove.
2. Pregledati i ispraviti automatske titlove (imena lekova, bolesti i ljudi su najčešće pogrešni), pa ih objaviti.
   Za predavanje od sat vremena računajte oko 1–2 sata ispravki.
3. Prvo uraditi videe koji su najviše gledani i predavanja sa kongresa.
4. Po želji dodati i engleske titlove (YouTube nudi automatski prevod već ispravljenih srpskih titlova).

Videi bez ispravljenih titlova nisu u skladu sa WCAG 2.2 AA (kriterijum 1.2.2) za osobe oštećenog sluha.
