# Cloudflare za ORS: šta je uključeno i kako se seli na drugi nalog

Sve Cloudflare usluge ORS-a su besplatne i opisane kao kod u ovom folderu:

- `podesavanja.json`: šta se podešava (R2, Web Analytics, WAF, Bot Fight Mode, Email Routing, DNSSEC, domeni).
- `postavi.mjs`: primenjuje to na bilo kom nalogu. Bez `--primeni` samo pokazuje plan.
- `../objava/wrangler.jsonc` i `wrangler-r2.jsonc`: Worker sajta (sa R2 ili bez njega).
- `../alati/r2-dokumenti.py`: šalje PDF i Word dokumente u R2.

## Stanje (8. 12. 2026, Stefanov nalog, sajt na workers.dev)

| Usluga | Stanje |
|---|---|
| Web Analytics (bez kolačića) | Uključeno za ors-sajt.stefan-b-aleksi.workers.dev, token je u `build.py` (`CF_ANALITIKA_TOKEN`). Nacrt se ne meri. U Privatnosti je već navedeno. |
| R2 (dokumenti) | R2 uključen 8. 12. (besplatno do 10 GB), bucket `ors-fajlovi` napravljen, promenljiva `R2_DOKUMENTI=da` u GitHub-u. Prva objava posle spajanja šalje dokumente u R2. Ako slanje ne uspe, objava ide po starom uz upozorenje. |
| WAF, Bot Fight Mode, DNSSEC, preusmerenje ors.rs → www | Pripremljeno za zonu ors.rs. workers.dev adresa nema zonu, pa ovde nema šta da se primeni. |
| Email Routing | Pripremljeno, isključeno (`"ukljuci": false`). Vidi upozorenje dole. |
| Turnstile | Već postoji (PR 43); na novom nalogu treba novi ključ (korak 5). |
| CMS (ors-cms.stefanbaleksic.com) | Zona stefanbaleksic.com već ima Bot Fight Mode i proveru procurelih lozinki; CMS ima i svoja ograničenja broja pokušaja. |

## Selidba na nalog na kom je ors.rs

1. **API token na novom nalogu** (My Profile › API Tokens › Create Custom Token), dozvole:
   Account: Workers Scripts Edit, Workers R2 Storage Edit, D1 Edit, Account Settings Edit (Web Analytics),
   Email Routing Addresses Edit, Turnstile Sites Edit. Zone (ors.rs): Zone Settings Edit, Zone WAF Edit,
   Bot Management Edit (ili Zone Edit), DNS Edit, Email Routing Rules Edit, Dynamic Redirect Edit.
   Account ID je na početnoj strani naloga, desno.
2. **Zona ors.rs** mora biti na tom nalogu (Add a domain, pa nameserveri kod registra .rs).
   Za preusmerenje ors.rs → www dodati DNS zapis `AAAA ors.rs 100::` sa narandžastim oblakom.
3. **Uključiti R2** u Cloudflare › R2 (besplatno do 10 GB mesečno; traži karticu).
4. **Jedna komanda** (prvo bez `--primeni` da se vidi plan):
   ```
   export CLOUDFLARE_API_TOKEN=… CLOUDFLARE_ACCOUNT_ID=…
   node cloudflare/postavi.mjs
   node cloudflare/postavi.mjs --primeni
   ```
   Ispisuje novi `CF_ANALITIKA_TOKEN` (upisati u `build.py`) i DS zapis za DNSSEC (uneti kod registra .rs).
   Worker domeni se vezuju tek kad Worker-i postoje, pa po potrebi pokrenuti ponovo posle koraka 6.
5. **Turnstile**: na novom nalogu napraviti widget za www.ors.rs i cms.ors.rs, pa nove ključeve upisati
   tamo gde su sada (vidi ors-website PR 43 i ors-cms). Turnstile se ne seli skriptom.
6. **Worker-i**:
   - Sajt: u GitHub-u (ors-website › Settings › Secrets and variables) zameniti `CLOUDFLARE_API_TOKEN` i
     `CLOUDFLARE_ACCOUNT_ID` novim, dodati promenljivu `R2_DOKUMENTI=da`, pa Actions › Objava sajta › Run workflow.
     Prva objava šalje sve dokumente u R2.
   - CMS (ors-cms): `npx wrangler d1 export ors-cms --remote --output ors-cms.sql` na STAROM nalogu;
     na novom `npx wrangler d1 create ors-cms`, novi `database_id` u `wrangler.jsonc`, u `routes` staviti
     `cms.ors.rs` i u `BETTER_AUTH_URL` `https://cms.ors.rs`, pa `npx wrangler d1 execute ors-cms --remote --file ors-cms.sql`,
     tajne ponovo (`node ors/postavi-tajne.mjs` ili `wrangler secret put`), `npm run deploy`.
     GitHub App za Pages CMS dobija novu adresu callback-a (cms.ors.rs).
7. **build.py**: `SAJT_URL` već je www.ors.rs; `INDEKSIRANJE = True`, `BILTEN_ADRESA = "https://www.ors.rs/"` (vidi SEO.md).
8. **Stranice grešaka** (greska-403/429/500/503.html, PR 27): Cloudflare › ors.rs › Custom Pages.
9. Proveriti: sajt, prijavu u CMS, jedan PDF (`/static/ors-fajlovi/…`), Web Analytics posle sat vremena,
   Security › Events (da WAF ne blokira prave posetioce).

## Email Routing: pre uključivanja

Email Routing preusmerava adrese @ors.rs na postojeće sandučiće (npr. Gmail uprave) i **menja MX zapise**.
Ako udruženje danas prima poštu na udruzenje@ors.rs preko hostinga, uključivanje bi tu poštu preusmerilo
i stari sandučić više ne bi primao mejlove. Uključiti samo ako se udruženje slaže da @ors.rs adrese budu
samo prosleđivanje. Tada u `podesavanja.json` upisati prave adrese i `"ukljuci": true`, pa pokrenuti
skriptu; svako odredište dobija mejl sa linkom za potvrdu. Slanje sa @ors.rs (bilten, obaveštenja) ide i dalje preko Resend-a.

## Šta ostaje van besplatnog

Ništa od ovoga ne košta. R2 naplaćuje tek preko 10 GB i milion upisa mesečno (ORS ima oko 0,4 GB).
Free plan dozvoljava 5 WAF pravila i 1 pravilo ograničenja brzine; ovde se koriste 3 i 1.
