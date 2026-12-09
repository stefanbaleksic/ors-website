# SEO na sajtu ORS

Kratak pregled: šta sajt već radi za pretraživače, šta je dodato 6. 12. 2026 i šta traži Stefana.

## Prelazak na ors.rs (najvažnije)

Sajt je sada na probnoj adresi (workers.dev). Da Google ne bi zapamtio probnu adresu, u `build.py` stoji:

```python
SAJT_URL = "https://www.ors.rs"   # adresa u canonical, hreflang, sitemap-u, og:image
INDEKSIRANJE = False              # dok je False: noindex na svakoj stranici i zaglavlje X-Robots-Tag
```

Kad sajt pređe na ors.rs, u `build.py` promenite:

1. `INDEKSIRANJE = True`
2. `BILTEN_ADRESA = "https://www.ors.rs/"`

Posle prve objave na ors.rs (traži Stefana):

- [ ] **Google Search Console**: dodati svojstvo tipa *Domain* za `ors.rs` (potvrda TXT zapisom u Cloudflare DNS-u), pa u *Sitemaps* poslati `https://www.ors.rs/sitemap.xml`.
- [ ] **Bing Webmaster Tools**: „Import from Google Search Console“ (jedan klik, pokriva i DuckDuckGo i Yahoo).
- [ ] U Search Console › *URL inspection* zatražiti indeksiranje za početnu, Bolesti, Kontakt i Članstvo.
- [ ] Proveriti da stare adrese sa ors.rs vode na nove (301): `_redirects` / `.htaccess` se prave automatski u `build.py` (`preusmerenja()`).
- [ ] [Rich Results Test](https://search.google.com/test/rich-results) za po jednu vest, bolest, brošuru, Česta pitanja i Događaje.
- [ ] **Google Business Profile** za udruženje (adresa Resavska 69, telefon helpera, radno vreme): pojavljuje se na mapama i u pretrazi „ORS Beograd“.
- [ ] Posle 2–4 nedelje u Search Console pogledati *Pages* (zašto neke stranice nisu indeksirane) i *Core Web Vitals*.

Probna adresa nacrta (Worker `ors-sajt-nacrt`) i dalje dobija `Disallow: /` u `robots.txt` (objava.yml).

## Šta je već postojalo (pre 6. 12.)

- Jedinstveni `<title>`, `description`, Open Graph i Twitter kartice na svakoj stranici; za vesti naslovna fotografija 1200×630.
- `canonical` i `hreflang` (sr-Latn, sr-Cyrl, en, x-default); engleska stranica bez prevoda dobija noindex i nema hreflang ka sebi.
- `sitemap.xml` sa svim jezicima i alternativama, `robots.txt` (AI botovi za trening isključeni), `security.txt`, RSS po jeziku.
- JSON-LD: NGO + WebSite (početna), NewsArticle (vesti, sa autorom), MedicalWebPage + MedicalCondition (bolesti, lekovi), FAQPage (Česta pitanja), Event (redovne aktivnosti), BreadcrumbList.
- Alt tekstovi: sve fotografije u tekstu imaju opis; prazan `alt=""` imaju samo ukrasne slike (zastavice, sličice u karticama uz naslov, umnožene slike za štampu).
- Slike sa `width`/`height`, `loading="lazy"`, `fetchpriority="high"` na naslovnoj fotografiji.

## Dodato 6. 12. 2026

- **`INDEKSIRANJE`** podešavanje (vidi gore): noindex + `X-Robots-Tag` dok sajt nije na ors.rs.
- **Naslovi**: stranice sa istim naslovom se razlikuju (tema „Psihološki kutak: tekstovi“ prema stranici „Psihološki kutak“; stara vest o brošuri dobija godinu, npr. „Torba sa alatom protiv bola (2015)“). Naslov duži od 70 znakova ne dobija „ | ORS“, da se u rezultatu vidi ceo.
- **Opisi**: najviše 160 znakova (skraćeno na celu reč, „…“); bilo je 996 predugih. Kratki opisi tema i galerija dopunjeni jednom rečenicom (sr, ćirilica, en). Vesti sa istim opisom (ista pozivnica više godina) dobijaju naslov na početak opisa.
- **Slike za deljenje** (og:image) i za stranice koje nisu vesti: bolesti, galerije, članstvo, donacije… (prva veća fotografija iz teksta); brošure dobijaju naslovnu stranu brošure na svetloroze podlozi. Popravljeno: vesti sa premalom fotografijom upućivale su na sliku za deljenje koja ne postoji; sada dobijaju opštu sliku ORS-a.
- **Structured data**: BreadcrumbList na svakoj stranici; MedicalWebPage za sve brošure (`vodic-*`) i `dijagnoza-*`; AboutPage (O nama), ContactPage (Kontakt), CollectionPage (arhiva, galerija, materijali); FAQPage iz harmonika sa pitanjima (bolesti, mobilna aplikacija, početna); Event dobija `startDate` (sledeći termin), adresu i sliku; NGO podaci i na O nama i Kontaktu.
- **Sitemap `<lastmod>`**: pravi datum poslednje izmene iz istorije repozitorijuma (vest: datum objave), umesto današnjeg datuma na svim stranicama posle svake noćne objave. Stranice bez pouzdanog datuma nemaju `<lastmod>`.
- **Pretraga** (`pretraga.html`): noindex i van sitemap-a (prazna stranica, rezultati se prave u pregledaču).
- Stranice samo na latinici sa noindex (offline, komponente) više nemaju hreflang ka nepostojećim verzijama.
- **CLS na brošurama i bolestima**: dugmad „Čitaj naglas“ i „Režim čitanja“ zauzimaju mesto i pre učitavanja skripte, a „Sačuvaj za čitanje bez interneta“ je poravnato sa ostalima. Pomeranje 0,106 → 0,006 (desktop).

## Merenje (lokalno, spori 4G + 4× sporiji procesor)

| Stranica | LCP mobilni | CLS |
|---|---|---|
| Početna | 2,7 s | 0 |
| Bolest (lupus) | 2,1 s | 0 |
| Vest (AGORA 2026) | 2,2 s (bilo 3,0 s) | 0 |
| Kontakt, Članstvo, Događaji, O nama | 1,6–1,8 s | 0 |
| Brošura (kalcijum) | 1,8 s | 0,006 |

Na vestima je naslov (h1) najveći element, pa je 6. 12. animacija „zavesa u boji“ na naslovu vesti isključena (Stefan): LCP 3,0 → 2,2 s. Ostale stranice i dalje imaju animaciju naslova. Na početnoj je LCP fotografija sa otkrivanjem (image reveal), namerno ostavljeno.

## Ostalo za kasnije

- JSON-LD je samo na latinici (glavna verzija); ćirilica i engleski imaju canonical i hreflang, što je dovoljno.
- Oko 470 starih vesti ima naslov duži od 65 znakova (naslovi sa starog sajta); Google ih skraćuje u rezultatu, ali ih ne kažnjava.
- Oko 100 vesti ima opis kraći od 70 znakova (kratak izvod na starom sajtu); polje „Ukratko“ u CMS-u ih popravlja.

## AI agenti i asistenti (8. 12. 2026)

Provera: Lighthouse 13.7, kategorija „Agentic Browsing“ (`npx lighthouse URL --only-categories=agentic-browsing`). WebMCP provere rade samo uz Chrome zastavice `--enable-experimental-web-platform-features --enable-features=WebMCP,WebMCPTesting,DeclarativeWebMCP`. Lokalno 8. 12: 1/1 na početnoj, vesti, bolesti, članstvu, volontiranju, pričama, partnerima, kontaktu, događajima i EN početnoj.

- **llms.txt** (llmstxt.org): `/llms.txt` na latinici (vodi na `/lat/`) i `/en/llms.txt`. Pravi ih `napravi_llms_txt()`; grupe stranica su u `LLMS_GRUPE`, naslovi i opisi se uzimaju iz `<title>` i meta opisa, pa prate CMS. Kad se INDEKSIRANJE uključi, stranice sa noindex ispadaju iz spiska.
- **robots.txt**: botovi za trening modela su i dalje blokirani. PerplexityBot je pušten (pretraga sa navođenjem izvora). Red `Content-Signal: search=yes, ai-input=yes, ai-train=no` kaže isto mašinski. Na novom Cloudflare nalogu proverite da opcija „Manage robots.txt“ / AI Crawl Control ne prepiše ovaj fajl.
- **WebMCP** (Chrome, probna faza): obrasci imaju `toolname` i `tooldescription` (opisi na engleskom, jer ih čita model). Alati: `search_site` (sam šalje), `open_medicine_page`, `find_local_helper`, `subscribe_newsletter`, `report_accessibility_problem`, `apply_for_membership`, `submit_member_story`, `register_for_event`, `apply_as_volunteer`, `partner_inquiry`. Obrasci sa ličnim podacima nemaju `toolautosubmit`: agent popuni, osoba pregleda i pošalje. Za stvarne korisnike pre nego što Chrome uključi WebMCP za sve treba token sa developer.chrome.com/origintrials za ors.rs, upisan u `WEBMCP_OT`. Novi obrazac: dodajte oba atributa (u CMS bloku „Obrazac“ to ide samo), a grupi kućica `toolparamdescription` na fieldset.
- **ard.json** (Agentic Resource Discovery): namerno ga nema. On opisuje alate koje agenti pozivaju preko API-ja ili MCP-a, a ORS ih nema. Ima smisla ako asistent dobije javni MCP server.
- **Stablo pristupačnosti**: linkovi „Pročitajte vest“ i „Fotografije“ u slajderu i „Pustite video“ imaju skriven nastavak sa naslovom, pa agent i čitač ekrana razlikuju linkove. Skriveni tekst počinje crticom jer Chrome dodaje razmak oko skrivenog teksta.
