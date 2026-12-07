// Mali statički server za merenje brzine: šalje dist/ kompresovan brotlijem (kvalitet 5), kao Cloudflare.
// python3 -m http.server ne kompresuje ništa, a brotli 11 je spor pa Lighthouse daje lažno loše rezultate.
// Upotreba:  node alati/server-brotli.js FASCIKLA PORT
const http = require('http'), fs = require('fs'), path = require('path'), zlib = require('zlib');
const [koren = 'dist', port = '8770'] = process.argv.slice(2);
const KOREN = path.resolve(koren);
const TIP = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml',
  '.xml': 'application/xml; charset=utf-8', '.txt': 'text/plain; charset=utf-8', '.webmanifest': 'application/manifest+json',
  '.ics': 'text/calendar; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.webp': 'image/webp', '.avif': 'image/avif', '.gif': 'image/gif', '.ico': 'image/x-icon', '.woff2': 'font/woff2',
  '.woff': 'font/woff', '.pdf': 'application/pdf', '.mp4': 'video/mp4', '.webm': 'video/webm',
};
const TEKST = /^(text\/|application\/(json|xml|manifest)|image\/svg)/;
const kes = new Map();   // isti fajl se kompresuje samo jednom

http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  let f = path.join(KOREN, p);
  if (!f.startsWith(KOREN)) { res.writeHead(403).end(); return; }
  try { if (fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); } catch (e) {
    if (fs.existsSync(f + '.html')) f += '.html';
  }
  if (!fs.existsSync(f)) {
    res.writeHead(404, { 'Content-Type': TIP['.html'] });
    res.end(fs.existsSync(path.join(KOREN, '404.html')) ? fs.readFileSync(path.join(KOREN, '404.html')) : 'Nema');
    return;
  }
  const tip = TIP[path.extname(f).toLowerCase()] || 'application/octet-stream';
  const zaglavlja = { 'Content-Type': tip, 'Cache-Control': p.includes('/static/') ? 'public, max-age=31536000' : 'no-cache' };
  let telo = fs.readFileSync(f);
  if (TEKST.test(tip) && /\bbr\b/.test(req.headers['accept-encoding'] || '')) {
    if (!kes.has(f)) kes.set(f, zlib.brotliCompressSync(telo, { params: { [zlib.constants.BROTLI_PARAM_QUALITY]: 5 } }));
    telo = kes.get(f); zaglavlja['Content-Encoding'] = 'br'; zaglavlja['Vary'] = 'Accept-Encoding';
  }
  zaglavlja['Content-Length'] = telo.length;
  res.writeHead(200, zaglavlja);
  res.end(req.method === 'HEAD' ? undefined : telo);
}).listen(+port, '127.0.0.1', () => console.log(`Server: http://127.0.0.1:${port}/ (${KOREN})`));
