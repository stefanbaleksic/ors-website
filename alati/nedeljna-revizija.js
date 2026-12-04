// Nedeljna provera SVIH stranica (latinica, ćirilica, engleski), u svetloj i tamnoj temi:
// pristupačnost (axe, WCAG 2.2 AA) i brzina (težina stranice, broj zahteva, veličina DOM-a, CLS, LCP).
// Poziva je .github/workflows/nedeljna-revizija.yml:  node nedeljna-revizija.js ADRESA dist izvestaj.md
// Izlaz 1 ako nešto pređe granicu; izveštaj (Markdown) ide u Issue.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const axe = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const [adresa, dist, izlaz] = process.argv.slice(2);

// Granice: sajt ih danas sve prolazi sa rezervom; prelazak znači da je nešto novo usporilo stranicu.
const GRANICE = { bajtova: 2000000, zahteva: 40, dom: 8000, cls: 0.1, lcp: 2500 };
const OPIS = { bajtova: 'težina stranice (bajtova)', zahteva: 'broj zahteva', dom: 'elemenata na stranici', cls: 'pomeranje sadržaja (CLS)', lcp: 'najveći sadržaj (LCP, ms)' };

function strane(dir, pre = '') {
  let out = [];
  for (const f of fs.readdirSync(path.join(dir, pre), { withFileTypes: true })) {
    const p = pre + f.name;
    if (f.isDirectory()) { if (!['static', 'bilten', '.well-known'].includes(f.name)) out = out.concat(strane(dir, p + '/')); }
    else if (f.name.endsWith('.html') && !/^(greska-|offline\.html)/.test(f.name)) out.push(p);
  }
  return out;
}

(async () => {
  const lista = strane(dist).sort();
  const poslovi = []; for (const tema of ['light', 'dark']) for (const p of lista) poslovi.push([tema, p]);
  const b = await chromium.launch(); let i = 0; const nalazi = [], greske = [];
  const origin = new URL(adresa).origin;
  async function radnik() {
    while (i < poslovi.length) {
      const [tema, p] = poslovi[i++];
      const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, colorScheme: tema, reducedMotion: 'reduce' });
      const pg = await ctx.newPage(); let bajtova = 0, zahteva = 0;
      pg.on('response', async r => { zahteva++; try { const h = await r.headerValue('content-length'); bajtova += h ? +h : (await r.body()).length; } catch (e) {} });
      await pg.route(u => !u.href.startsWith(origin), r => r.abort());   // spoljne usluge se ne mere
      try {
        await pg.addInitScript(() => { window.__lcp = 0; window.__cls = 0;
          new PerformanceObserver(l => { for (const e of l.getEntries()) window.__lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
          new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true }); });
        await pg.goto(adresa + p, { waitUntil: 'load', timeout: 60000 });
        await pg.waitForTimeout(300);
        const m = await pg.evaluate(() => ({ lcp: Math.round(window.__lcp), cls: +window.__cls.toFixed(3), dom: document.getElementsByTagName('*').length }));
        Object.assign(m, { bajtova, zahteva });
        for (const k in GRANICE) if (m[k] > GRANICE[k] && tema === 'light') nalazi.push(`- \`${p}\`: ${OPIS[k]} ${m[k]} (granica ${GRANICE[k]})`);
        await pg.addScriptTag({ content: axe });
        const v = await pg.evaluate(async () => (await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } })).violations
          .map(v => `${v.id} (${v.impact}, ${v.nodes.length}×): ${v.nodes[0].target.join(' ')}`));
        v.forEach(x => nalazi.push(`- \`${p}\` (${tema === 'dark' ? 'tamna' : 'svetla'} tema): ${x}`));
      } catch (e) { greske.push(`- \`${p}\`: ${String(e).split('\n')[0].slice(0, 160)}`); }
      await ctx.close();
      if (i % 200 === 0) console.log(`  ${i} / ${poslovi.length}`);
    }
  }
  await Promise.all([radnik(), radnik(), radnik(), radnik()]);
  await b.close();
  const ok = !nalazi.length && !greske.length;
  let md = `Nedeljna provera: ${lista.length} stranica, svetla i tamna tema.\n\n`;
  if (ok) md += 'Sve je u redu: nema problema sa pristupačnošću, sve stranice su ispod granica brzine.\n';
  if (nalazi.length) md += `### Problemi (${nalazi.length})\n\n${nalazi.slice(0, 150).join('\n')}${nalazi.length > 150 ? `\n- … i još ${nalazi.length - 150}` : ''}\n\n`;
  if (greske.length) md += `### Stranice koje nisu mogle da se otvore (${greske.length})\n\n${greske.slice(0, 50).join('\n')}\n`;
  fs.writeFileSync(izlaz, md);
  console.log(md);
  process.exit(ok ? 0 : 1);
})();
