// HTML -> PDF za štampu (Chromium preko Playwright-a). Argumenti: [ulaz.html izlaz.pdf širina_mm visina_mm]...
const { chromium } = require('playwright');
const { pathToFileURL } = require('url');
(async () => {
  const a = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  for (let i = 0; i < a.length; i += 4) {
    await p.goto(pathToFileURL(a[i]).href, { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: a[i + 1], width: a[i + 2] + 'mm', height: a[i + 3] + 'mm', printBackground: true, preferCSSPageSize: true, tagged: true });
  }
  await b.close();
})();
