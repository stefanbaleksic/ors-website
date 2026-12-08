#!/usr/bin/env node
// Cloudflare podešavanja ORS-a kao kod: jednom komandom na bilo kom Cloudflare nalogu.
// Šta se podešava piše u podesavanja.json; uputstvo je u SELIDBA.md.
//
//   CLOUDFLARE_API_TOKEN=… CLOUDFLARE_ACCOUNT_ID=… node cloudflare/postavi.mjs            # samo pokazuje plan
//   CLOUDFLARE_API_TOKEN=… CLOUDFLARE_ACCOUNT_ID=… node cloudflare/postavi.mjs --primeni  # primenjuje
//   …                                                         --samo-nalog                 # bez zone ors.rs
//
// Skripta se može pokretati više puta: ono što već postoji preskače (R2, Web Analytics, pravila po opisu).
// Ne dira Turnstile, D1 ni tajne Worker-a (to je u SELIDBA.md, koraci 4–6). Potreban je Node 20+.

import { readFileSync } from "node:fs";

const P = JSON.parse(readFileSync(new URL("./podesavanja.json", import.meta.url), "utf8"));
const TOKEN = process.env.CLOUDFLARE_API_TOKEN;
const NALOG = process.env.CLOUDFLARE_ACCOUNT_ID;
const PRIMENI = process.argv.includes("--primeni");
const SAMO_NALOG = process.argv.includes("--samo-nalog");
const API = "https://api.cloudflare.com/client/v4";

if (!TOKEN || !NALOG) {
  console.error("Potrebni su CLOUDFLARE_API_TOKEN i CLOUDFLARE_ACCOUNT_ID (vidi SELIDBA.md, korak 1).");
  process.exit(1);
}

async function cf(metod, put, telo) {
  const o = await fetch(API + put, {
    method: metod,
    headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" },
    body: telo === undefined ? undefined : JSON.stringify(telo),
  });
  const j = await o.json().catch(() => ({}));
  if (!o.ok || j.success === false) {
    const e = new Error(`${metod} ${put}: HTTP ${o.status} ${JSON.stringify(j.errors || j)}`);
    e.status = o.status;
    throw e;
  }
  return j.result;
}

// Izmena se izvršava samo sa --primeni; inače se samo ispisuje.
async function uradi(opis, fn) {
  if (!PRIMENI) return console.log(`  [plan] ${opis}`);
  try { const r = await fn(); console.log(`  [ok]   ${opis}`); return r; }
  catch (e) { console.log(`  [GREŠKA] ${opis}\n           ${e.message}`); greske++; }
}
let greske = 0;

// ------------------------------------------------------------------ nalog
console.log(`\nNalog ${NALOG}${PRIMENI ? "" : "  (probni prolaz, ništa se ne menja; dodajte --primeni)"}`);

console.log("\nR2:");
let bucketi = [];
try { bucketi = ((await cf("GET", `/accounts/${NALOG}/r2/buckets`)).buckets || []).map((b) => b.name); }
catch (e) {
  console.log(`  R2 nije uključen na nalogu (Cloudflare › R2 › „Add R2 subscription“, besplatno do 10 GB). ${e.status || ""}`);
  bucketi = null;
}
if (bucketi) for (const b of P.r2_bucketi) {
  if (bucketi.includes(b.ime)) console.log(`  [već]  ${b.ime}`);
  else await uradi(`napravi bucket ${b.ime}`, () => cf("POST", `/accounts/${NALOG}/r2/buckets`, { name: b.ime, locationHint: "eeur" }));
}

console.log("\nWeb Analytics (bez kolačića):");
const sajtovi = (await cf("GET", `/accounts/${NALOG}/rum/site_info/list?per_page=100`).catch(() => [])) || [];
for (const host of P.web_analytics_hostovi) {
  const s = sajtovi.find((x) => x.host === host || x.ruleset?.zone_name === host);
  if (s) { console.log(`  [već]  ${host}: CF_ANALITIKA_TOKEN = ${s.site_token}`); continue; }
  const r = await uradi(`napravi Web Analytics za ${host}`, () =>
    cf("POST", `/accounts/${NALOG}/rum/site_info`, { host, auto_install: false }));
  if (r) console.log(`         CF_ANALITIKA_TOKEN = ${r.site_token}  (upisati u build.py, vidi SELIDBA.md)`);
}

// ------------------------------------------------------------------ zona ors.rs
if (SAMO_NALOG) { kraj(); process.exit(greske ? 1 : 0); }

const zone = await cf("GET", `/zones?name=${encodeURIComponent(P.zona)}&account.id=${NALOG}`);
if (!zone.length) {
  console.log(`\nZona ${P.zona} nije na ovom nalogu. Prvo je dodajte (SELIDBA.md, korak 2) ili pokrenite sa --samo-nalog.`);
  kraj(); process.exit(1);
}
const Z = zone[0].id;
console.log(`\nZona ${P.zona} (${Z}, plan ${zone[0].plan?.name}):`);

for (const [k, v] of Object.entries(P.zona_podesavanja)) {
  await uradi(`${k} = ${v}`, () => cf("PATCH", `/zones/${Z}/settings/${k}`, { value: v }));
}

if (P.bot_fight_mode) await uradi("Bot Fight Mode uključen", () => cf("PUT", `/zones/${Z}/bot_management`, { fight_mode: true, enable_js: true }));

// Pravila se prepoznaju po opisu: postojeća sa istim opisom se menjaju, tuđa pravila ostaju.
// zameniSve: besplatni plan dozvoljava samo 1 pravilo za ograničenje brzine, pa naše zamenjuje postojeće.
async function pravila(faza, nova, zameniSve = false) {
  let ep = null;
  try { ep = await cf("GET", `/zones/${Z}/rulesets/phases/${faza}/entrypoint`); } catch (e) { if (e.status !== 404) throw e; }
  const opisi = new Set(nova.map((r) => r.description));
  const tudja = (ep?.rules || []).filter((r) => !opisi.has(r.description));
  if (zameniSve && tudja.length) console.log(`  napomena: zamenjuje ${tudja.map((r) => `„${r.description}“`).join(", ")} (limit plana)`);
  const sva = [...(zameniSve ? [] : tudja.map(({ id, version, last_updated, ref, ...r }) => r)), ...nova];
  await uradi(`${faza}: ${nova.map((r) => `„${r.description}“`).join(", ")}`, () =>
    cf("PUT", `/zones/${Z}/rulesets/phases/${faza}/entrypoint`, { rules: sva }));
}
console.log("\nWAF:");
await pravila("http_request_firewall_custom",
  P.waf_pravila.map((r) => ({ description: r.opis, expression: r.izraz, action: r.akcija, enabled: true })));
const og = P.ogranicenje_brzine;
await pravila("http_ratelimit", [{
  description: og.opis, expression: og.izraz, action: "block", enabled: true,
  ratelimit: { characteristics: ["ip.src", "cf.colo.id"], period: og.period, requests_per_period: og.zahteva, mitigation_timeout: og.blokada },
}], /free/i.test(zone[0].plan?.name || ""));

// ors.rs → https://www.ors.rs (ista putanja), jer je SAJT_URL u build.py www.ors.rs.
if (P.preusmeri_na_www) await pravila("http_request_dynamic_redirect", [{
  description: "ORS: ors.rs na www.ors.rs", expression: `(http.host eq "${P.zona}")`, action: "redirect", enabled: true,
  action_parameters: { from_value: { status_code: 301, preserve_query_string: true,
    target_url: { expression: `concat("https://www.${P.zona}", http.request.uri.path)` } } },
}]);

console.log("\nWorker domeni:");
for (const [servis, domeni] of [[P.sajt_worker, P.domeni_sajta.filter((d) => !(P.preusmeri_na_www && d === P.zona))], [P.cms_worker, [P.domen_cms]]]) {
  for (const hostname of domeni) {
    await uradi(`${hostname} → Worker ${servis}`, () =>
      cf("PUT", `/accounts/${NALOG}/workers/domains`, { hostname, service: servis, zone_id: Z, environment: "production" }));
  }
}

if (P.dnssec) {
  console.log("\nDNSSEC:");
  const d = await uradi("uključi DNSSEC", () => cf("PATCH", `/zones/${Z}/dnssec`, { status: "active" }));
  if (d?.ds) console.log(`         DS zapis za registra (.rs): ${d.ds}`);
}

console.log("\nEmail Routing:");
const em = P.email_routing;
if (!em.ukljuci) console.log("  preskočeno (email_routing.ukljuci = false). Pročitajte upozorenje u podesavanja.json.");
else if (em.odredista.some((a) => a.startsWith("UPISATI"))) console.log("  preskočeno: upišite prave adrese u email_routing.odredista i pravila.");
else {
  const ima = ((await cf("GET", `/accounts/${NALOG}/email/routing/addresses`).catch(() => [])) || []).map((a) => a.email);
  for (const a of em.odredista) if (!ima.includes(a))
    await uradi(`odredište ${a} (stiže mejl za potvrdu, kliknuti link)`, () => cf("POST", `/accounts/${NALOG}/email/routing/addresses`, { email: a }));
  await uradi("uključi Email Routing (MX i SPF zapisi)", () => cf("POST", `/zones/${Z}/email/routing/dns`, { name: P.zona }));
  const postoje = ((await cf("GET", `/zones/${Z}/email/routing/rules`).catch(() => [])) || []);
  for (const p of em.pravila) {
    const telo = { name: `ORS ${p.adresa}`, enabled: true,
      matchers: [{ type: "literal", field: "to", value: p.adresa }], actions: [{ type: "forward", value: [p.salje_na] }] };
    const staro = postoje.find((r) => r.name === telo.name);
    await uradi(`${p.adresa} → ${p.salje_na}`, () => staro
      ? cf("PUT", `/zones/${Z}/email/routing/rules/${staro.id}`, telo)
      : cf("POST", `/zones/${Z}/email/routing/rules`, telo));
  }
  await uradi(`sve ostale adrese: ${em.sve_ostalo}`, () => cf("PUT", `/zones/${Z}/email/routing/rules/catch_all`,
    { enabled: true, matchers: [{ type: "all" }], actions: [{ type: em.sve_ostalo }] }));
}

kraj();
process.exit(greske ? 1 : 0);

function kraj() {
  console.log(PRIMENI ? `\nGotovo${greske ? `, grešaka: ${greske}` : ""}.` : "\nProbni prolaz završen. Za primenu dodajte --primeni.");
}
