// Sažetak Lighthouse merenja za komentar na PR-u (Markdown): tabela po stranici + spisak prekoračenja budžeta.
// Poziva je .github/workflows/lighthouse.yml:  node alati/lighthouse-sazetak.js lighthouse-izvestaj .lighthouseci/assertion-results.json
const fs = require('fs'), path = require('path');
const [fascikla = 'lighthouse-izvestaj', provere = '.lighthouseci/assertion-results.json'] = process.argv.slice(2);
const procitaj = f => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch (e) { return null; } };
const manifest = procitaj(path.join(fascikla, 'manifest.json')) || [];
const neuspesi = procitaj(provere) || [];
const OPIS = {
  'categories:performance': 'ocena brzine', 'categories:accessibility': 'ocena pristupačnosti',
  'first-contentful-paint': 'prvi prikaz (FCP, ms)', 'largest-contentful-paint': 'najveći sadržaj (LCP, ms)',
  'total-blocking-time': 'blokiranje (TBT, ms)', 'cumulative-layout-shift': 'pomeranje sadržaja (CLS)',
  'speed-index': 'brzina prikaza (Speed Index, ms)', 'total-byte-weight': 'težina stranice (bajtova)', 'network-requests': 'broj zahteva',
};
const stranica = u => new URL(u).pathname.replace(/^\//, '') || 'index.html';
const ms = v => Math.round(v).toLocaleString('sr-RS');

if (!manifest.length) { console.log('### Lighthouse budžet\n\nMerenje nije završeno; pogledajte zapis provere.'); process.exit(0); }
let md = '';
md += neuspesi.length
  ? `### Lighthouse budžet: sajt je sporiji od dozvoljenog ❌\n\n`
  : `### Lighthouse budžet: sve stranice su u okviru budžeta ✅\n\n`;
md += 'Telefon (simulirana 4G mreža i sporiji procesor), srednja vrednost od 3 merenja.\n\n';
md += '| Stranica | Brzina | Pristupačnost | FCP | LCP | TBT | CLS | Težina | Zahteva |\n|---|---|---|---|---|---|---|---|---|\n';
for (const r of manifest.filter(r => r.isRepresentativeRun)) {
  const lhr = procitaj(r.jsonPath) || procitaj(path.join(fascikla, path.basename(r.jsonPath)));
  if (!lhr) continue;
  const a = lhr.audits;
  md += `| \`${stranica(r.url)}\` | ${Math.round(r.summary.performance * 100)} | ${Math.round(r.summary.accessibility * 100)} | ${ms(a['first-contentful-paint'].numericValue)} ms | ${ms(a['largest-contentful-paint'].numericValue)} ms | ${ms(a['total-blocking-time'].numericValue)} ms | ${a['cumulative-layout-shift'].numericValue.toFixed(3)} | ${Math.round(a['total-byte-weight'].numericValue / 1024)} KB | ${a['network-requests'].details.items.length} |\n`;
}
if (neuspesi.length) {
  md += `\n#### Prekoračenja (${neuspesi.length})\n\n`;
  for (const n of neuspesi) {
    const st = n.url ? stranica(n.url) : '';
    const sta = OPIS[n.auditProperty ? `${n.auditId}:${n.auditProperty}` : n.auditId] || OPIS[n.auditId] || n.auditId;
    const izmereno = typeof n.actual === 'number' ? (n.actual <= 1 && /categories|layout/.test(n.auditId) ? n.actual : Math.round(n.actual)) : n.actual;
    md += `- \`${st}\`: ${sta} ${izmereno}, granica ${n.operator} ${n.expected}\n`;
  }
  md += '\nGranice su u `lighthouserc.json`. Ako je usporenje opravdano (npr. nova velika fotografija na naslovnoj), granicu menjajte svesno, u istom PR-u.\n';
}
console.log(md);
