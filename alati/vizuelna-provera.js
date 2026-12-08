// Vizuelna provera (poređenje snimaka ekrana) pri svakom PR-u.
// Snima iste stranice na dve verzije sajta: BAZA (main, pre izmene) i NOVO (sa izmenom iz PR-a),
// na računaru i telefonu, u svetloj i tamnoj temi, pa ih poredi piksel po piksel.
// Obe verzije se snimaju na istoj mašini u istom trenutku, pa fontovi, datumi i sistem ne prave lažne razlike.
//
// Poziva je .github/workflows/provera-izgleda-i-brzine.yml:
//   node vizuelna-provera.js http://127.0.0.1:8771/ http://127.0.0.1:8772/ ../vizuelno
// U fascikli ../vizuelno ostaju: izvestaj.md i, za svaku promenjenu stranicu, slika „pre | posle | razlika“.
// Izlaz 1 ako se bar jedna stranica promenila (namerne promene se odobravaju oznakom „izgled-odobren“ na PR-u).
const { chromium } = require('playwright');
const { PNG } = require('pngjs');
const pixelmatch = require('pixelmatch');
const fs = require('fs'), path = require('path');
const [BAZA, NOVO, IZLAZ = 'vizuelno'] = process.argv.slice(2);

// Glavne stranice (svaki tip rasporeda bar jednom) + ćirilica i engleski.
const STRANICE = process.env.ORS_STRANICE ? process.env.ORS_STRANICE.split(',') : [
  'index.html', 'bolesti.html', 'bolest-reumatoidni-artritis.html', 'vodic-10-koraka.html', 'lekovi.html',
  'lek-metotreksat.html', 'vest-832.html', 'tema-vesti.html', 'dogadjaji.html', 'galerija.html', 'podrska.html',
  'clanstvo.html', 'donacije.html', 'kontakt.html', 'o-nama.html', 'mobilna-aplikacija.html', '404.html',
  'cir/index.html', 'en/index.html',
];
const EKRANI = { racunar: { width: 1280, height: 900 }, telefon: { width: 390, height: 844, isMobile: true, hasTouch: true, deviceScaleFactor: 1 } };
const TEME = { svetla: 'light', tamna: 'dark' };
const PRAG = 0.001;            // promenjeno ako se razlikuje više od 0,1% piksela (ili 200 piksela na maloj stranici)
const MAKS_VISINA = 12000;     // veoma duge stranice se seku (oba snimka isto)

// Sve što se pomera ili zavisi od vremena se gasi: animacije, prelazi, treptući kursor, glatki skrol.
const MIRNO_CSS = `*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important;scroll-behavior:auto!important}
html{visibility:visible!important}
*{content-visibility:visible!important}`; // content-visibility:auto (naslovna) bi na snimku cele stranice ostavio prazne sekcije

// Jedan snimak sme da traje najviše 2 minuta (zaglavljena stranica ne sme da zaustavi celu proveru).
function snimi(...arg) {
  return Promise.race([snimiStranicu(...arg), new Promise((_, ne) => setTimeout(() => ne(new Error('snimak je trajao duže od 2 minuta')), 120000))]);
}

async function snimiStranicu(browser, adresa, stranica, ekran, tema) {
  const ctx = await browser.newContext({ viewport: { width: ekran.width, height: ekran.height }, isMobile: !!ekran.isMobile,
    hasTouch: !!ekran.hasTouch, deviceScaleFactor: 1, colorScheme: tema, reducedMotion: 'reduce', locale: 'sr-RS', timezoneId: 'Europe/Belgrade' });
  // traka o kolačićima se pamti kao „odbijeno“ da ne bi prekrivala sadržaj; mirni režim kao u podešavanjima
  await ctx.addInitScript(() => { try { localStorage.setItem('ors-saglasnost', JSON.stringify({ a: false, m: false, v: 1, d: Date.now() })); localStorage.setItem('ors-mirno', '1'); } catch (e) {} });
  const origin = new URL(adresa).origin;
  await ctx.route(u => !u.href.startsWith(origin), r => r.abort());   // spoljne usluge (mape, video, analitika) se ne snimaju
  const pg = await ctx.newPage();
  try {
    await pg.goto(adresa + stranica, { waitUntil: 'load', timeout: 60000 });
    await pg.addStyleTag({ content: MIRNO_CSS });
    // lenje slike: prođi kroz celu stranicu da se učitaju, pa sačekaj samo vidljive (skrivene se nikad ne učitaju)
    await pg.evaluate(async () => {
      const h = Math.min(document.documentElement.scrollHeight, 12000);
      for (let y = 0; y < h; y += innerHeight / 2) { scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); }
      scrollTo(0, 0);
      document.querySelectorAll('img').forEach(i => { i.loading = 'eager'; i.decoding = 'sync'; });
      const vidljive = () => [...document.images].filter(i => i.offsetParent !== null || i.getClientRects().length);
      const kraj = Date.now() + 15000;
      while (Date.now() < kraj && vidljive().some(i => !i.complete)) await new Promise(r => setTimeout(r, 100));
      // slika je „complete“ pre nego što je dekodirana (AVIF); bez ovoga snimak ponekad uhvati prazno mesto
      await Promise.race([Promise.all(vidljive().map(i => i.decode().catch(() => {}))), new Promise(r => setTimeout(r, 8000))]);
      await document.fonts.ready;
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    });
    await pg.waitForTimeout(300);
    const visina = await pg.evaluate(() => document.documentElement.scrollHeight);
    // fullPage mora ostati true i uz clip, inače se clip seče na veličinu ekrana
    const opcije = { fullPage: true, clip: visina > MAKS_VISINA ? { x: 0, y: 0, width: ekran.width, height: MAKS_VISINA } : undefined, animations: 'disabled', caret: 'hide' };
    // snima dok dva uzastopna snimka ne budu ista (slika koja se tek iscrtava ne sme da uđe u poređenje)
    let pre = await pg.screenshot(opcije);
    for (let k = 0; k < 5; k++) {
      await pg.waitForTimeout(400);
      const sad = await pg.screenshot(opcije);
      if (sad.equals(pre)) return sad;
      pre = sad;
    }
    return pre;
  } finally { await ctx.close(); }
}

// Dve slike različite visine: dopuni kraću (ljubičasto, da se odmah vidi) do iste veličine.
function dopuni(png, w, h) {
  if (png.width === w && png.height === h) return png;
  const n = new PNG({ width: w, height: h });
  for (let i = 0; i < n.data.length; i += 4) { n.data[i] = 200; n.data[i + 1] = 0; n.data[i + 2] = 200; n.data[i + 3] = 255; }
  PNG.bitblt(png, n, 0, 0, Math.min(png.width, w), Math.min(png.height, h), 0, 0);
  return n;
}

// Jedna slika za pregled: pre | posle | razlika (crveno), sa razmakom.
function spoji(a, b, d) {
  const r = 16, w = a.width * 3 + r * 2, h = a.height;
  const n = new PNG({ width: w, height: h });
  n.data.fill(255);
  [a, b, d].forEach((p, i) => PNG.bitblt(p, n, 0, 0, p.width, p.height, i * (a.width + r), 0));
  return n;
}

(async () => {
  fs.mkdirSync(IZLAZ, { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined });
  const poslovi = [];
  for (const s of STRANICE) for (const e in EKRANI) for (const t in TEME) poslovi.push([s, e, t]);
  const promene = [], greske = []; let i = 0;
  async function radnik() {
    while (i < poslovi.length) {
      const [s, e, t] = poslovi[i++];
      const ime = `${s.replace(/\//g, '-').replace(/\.html$/, '')}-${e}-${t}`;
      try {
        // Razlika mora da se ponovi: stranica sa razlikom se snima još do 2 puta (obe verzije iznova).
        // Prava promena izgleda se vidi svaki put; slika uhvaćena usred iscrtavanja ne.
        let rez = null;
        for (let pokusaj = 0; pokusaj < 3; pokusaj++) {
          const [pa, pb] = await Promise.all([snimi(browser, BAZA, s, EKRANI[e], TEME[t]), snimi(browser, NOVO, s, EKRANI[e], TEME[t])]);
          let a = PNG.sync.read(pa), b = PNG.sync.read(pb);
          const visine = [a.height, b.height];
          const w = Math.max(a.width, b.width), h = Math.max(a.height, b.height);
          a = dopuni(a, w, h); b = dopuni(b, w, h);
          const d = new PNG({ width: w, height: h });
          const razlika = pixelmatch(a.data, b.data, d.data, w, h, { threshold: 0.1, includeAA: false, alpha: 0.2 });
          const udeo = razlika / (w * h);
          if (!(razlika > 200 && udeo > PRAG / 10 || udeo > PRAG)) { rez = null; break; }
          if (!rez || udeo < rez.udeo) rez = { udeo, visine, a, b, d };   // čuva se najmanja razlika
          console.log(`  ${s} (${e}, ${t}): razlika ${(udeo * 100).toFixed(3)}%, pokušaj ${pokusaj + 1}`);
        }
        if (rez) {
          promene.push({ s, e, t, ime, udeo: rez.udeo, visine: rez.visine });
          fs.writeFileSync(path.join(IZLAZ, ime + '.png'), PNG.sync.write(spoji(rez.a, rez.b, rez.d)));
        }
      } catch (err) { greske.push(`- \`${s}\` (${e}, ${t}): ${String(err).split('\n')[0].slice(0, 160)}`); }
    }
  }
  await Promise.all([radnik(), radnik(), radnik()]);
  await browser.close();

  promene.sort((x, y) => y.udeo - x.udeo);
  let md = `### Vizuelna provera: ${STRANICE.length} stranica × računar i telefon × svetla i tamna tema (${poslovi.length} snimaka)\n\n`;
  if (!promene.length && !greske.length) md += 'Izgled se nije promenio ni na jednoj snimljenoj stranici. ✅\n';
  if (promene.length) {
    md += `Izgled se promenio na **${promene.length}** snimaka. Ako je promena namerna, dodajte PR-u oznaku \`izgled-odobren\` i provera će proći.\n\n`;
    md += '| Stranica | Ekran | Tema | Promenjeno | Visina pre → posle |\n|---|---|---|---|---|\n';
    for (const p of promene) md += `| \`${p.s}\` | ${p.e} | ${p.t} | ${(p.udeo * 100).toFixed(2)}% | ${p.visine[0]} → ${p.visine[1]} px |\n`;
    md += '\nSlike „pre | posle | razlika“ (razlika crveno, ljubičasto = deo koga nema u jednoj verziji) su u prilogu ove provere, pod imenom **vizuelne-razlike**.\n';
  }
  if (greske.length) md += `\n#### Stranice koje nisu mogle da se snime (${greske.length})\n\n${greske.join('\n')}\n`;
  fs.writeFileSync(path.join(IZLAZ, 'izvestaj.md'), md);
  console.log(md);
  process.exit(promene.length || greske.length ? 1 : 0);
})();
