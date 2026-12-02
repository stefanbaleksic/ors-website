/* ORS asistent: DEMO režim (simulacija bez servera i bez veštačke inteligencije).
   Uključuje se sa data-server="demo". Pretražuje indeks sajta u pregledaču (demo-indeks.json)
   i kao "odgovor" prikazuje izvode iz najbližih tekstova, sa linkovima.
   Služi samo da se vidi izgled i tok razgovora dok pravi server ne proradi. */
(function () {
  "use strict";
  var CIR = { "а":"a","б":"b","в":"v","г":"g","д":"d","ђ":"dj","е":"e","ж":"z","з":"z","и":"i","ј":"j","к":"k","л":"l","љ":"lj","м":"m","н":"n","њ":"nj","о":"o","п":"p","р":"r","с":"s","т":"t","ћ":"c","у":"u","ф":"f","х":"h","ц":"c","ч":"c","џ":"dz","ш":"s" };
  var DIA = { "č":"c","ć":"c","š":"s","ž":"z","đ":"dj" };
  function fold(s) {
    return String(s || "").toLowerCase()
      .replace(/[Ѐ-ӿ]/g, function (c) { return CIR[c] || c; })
      .replace(/[čćšžđ]/g, function (c) { return DIA[c]; });
  }
  var STOP = {};
  ("i u na je se da za od do sa su ili a ali kao sto koji koja koje kod po pri o li ne ni to taj ta te ovo ova ovaj biti bi sam si smo ste " +
   "moze mogu treba kako gde kada koliko zasto ima imam imate mi me meni vi vas vam ja ti on ona oni nas nam " +
   "the a an of to in on for is are be can how what where when who do does i my me you your with and or")
    .split(" ").forEach(function (w) { STOP[w] = 1; });
  var NAST = ["ijama","ovima","evima","ama","ima","ega","emu","ome","oga","omu","ih","im","om","og","oj","em","eg","ia","ie","iu","a","e","i","o","u"];
  function osnova(r) {
    if (r.length > 4) for (var i = 0; i < NAST.length; i++) {
      var n = NAST[i];
      if (r.length - n.length >= 4 && r.slice(-n.length) === n) { r = r.slice(0, -n.length); break; }
    }
    return r.length > 7 ? r.slice(0, 7) : r;
  }
  function tokeni(s) {
    return fold(s).split(/[^a-z0-9]+/).filter(function (w) { return w.length > 1 && !STOP[w]; }).map(osnova);
  }

  // Engleske reči -> srpski pojmovi, da demo nešto nađe i na engleskoj verziji.
  var EN = { member: "clan clanstvo", membership: "clanstvo clanarina", fee: "clanarina", join: "uclanite clanstvo", contact: "kontakt", helper: "helper",
    arthritis: "artritis", rheumatoid: "reumatoidni", lupus: "lupus", fibromyalgia: "fibromijalgija", osteoporosis: "osteoporoza",
    medicine: "lekovi", medicines: "lekovi", drugs: "lekovi", biologic: "bioloski", event: "dogadjaji", events: "dogadjaji",
    donate: "donacije", donation: "donacije", symptoms: "simptomi", treatment: "lecenje", exercise: "vezbe", diagnosis: "dijagnoza" };

  var stanje = null;
  function ucitaj(adresa) {
    if (stanje) return stanje;
    stanje = fetch(adresa).then(function (r) { return r.json(); }).then(function (podaci) {
      var o = podaci.odlomci, tf = [], df = {}, duz = [], uk = 0;
      o.forEach(function (x) {
        var m = {}, n = tokeni(x.naslov + " " + (x.odeljak || "")), t = tokeni(x.tekst);
        n.forEach(function (k) { m[k] = (m[k] || 0) + 3; });
        t.forEach(function (k) { m[k] = (m[k] || 0) + 1; });
        tf.push(m); duz.push(n.length * 3 + t.length); uk += n.length * 3 + t.length;
        for (var k in m) df[k] = (df[k] || 0) + 1;
      });
      return { o: o, tf: tf, df: df, duz: duz, pros: uk / o.length };
    });
    return stanje;
  }
  // Česta pitanja -> stranica koja na njih odgovara (pomoć jednostavnoj pretrazi u demou).
  var TEME = [[/^(clan|uclan|clanar|clanst|clansk)/, "clanstvo.html"], [/^(donac|donir|uplat|podrz)/, "donacije.html"],
    [/^(kontak|telefo|mejl|email|adres|pozov)/, "kontakt.html"], [/^(helper|pomoc|podrsk|savetov)/, "podrska.html"],
    [/^(lek|terapi|biolos|metotr)/, "lekovi.html"], [/^(dogadj|radion|skup|predav)/, "dogadjaji.html"]];
  function trazi(ix, upit, n) {
    var q = tokeni(upit).filter(function (v, i, a) { return a.indexOf(v) === i; }), N = ix.o.length, rez = [];
    var bonus = {};
    q.forEach(function (t) { TEME.forEach(function (x) { if (x[0].test(t)) bonus[x[1]] = 1; }); });
    for (var i = 0; i < N; i++) {
      var s = 0;
      q.forEach(function (t) {
        var f = ix.tf[i][t]; if (!f) return;
        var idf = Math.log(1 + (N - ix.df[t] + 0.5) / (ix.df[t] + 0.5));
        s += idf * (f * 2.3) / (f + 1.3 * (0.3 + 0.7 * ix.duz[i] / ix.pros));
      });
      if (!s && bonus[ix.o[i].url]) s = 0.3;
      if (s > 0) rez.push([s * (/^vest-|#v\d/.test(ix.o[i].url) ? 1 : 1.8) * (bonus[ix.o[i].url] ? 3 : 1), i]);
    }
    rez.sort(function (a, b) { return b[0] - a[0]; });
    var vid = {}, out = [];
    for (var j = 0; j < rez.length && out.length < n; j++) {
      var x = ix.o[rez[j][1]], kljuc = x.url.split("#")[0] + "|" + x.naslov;
      if (vid[kljuc]) continue;
      vid[kljuc] = 1; out.push(x);
    }
    return out;
  }

  var LAT_CIR = [["dž","џ"],["Dž","Џ"],["lj","љ"],["Lj","Љ"],["nj","њ"],["Nj","Њ"],["a","а"],["b","б"],["v","в"],["g","г"],["d","д"],["đ","ђ"],["e","е"],["ž","ж"],["z","з"],["i","и"],["j","ј"],["k","к"],["l","л"],["m","м"],["n","н"],["o","о"],["p","п"],["r","р"],["s","с"],["t","т"],["ć","ћ"],["u","у"],["f","ф"],["h","х"],["c","ц"],["č","ч"],["š","ш"]];
  function uCir(s) {
    // ne diraj mejlove, linkove i reči sa latiničnim slovima koja ne postoje u srpskom (strani nazivi)
    return s.replace(/[A-Za-zČĆŠŽĐčćšžđ]+(?:[@.][\w.-]+)?/g, function (w) {
      if (/[@]|[qwxyQWXY]|^[A-Z]{2,}$/.test(w) || /\.\w/.test(w)) return w;
      var r = w;
      LAT_CIR.forEach(function (p) {
        r = r.split(p[0]).join(p[1]);
        var V = p[0].charAt(0).toUpperCase() + p[0].slice(1);
        if (V !== p[0]) r = r.split(V).join(p[1].toUpperCase());
      });
      return r;
    });
  }

  var HITNO_PSI = /samoubi|ubijem se|ubiti se|ne zelim (vise )?da zivim|oduzme\w* (sebi )?zivot|suicid|samopovre|kill myself|end my life|want to die/;
  var HITNO_MED = /bol u grudima|ne mogu da disem|gusim se|izgubi\w* svest|onesvest|mozdan\w* udar|\bslog\b|infarkt|predozir|chest pain|can'?t breathe|overdos|heart attack/;
  var PORUKE = {
    lat: { med: "**Ako je ovo hitno stanje, odmah pozovite Hitnu pomoć: 194.**", psi: "**Niste sami.** Ako ste u opasnosti, pozovite Hitnu pomoć **194**. Za razgovor: Centar Srce, besplatno, **0800 300 303**.",
      uvod: "**Simulacija:** ovo su izvodi sa sajta koji najviše odgovaraju pitanju. Pravi asistent će ih sažeti u kratak odgovor.",
      nema: "Na sajtu nisam našao tekst o tome. Pozovite helpera: **060 33 44 692** ili pišite na helper.bg@ors.rs." },
    cir: { med: "**Ако је ово хитно стање, одмах позовите Хитну помоћ: 194.**", psi: "**Нисте сами.** Ако сте у опасности, позовите Хитну помоћ **194**. За разговор: Центар Срце, бесплатно, **0800 300 303**.",
      uvod: "**Симулација:** ово су изводи са сајта који највише одговарају питању. Прави асистент ће их сажети у кратак одговор.",
      nema: "На сајту нисам нашао текст о томе. Позовите хелпера: **060 33 44 692** или пишите на helper.bg@ors.rs." },
    en: { med: "**If this is an emergency, call an ambulance now: 194 in Serbia.**", psi: "**You are not alone.** If you are in danger, call **194**. To talk to someone: Centar Srce, free, **0800 300 303**.",
      uvod: "**Simulation:** these are excerpts from the site (in Serbian) that best match your question. The real assistant will answer in English.",
      nema: "I couldn't find anything about this on the site. Please call the helper: **+381 60 33 44 692** or write to helper.bg@ors.rs." },
  };

  function izvod(tekst, upit, max) {
    var q = tokeni(upit);
    var recenice = tekst.replace(/^## .*$/gm, "").replace(/^\d{1,2}\. \S+ \d{4}\..*$/gm, "").replace(/\n+/g, " ").split(/(?<=[.!?])\s+/);
    var najbolja = 0, skor = -1;
    recenice.forEach(function (r, i) {
      var t = tokeni(r), s = 0;
      q.forEach(function (k) { if (t.indexOf(k) > -1) s++; });
      if (s > skor) { skor = s; najbolja = i; }
    });
    var out = recenice[najbolja] || "";
    for (var j = najbolja + 1; j < recenice.length && out.length + recenice[j].length < max; j++) out += " " + recenice[j];
    return out.length > max + 60 ? out.slice(0, max).replace(/\s\S*$/, "") + "…" : out;
  }

  function pauza(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  window.ORSAsistentDemo = {
    odgovori: function (pitanje, pismo, istorija, emit, adresaIndeksa) {
      var f = fold(pitanje), P = PORUKE[pismo] || PORUKE.lat;
      if (HITNO_PSI.test(f)) emit("hitno", { tekst: P.psi });
      else if (HITNO_MED.test(f)) emit("hitno", { tekst: P.med });
      var upit = pitanje;
      if (pismo === "en") upit += " " + f.split(/[^a-z]+/).map(function (w) { return EN[w] || ""; }).join(" ");
      if (pitanje.length < 30 && istorija.length) {
        var pre = istorija.filter(function (m) { return m.uloga === "korisnik"; }).slice(-1)[0];
        if (pre) upit += " " + pre.tekst;
      }
      return ucitaj(adresaIndeksa).then(function (ix) {
        var nadjeno = trazi(ix, upit, 3);
        var c = pismo === "cir" ? uCir : function (s) { return s; };
        var delovi = [], izvori = [];
        if (!nadjeno.length) delovi.push(P.nema);
        else {
          delovi.push(P.uvod);
          nadjeno.forEach(function (o, i) {
            delovi.push("- " + c(izvod(o.tekst, upit, 260)) + " [" + (i + 1) + "]");
            izvori.push({ n: i + 1, url: o.url, naslov: c(o.naslov), odeljak: c(o.odeljak || "") });
          });
        }
        // "kucanje" kao kod pravog asistenta
        var tekst = delovi.join("\n"), reci = tekst.split(/(\s+)/), i = 0;
        function korak() {
          if (i >= reci.length) { emit("kraj", { izvori: izvori }); return; }
          emit("tekst", { tekst: reci.slice(i, i + 4).join("") });
          i += 4;
          return pauza(25).then(korak);
        }
        return pauza(500).then(korak);
      });
    },
  };
})();
