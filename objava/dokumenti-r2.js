// Worker „ors-sajt“ sa R2: dokumenti (PDF, Word…) sa adrese /static/ors-fajlovi/… dolaze iz R2 bucketa
// „ors-fajlovi“, a sve ostalo su statički fajlovi iz dist/ (kao i bez R2). Koristi se samo kad je u GitHub-u
// promenljiva R2_DOKUMENTI=da (vidi objava.yml i cloudflare/SELIDBA.md). Ako fajla nema u R2,
// pokušava se iz statičkih fajlova, pa stranica 404.

const PREFIKS = "/static/ors-fajlovi/";
const ZAGLAVLJA = {
  "X-Content-Type-Options": "nosniff",
  "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
  "Referrer-Policy": "strict-origin-when-cross-origin",
  "Cache-Control": "public, max-age=86400, stale-while-revalidate=604800",
  // pravila iz _headers ne važe za odgovore ovog Worker-a, pa zaštitu od uokviravanja dodajemo ovde
  "X-Frame-Options": "DENY",
  "Content-Security-Policy": "frame-ancestors 'none'",
};
// Tipovi koje pregledač izvršava. Ako takav fajl ikad dospe u R2, ne prikazuje se na adresi sajta nego se preuzima,
// u izolovanom okruženju (sandbox), da ne bi mogao da pokrene skriptu kao da je deo sajta.
const IZVRSNI = /^(text\/html|application\/xhtml|image\/svg|text\/xml|application\/xml|text\/javascript|application\/javascript)/i;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!url.pathname.startsWith(PREFIKS) || !["GET", "HEAD"].includes(request.method)) {
      return env.ASSETS.fetch(request);
    }
    let kljuc;
    try { kljuc = "ors-fajlovi/" + decodeURIComponent(url.pathname.slice(PREFIKS.length)); }
    catch { return new Response("Neispravna adresa", { status: 400 }); }
    if (kljuc.split("/").includes("..")) return new Response("Neispravna adresa", { status: 400 });

    const objekat = await env.FAJLOVI.get(kljuc, { range: request.headers, onlyIf: request.headers });
    if (!objekat) return env.ASSETS.fetch(request);

    const zaglavlja = new Headers(ZAGLAVLJA);
    objekat.writeHttpMetadata(zaglavlja);
    if (IZVRSNI.test(zaglavlja.get("Content-Type") || "")) {
      zaglavlja.set("Content-Disposition", "attachment");
      zaglavlja.set("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'; sandbox");
    }
    zaglavlja.set("ETag", objekat.httpEtag);
    zaglavlja.set("Accept-Ranges", "bytes");
    if (!("body" in objekat)) return new Response(null, { status: 304, headers: zaglavlja });  // onlyIf: nije menjan

    let status = 200;
    if (objekat.range && request.headers.has("Range")) {
      const { offset = 0, length = objekat.size - offset } = objekat.range;
      zaglavlja.set("Content-Range", `bytes ${offset}-${offset + length - 1}/${objekat.size}`);
      zaglavlja.set("Content-Length", String(length));
      status = 206;
    } else {
      zaglavlja.set("Content-Length", String(objekat.size));
    }
    return new Response(request.method === "HEAD" ? null : objekat.body, { status, headers: zaglavlja });
  },
};
