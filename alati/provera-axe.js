// Poziva ga provera.py --axe: node provera-axe.js ADRESA strana1.html strana2.html ...
const { chromium } = require('playwright');
const axe = require('fs').readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const [adresa, ...strane] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(); let ukupno = 0;
  for (const tema of ['light', 'dark']) for (const s of strane) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, colorScheme: tema, reducedMotion: 'reduce' });
    const p = await ctx.newPage();
    await p.goto(adresa + s, { waitUntil: 'load' }); await p.addScriptTag({ content: axe });
    const v = await p.evaluate(async () => (await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } })).violations
      .map(v => `${v.id} (${v.impact}, ${v.nodes.length}x): ${v.nodes[0].target.join(' ')}`));
    v.forEach(x => console.log(`  ${tema} ${s}: ${x}`)); ukupno += v.length; await ctx.close();
  }
  console.log(`axe: ${strane.length} stranica x 2 teme, ${ukupno} problema`);
  await b.close(); process.exit(ukupno ? 1 : 0);
})();
