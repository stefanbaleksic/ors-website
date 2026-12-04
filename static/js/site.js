/* ORS — skripte sajta (bez spoljnih biblioteka) */

/* Sinonimi i skraćenice za pretragu (sve malim slovima, bez kvačica).
   Reč levo se traži i kao bilo koja reč desno. Dodajte nove po potrebi. */
var ORS_SINONIMI = {
  'ra': ['reumatoidn'], 'reuma': ['reum'], 'reumatizam': ['reum'],
  'sle': ['lupus'], 'les': ['lupus'], 'vuk': ['lupus'],
  'as': ['spondil', 'behterev'], 'axspa': ['spondil'], 'spa': ['spondil'], 'behterev': ['spondil', 'behterev', 'bechterew'], 'bechterew': ['spondil', 'behterev'],
  'psa': ['psorijazn'], 'psorijaza': ['psorijaz'],
  'ssc': ['skleroz', 'sklerodermij'], 'sklerodermija': ['skleroz', 'sklerodermij'],
  'jia': ['juvenil'], 'jiar': ['juvenil'], 'ijar': ['juvenil'], 'deca': ['juvenil', 'dec', 'roditelj'], 'dete': ['juvenil', 'dec', 'roditelj'],
  'fm': ['fibromijalg'], 'fibro': ['fibromijalg'],
  'oa': ['osteoartroz', 'artroz'], 'artroza': ['artroz'], 'gonartroza': ['artroz'], 'koksartroza': ['artroz'],
  'kosti': ['osteoporoz', 'kost'],
  'bioloski': ['biolosk', 'abatacept', 'adalimumab', 'etanercept', 'infliksimab', 'tocilizumab', 'rituksimab', 'golimumab', 'certolizumab', 'sekukinumab', 'iksekizumab', 'ustekinumab', 'belimumab'],
  'bioloska': ['biolosk'], 'bioloske': ['biolosk'], 'biologija': ['biolosk'], 'biologic': ['biolosk'], 'bioslicni': ['bioslic'], 'biosimilar': ['bioslic'],
  'mtx': ['metotreksat'], 'metotrexat': ['metotreksat'], 'methotrexate': ['metotreksat'],
  'enbrel': ['etanercept'], 'humira': ['adalimumab'], 'remicade': ['infliksimab'], 'remsima': ['infliksimab'], 'inflectra': ['infliksimab'], 'mabthera': ['rituksimab'], 'rituxan': ['rituksimab'],
  'actemra': ['tocilizumab'], 'roactemra': ['tocilizumab'], 'orencia': ['abatacept'], 'simponi': ['golimumab'], 'cimzia': ['certolizumab'], 'cosentyx': ['sekukinumab'], 'taltz': ['iksekizumab'],
  'stelara': ['ustekinumab'], 'benlysta': ['belimumab'], 'xeljanz': ['tofacitinib'], 'olumiant': ['baricitinib'], 'rinvoq': ['upadacitinib'],
  'arava': ['leflunomid'], 'plaquenil': ['hidroksihlorohin'], 'plakvenil': ['hidroksihlorohin'], 'salazopyrin': ['sulfasalazin'],
  'jak': ['tofacitinib', 'baricitinib', 'upadacitinib', 'jak'],
  'rfzo': ['rfzo', 'osiguranj'], 'invaliditet': ['invalid'], 'tozo': ['tudj', 'nega'], 'banja': ['banj', 'rehabilit'],
  'helper': ['helper', 'podrsk'], 'clanarina': ['clanarin', 'clanstv'], 'uclanjenje': ['clanstv', 'uclan'], 'donacija': ['donacij', 'podrz'],
  't2t': ['t2t', 'ciljan'], 'das28': ['das', 'aktivnost bolesti']
};
function orsProsiri(r) { return ORS_SINONIMI[r] ? ORS_SINONIMI[r].concat(r.length > 3 ? [r] : []) : [r]; }

(function () {
  var html = document.documentElement;

  function procitaj(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function sacuvaj(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  /* --- Meni na telefonu --- */
  var dugme = document.querySelector('.meni-dugme');
  var meni = document.getElementById('glavni-meni');
  if (dugme && meni) {
    var zaglavlje = dugme.closest('header');
    var ostalo = function () { return Array.prototype.filter.call(document.body.children, function (el) { return el !== zaglavlje && el.tagName !== 'SCRIPT'; }); };
    var postaviMeni = function (otvoren) {
      if (otvoren && zaglavlje) html.style.setProperty('--visina-zaglavlja', Math.round(zaglavlje.getBoundingClientRect().bottom) + 'px');
      meni.classList.toggle('otvoren', otvoren);
      html.classList.toggle('meni-otvoren', otvoren);
      dugme.setAttribute('aria-expanded', otvoren ? 'true' : 'false');
      /* dok je meni preko cele stranice, ostatak stranice nije dostupan tastaturom ni čitaču */
      var preko = otvoren && getComputedStyle(meni).position === 'fixed';
      ostalo().forEach(function (el) { if (preko) el.setAttribute('inert', ''); else el.removeAttribute('inert'); });
    };
    dugme.addEventListener('click', function () { postaviMeni(!meni.classList.contains('otvoren')); });
    meni.addEventListener('click', function (e) {
      var a = e.target.closest('a');
      if (a && meni.classList.contains('otvoren')) postaviMeni(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && meni.classList.contains('otvoren')) { postaviMeni(false); dugme.focus(); }
    });
    window.addEventListener('resize', function () {
      if (meni.classList.contains('otvoren') && getComputedStyle(meni).position !== 'fixed') postaviMeni(false);
    });
  }

  /* --- Panel „Prikaz i pristupačnost“: opcije su klase na <html>, izbor se pamti u localStorage --- */
  var OPCIJE = {
    disleksija: ['disleksija', 'ors-disleksija'], kontrast: ['visok-kontrast', 'ors-kontrast'],
    razmak: ['razmak', 'ors-razmak'], levo: ['levo', 'ors-levo'], linkovi: ['istaknuti-linkovi', 'ors-linkovi'],
    mirno: ['mirno', 'ors-mirno'], kursor: ['veliki-kursor', 'ors-kursor'],
    lenjir: ['lenjir-ukljucen', 'ors-lenjir'], slike: ['bez-slika', 'ors-slike'], citanje: ['rezim-citanja', 'ors-citanje']
  };
  var prozorP = document.getElementById('prikaz-prozor'), lenjirEl = null;
  function dugmeOpcije(ime) { return prozorP ? prozorP.querySelector('[data-opcija="' + ime + '"]') : null; }
  function oznaciDugme(ime, da) { var b = dugmeOpcije(ime); if (b) b.setAttribute('aria-pressed', da ? 'true' : 'false'); }
  function postaviOpciju(ime, da, pamti) {
    html.classList.toggle(OPCIJE[ime][0], da); oznaciDugme(ime, da);
    if (pamti) sacuvaj(OPCIJE[ime][1], da ? '1' : '0');
    if (ime === 'lenjir') lenjir(da);
    if (ime === 'mirno' && pamti) html.classList.toggle('pokreti', !da);
    if (ime === 'citanje') document.querySelectorAll('[data-citanje-dugme]').forEach(function (b) { b.setAttribute('aria-pressed', da ? 'true' : 'false'); });
  }
  /* Režim čitanja: dugme pored „Čitaj naglas“ i dugme za izlaz u gornjoj traci */
  document.querySelectorAll('[data-citanje-dugme]').forEach(function (b) {
    b.hidden = false;
    b.setAttribute('aria-pressed', html.classList.contains('rezim-citanja') ? 'true' : 'false');
    b.addEventListener('click', function () { postaviOpciju('citanje', !html.classList.contains('rezim-citanja'), true); });
  });
  document.querySelectorAll('[data-citanje-izlaz]').forEach(function (b) {
    b.addEventListener('click', function () {
      postaviOpciju('citanje', false, true);
      var g = document.getElementById('sadrzaj'); if (g) { g.setAttribute('tabindex', '-1'); g.focus(); }
    });
  });
  /* Režimi vida: jedan filter boja za celu stranicu */
  var VIDOVI = ['sivo', 'prigusene', 'tople', 'jace', 'crveno-zelena', 'plavo-zuta'];
  function postaviVid(v, pamti) {
    if (VIDOVI.indexOf(v) < 0) v = '';
    VIDOVI.forEach(function (x) { html.classList.toggle('vid-' + x, x === v); });
    if (prozorP) prozorP.querySelectorAll('[data-vid]').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-vid') === v ? 'true' : 'false'); });
    if (pamti) { if (v) sacuvaj('ors-vid', v); else try { localStorage.removeItem('ors-vid'); } catch (x) {} }
  }
  postaviVid(procitaj('ors-vid') || '', false);
  /* Prijava problema: mejl sa adresom stranice */
  document.querySelectorAll('[data-prijava]').forEach(function (a) {
    var en = html.lang === 'en', cir = html.lang === 'sr-Cyrl';
    var tema = en ? 'Accessibility problem on the ORS website' : cir ? 'Проблем са приступачношћу сајта' : 'Problem sa pristupačnošću sajta';
    var telo = (en ? 'Page: ' : cir ? 'Страница: ' : 'Stranica: ') + location.href + '\n\n' + (en ? 'What I cannot read or use:' : cir ? 'Шта не могу да прочитам или користим:' : 'Šta ne mogu da pročitam ili koristim:') + '\n';
    a.href = 'mailto:udruzenje@ors.rs?subject=' + encodeURIComponent(tema) + '&body=' + encodeURIComponent(telo);
  });
  /* sistemsko „smanji pokrete“ važi dok posetilac sam ne izabere */
  var mqPokret = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  Object.keys(OPCIJE).forEach(function (ime) {
    var v = procitaj(OPCIJE[ime][1]);
    postaviOpciju(ime, v === '1' || (ime === 'mirno' && v === null && !!(mqPokret && mqPokret.matches)), false);
  });
  /* „Smanji pokrete“ isključen ručno: klasa pokreti poništava i sistemsko podešavanje (vidi @media reduce u CSS-u) */
  html.classList.toggle('pokreti', procitaj('ors-mirno') === '0');

  /* Veličina teksta u tri koraka (stari ključ ors-veci-tekst = korak 1) */
  function postaviVelicinu(n, pamti) {
    html.classList.toggle('veci-tekst', n === 1); html.classList.toggle('najveci-tekst', n === 2);
    if (prozorP) prozorP.querySelectorAll('[data-velicina]').forEach(function (b) { b.setAttribute('aria-pressed', +b.getAttribute('data-velicina') === n ? 'true' : 'false'); });
    if (pamti) sacuvaj('ors-velicina', String(n));
  }
  var vel = procitaj('ors-velicina');
  if (vel === null && procitaj('ors-veci-tekst') === '1') vel = '1';
  postaviVelicinu(vel === '1' ? 1 : vel === '2' ? 2 : 0, false);

  /* Tamni režim: prati sistem dok posetilac ne izabere sam */
  var mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  function postaviTemu(tamna) {
    if (tamna) html.setAttribute('data-tema', 'tamna'); else html.removeAttribute('data-tema');
    oznaciDugme('tema', tamna);
    var tc = document.querySelector('meta[name="theme-color"]');
    if (tc) tc.setAttribute('content', tamna ? '#0D0A10' : '#B8188A');
  }
  var izabrana = procitaj('ors-tema');
  postaviTemu(izabrana ? izabrana === 'tamna' : !!(mq && mq.matches));
  if (mq && mq.addEventListener) mq.addEventListener('change', function (e) { if (!procitaj('ors-tema')) postaviTemu(e.matches); });

  /* Lenjir za čitanje: traka prati miš, prst ili fokus tastature */
  function pomeriTraku(y) { if (lenjirEl) lenjirEl.style.transform = 'translateY(' + Math.round(y - lenjirEl.offsetHeight / 2) + 'px)'; }
  function naPokret(e) { pomeriTraku(e.clientY); }
  function naFokus(e) { var r = e.target.getBoundingClientRect && e.target.getBoundingClientRect(); if (r && !(prozorP && prozorP.contains(e.target))) pomeriTraku(r.top + Math.min(r.height, 60) / 2); }
  function lenjir(da) {
    if (da && !lenjirEl) {
      lenjirEl = document.createElement('div'); lenjirEl.className = 'lenjir'; lenjirEl.setAttribute('aria-hidden', 'true');
      document.body.appendChild(lenjirEl); pomeriTraku(window.innerHeight / 3);
      document.addEventListener('pointermove', naPokret, { passive: true });
      document.addEventListener('pointerdown', naPokret, { passive: true });
      document.addEventListener('focusin', naFokus);
    } else if (!da && lenjirEl) {
      lenjirEl.remove(); lenjirEl = null;
      document.removeEventListener('pointermove', naPokret); document.removeEventListener('pointerdown', naPokret); document.removeEventListener('focusin', naFokus);
    }
  }

  /* Brzi izbor (profili): dugme je „pritisnuto“ kad su sve njegove opcije uključene */
  var PROFILI = {
    vid: { velicina: 2, opcije: ['kontrast', 'linkovi', 'kursor'] },
    disleksija: { opcije: ['disleksija', 'razmak', 'levo', 'lenjir'] },
    migrena: { opcije: ['mirno', 'slike'], vid: 'prigusene' }
  };
  function trenutnaVelicina() { return html.classList.contains('najveci-tekst') ? 2 : html.classList.contains('veci-tekst') ? 1 : 0; }
  function profilUkljucen(ime) {
    var p = PROFILI[ime];
    if (p.velicina && trenutnaVelicina() !== p.velicina) return false;
    if (p.vid && !html.classList.contains('vid-' + p.vid)) return false;
    return p.opcije.every(function (o) { return html.classList.contains(OPCIJE[o][0]); });
  }
  function osveziProfile() {
    if (prozorP) prozorP.querySelectorAll('[data-profil]').forEach(function (b) { b.setAttribute('aria-pressed', profilUkljucen(b.getAttribute('data-profil')) ? 'true' : 'false'); });
  }
  function postaviProfil(ime, da) {
    var p = PROFILI[ime];
    p.opcije.forEach(function (o) { postaviOpciju(o, da, true); });
    if (p.velicina) postaviVelicinu(da ? p.velicina : 0, true);
    if (p.vid) postaviVid(da ? p.vid : '', true);
  }
  osveziProfile();

  /* Prozor: <dialog> sa showModal() drži fokus unutra, Esc zatvara, fokus se vraća na dugme */
  /* Dugme Prikaz postoji u gornjoj traci i u futeru; fokus se vraća na ono koje je otvorilo prozor */
  var svaDugmeP = document.querySelectorAll('.prikaz-dugme'), dugmeP = svaDugmeP[0];
  if (prozorP && dugmeP && prozorP.showModal) {
    var statusP = prozorP.querySelector('.pr-status'), porukaP = prozorP.querySelector('.pr-poruka');
    svaDugmeP.forEach(function (d) {
      d.addEventListener('click', function () {
        dugmeP = d; prozorP.showModal(); d.setAttribute('aria-expanded', 'true');
        var prvi = prozorP.querySelector('.pr-segment [aria-pressed="true"]'); if (prvi) prvi.focus();
      });
    });
    prozorP.addEventListener('close', function () { dugmeP.setAttribute('aria-expanded', 'false'); if (statusP) statusP.textContent = ''; dugmeP.focus(); });
    prozorP.addEventListener('click', function (e) {
      if (e.target === prozorP) { prozorP.close(); return; }
      var b = e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-profil')) {
        var da = b.getAttribute('aria-pressed') !== 'true'; postaviProfil(b.getAttribute('data-profil'), da);
        var pp = prozorP.querySelector('.pr-poruka-profil');
        javi(da ? b.getAttribute('data-label') : (pp ? pp.textContent : ''));
      }
      else if (b.hasAttribute('data-zatvori')) prozorP.close();
      else if (b.hasAttribute('data-velicina')) postaviVelicinu(+b.getAttribute('data-velicina'), true);
      else if (b.hasAttribute('data-vid')) postaviVid(b.getAttribute('data-vid'), true);
      else if (b.getAttribute('data-opcija') === 'tema') { var t = html.getAttribute('data-tema') !== 'tamna'; postaviTemu(t); sacuvaj('ors-tema', t ? 'tamna' : 'svetla'); }
      else if (b.hasAttribute('data-opcija')) { var ime = b.getAttribute('data-opcija'); postaviOpciju(ime, b.getAttribute('aria-pressed') !== 'true', true); }
      else if (b.classList.contains('pr-vrati')) {
        Object.keys(OPCIJE).forEach(function (ime) { postaviOpciju(ime, false, false); try { localStorage.removeItem(OPCIJE[ime][1]); } catch (x) {} });
        html.classList.remove('pokreti');
        if (mqPokret && mqPokret.matches) { html.classList.add('mirno'); oznaciDugme('mirno', true); }
        try { localStorage.removeItem('ors-velicina'); localStorage.removeItem('ors-veci-tekst'); localStorage.removeItem('ors-tema'); } catch (x) {}
        postaviVelicinu(0, false); postaviTemu(!!(mq && mq.matches)); postaviVid('', true);
        if (porukaP) javi(porukaP.textContent);
      }
      osveziProfile();
    });
    function javi(t) { if (!statusP || !t) return; statusP.textContent = ''; setTimeout(function () { statusP.textContent = t; }, 50); }
  } else svaDugmeP.forEach(function (d) { d.hidden = true; });

  /* --- Zapamti izabrano pismo --- */
  document.querySelectorAll('.pismo a, .jezik a').forEach(function (a) {
    a.addEventListener('click', function () { sacuvaj('ors-pismo', a.getAttribute('data-pismo')); });
  });

  /* --- Kopiranje broja računa --- */
  document.querySelectorAll('[data-kopiraj]').forEach(function (b) {
    b.addEventListener('click', function () {
      var t = b.getAttribute('data-kopiraj');
      var orig = b.textContent;
      function gotovo() { b.textContent = b.getAttribute('data-gotovo') || '✓'; setTimeout(function () { b.textContent = orig; }, 2000); }
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(gotovo, function () {});
    });
  });


  /* --- Pretraga arhive i dokumenata (radi i na ćirilici i bez kvačica) --- */
  var CIR = 'абвгдђежзијклљмнњопрстћуфхцчџш', LAT = ['a','b','v','g','d','dj','e','z','z','i','j','k','l','lj','m','n','nj','o','p','r','s','t','c','u','f','h','c','c','dz','s'];
  function normalizuj(t) {
    t = (t || '').toLowerCase();
    var o = '';
    for (var i = 0; i < t.length; i++) { var k = CIR.indexOf(t[i]); o += k >= 0 ? LAT[k] : t[i]; }
    return o.replace(/[čć]/g, 'c').replace(/[šs]/g, 's').replace(/ž/g, 'z').replace(/đ/g, 'dj').replace(/dž/g, 'dz').replace(/\s+/g, ' ');
  }
  document.querySelectorAll('[data-pretraga]').forEach(function (polje) {
    var fajlovi = polje.getAttribute('data-pretraga') === 'fajlovi';
    var okvir = polje.closest('.pretraga');
    var nema = okvir && okvir.querySelector('.pretraga-nema');
    var rez = okvir && okvir.querySelector('.pretraga-rezultat');
    var fTema = okvir && okvir.querySelector('[data-filter-tema]');
    var fGod = okvir && okvir.querySelector('[data-filter-godina]');
    var koren = polje.closest('main') || document;
    var stavke = Array.prototype.slice.call(koren.querySelectorAll(fajlovi ? '.fajlovi-svi > li, .fajlovi-kartice > li' : '.arhiva-lista > li'));
    var tekst = stavke.map(function (li) { return normalizuj(li.textContent); });
    /* Arhiva: traži i u celom tekstu vesti (indeks se učitava pri prvom kucanju) */
    var punTekst = null;
    if (!fajlovi && polje.hasAttribute('data-indeks-tekst')) {
      polje.addEventListener('focus', function () {
        if (punTekst) return; punTekst = [];
        fetch(polje.getAttribute('data-indeks-tekst')).then(function (r) { return r.json(); }).then(function (t) {
          punTekst = stavke.map(function (li) {
            var a = li.querySelector('a[href]'); if (!a) return '';
            var u = a.getAttribute('href').split('#')[0].split('/').pop();
            return ' ' + (t[u] || '') + ' ';
          });
          if (polje.value) primeni();
        }).catch(function () {});
      }, { once: true });
    }
    var godine = Array.prototype.slice.call(koren.querySelectorAll('details.arhiva-godina'));
    var listaLi = fajlovi ? '.fajlovi-svi > li:not([hidden]), .fajlovi-kartice > li:not([hidden])' : '.arhiva-lista > li:not([hidden])';
    var tajmer;
    function primeni() {
      var reci = normalizuj(polje.value).trim().split(' ').filter(Boolean);
      var tema = fTema ? fTema.value : '', god = fGod ? fGod.value : '';
      var aktivno = reci.length > 0 || tema || god;
      var vidljivo = 0;
      koren.querySelectorAll('.arhiva-lista').forEach(function (ul) { ul.classList.toggle('filtrirano', !!aktivno); });
      stavke.forEach(function (li, i) {
        var ok = reci.every(function (r) { return orsProsiri(r).some(function (a) { return tekst[i].indexOf(a) >= 0 || (punTekst && punTekst[i] && punTekst[i].indexOf(' ' + a) >= 0); }); });
        if (ok && tema) ok = (' ' + (li.getAttribute('data-teme') || '') + ' ').indexOf(' ' + tema + ' ') >= 0;
        if (ok && god) ok = li.getAttribute('data-god') === god;
        li.hidden = !ok; if (ok) vidljivo++;
      });
      godine.forEach(function (d) {
        var ima = !!d.querySelector(listaLi);
        d.hidden = !ima;
        if (aktivno) d.open = ima; else d.open = d.hasAttribute('data-otvoreno');
      });
      if (nema) nema.hidden = vidljivo > 0;
      if (rez) { rez.hidden = !aktivno || vidljivo === 0; rez.textContent = (document.documentElement.lang === 'en' ? 'Found: ' : (document.documentElement.lang === 'sr-Cyrl' ? 'Пронађено: ' : 'Pronađeno: ')) + vidljivo; }
    }
    polje.addEventListener('input', function () { clearTimeout(tajmer); tajmer = setTimeout(primeni, 120); });
    if (fTema) fTema.addEventListener('change', primeni);
    if (fGod) fGod.addEventListener('change', primeni);
  });

  /* --- Duge liste kartica: prvih 9, ostalo na dugme --- */
  document.querySelectorAll('.arhiva-lista').forEach(function (ul) {
    var li = ul.querySelectorAll(':scope > li');
    if (li.length <= 12) return;
    ul.classList.add('skraceno');
    var en = document.documentElement.lang === 'en', cir = document.documentElement.lang === 'sr-Cyrl';
    var d = document.createElement('button'); d.type = 'button'; d.className = 'dugme dugme-obrub prikazi-jos';
    d.textContent = (en ? 'Show all ' : cir ? 'Прикажи свих ' : 'Prikaži svih ') + li.length;
    d.addEventListener('click', function () { ul.classList.remove('skraceno'); d.remove(); });
    ul.after(d);
  });

  /* --- Otvori karticu ili godinu na koju vodi link (#v123, #g2020) --- */
  function otvoriCilj() {
    var id = location.hash.slice(1); if (!id) return;
    var el = document.getElementById(id); if (!el) return;
    var d = el.matches('details') ? el : el.querySelector('details.vk-ceo');
    if (d) d.open = true;
    var g = el.closest('details.arhiva-godina'); if (g) g.open = true;
    for (var p = el.parentElement; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true;
    var ul = el.closest('.arhiva-lista'); if (ul && ul.classList.contains('skraceno')) { ul.classList.remove('skraceno'); var b = ul.nextElementSibling; if (b && b.classList.contains('prikazi-jos')) b.remove(); }
    el.scrollIntoView();
  }
  otvoriCilj(); window.addEventListener('hashchange', otvoriCilj);

  /* --- Dugi vodiči: dugme koje otvara ili zatvara sve harmonike „Pročitajte ceo tekst“ --- */
  document.querySelectorAll('.otvori-sve').forEach(function (b) {
    var sve = Array.prototype.slice.call(document.querySelectorAll('details.vise')); if (!sve.length) return;
    var en = document.documentElement.lang === 'en', cir = document.documentElement.lang === 'sr-Cyrl';
    var t = en ? ['Open all sections of the text', 'Close all sections'] : cir ? ['Отворите све делове текста', 'Затворите све делове'] : ['Otvorite sve delove teksta', 'Zatvorite sve delove'];
    function oznaka() { var otv = sve.every(function (d) { return d.open; }); b.textContent = t[otv ? 1 : 0]; }
    b.hidden = false; oznaka();
    b.addEventListener('click', function () { var otv = !sve.every(function (d) { return d.open; }); sve.forEach(function (d) { d.open = otv; }); oznaka(); });
    sve.forEach(function (d) { d.addEventListener('toggle', oznaka); });
  });

  /* --- Saglasnost za kolačiće (opt-in). Google Analytics se učitava tek kad posetilac uključi analitiku.
     Consent Mode v2: podrazumevano je sve „denied“. Izbor se čuva 12 meseci pod ključem ors-saglasnost. --- */
  var traka = document.getElementById('kolacici');
  var skripta = document.querySelector('script[data-ga]');
  var GA = skripta ? skripta.getAttribute('data-ga') : '';
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied', wait_for_update: 500 });
  var gaUcitan = false;
  function obrisiGa() {
    document.cookie.split(';').forEach(function (c) {
      var ime = c.split('=')[0].trim();
      if (!/^_ga|^_gid|^_gcl/.test(ime)) return;
      var d = location.hostname.split('.');
      for (var i = 0; i < d.length; i++) {
        var dom = d.slice(i).join('.');
        document.cookie = ime + '=; Max-Age=0; path=/; domain=' + dom;
        document.cookie = ime + '=; Max-Age=0; path=/; domain=.' + dom;
      }
      document.cookie = ime + '=; Max-Age=0; path=/';
    });
  }
  function primeni(iz) {
    var da = function (x) { return x ? 'granted' : 'denied'; };
    gtag('consent', 'update', { analytics_storage: da(iz.a), ad_storage: da(iz.m), ad_user_data: da(iz.m), ad_personalization: da(iz.m) });
    if (iz.a && GA && !gaUcitan) {
      gaUcitan = true;
      var sc = document.createElement('script'); sc.async = true;
      sc.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(GA);
      document.head.appendChild(sc);
      gtag('js', new Date()); gtag('config', GA, { anonymize_ip: true });
    }
    if (!iz.a) obrisiGa();
  }
  function izbor() {
    try {
      var iz = JSON.parse(procitaj('ors-saglasnost') || 'null');
      if (!iz || iz.v !== 1 || !iz.d || Date.now() - iz.d > 365 * 864e5) return null;
      return iz;
    } catch (e) { return null; }
  }
  /* stari izbor sa ranije verzije sajta */
  try { localStorage.removeItem('ors-kolacici'); localStorage.removeItem('ors-kolacici-datum'); } catch (e) {}
  var sad = izbor();
  if (sad) primeni(sad); else obrisiGa();
  if (traka) {
    var forma = document.getElementById('kol-podesavanja');
    var podesi = traka.querySelector('[data-kol="podesi"]');
    var sacuvajDugme = traka.querySelector('[data-kol="sacuvaj"]');
    var prethodni = null;
    function polje(n) { return forma ? forma.querySelector('input[name="' + n + '"]') : null; }
    function visina() { document.documentElement.style.setProperty('--kolacici-h', (traka.offsetHeight + 24) + 'px'); }
    function prikazi(sapodesavanjima) {
      var iz = izbor() || { a: false, m: false };
      if (polje('analitika')) polje('analitika').checked = !!iz.a;
      if (polje('marketing')) polje('marketing').checked = !!iz.m;
      otvoriPodesavanja(!!sapodesavanjima);
      traka.hidden = false; visina();
    }
    function otvoriPodesavanja(da) {
      if (!forma) return;
      forma.hidden = !da; podesi.setAttribute('aria-expanded', da ? 'true' : 'false');
      sacuvajDugme.hidden = !da; visina();
    }
    function zapamti(a, m) {
      var iz = { a: !!a, m: !!m, v: 1, d: Date.now() };
      sacuvaj('ors-saglasnost', JSON.stringify(iz));
      primeni(iz);
      traka.hidden = true;
      document.documentElement.style.removeProperty('--kolacici-h');
      if (prethodni && document.contains(prethodni)) prethodni.focus();
      prethodni = null;
    }
    traka.addEventListener('click', function (e) {
      var b = e.target.closest('[data-kol]'); if (!b) return;
      var k = b.getAttribute('data-kol');
      if (k === 'sve') zapamti(true, true);
      else if (k === 'nista') zapamti(false, false);
      else if (k === 'podesi') { otvoriPodesavanja(forma.hidden); if (!forma.hidden && polje('analitika')) polje('analitika').focus(); }
      else if (k === 'sacuvaj') zapamti(polje('analitika') && polje('analitika').checked, polje('marketing') && polje('marketing').checked);
    });
    if (forma) forma.addEventListener('submit', function (e) { e.preventDefault(); });
    document.querySelectorAll('[data-kol="otvori"]').forEach(function (b) {
      b.addEventListener('click', function () {
        prethodni = b; prikazi(true);
        var h = traka.querySelector('h2'); h.setAttribute('tabindex', '-1'); h.focus();
      });
    });
    if (!sad) prikazi(false);
    window.addEventListener('resize', function () { if (!traka.hidden) visina(); });
  }
})();

// YouTube: plejer se učitava tek na klik (u pregledu prototipa link vodi na YouTube)
(function () {
  if (document.documentElement.hasAttribute('data-yt-spolja')) return;
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.yt-fasada');
    if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    var f = document.createElement('iframe');
    var jez = (document.documentElement.lang || 'sr').slice(0, 2);
    f.src = 'https://www.youtube-nocookie.com/embed/' + a.getAttribute('data-yt') + '?autoplay=1&cc_load_policy=1&cc_lang_pref=' + jez + '&hl=' + jez;
    f.title = 'YouTube video';
    f.allow = 'accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen';
    f.allowFullscreen = true;
    f.referrerPolicy = 'strict-origin-when-cross-origin';
    a.replaceWith(f);
    f.focus();
  });
})();

/* --- Podmeniji u glavnom meniju (dugme sa strelicom, Esc zatvara) --- */
(function () {
  var stavke = document.querySelectorAll('.glavni-meni .ima-pod');
  function zatvoriSve(osim) {
    stavke.forEach(function (li) { if (li !== osim) { li.classList.remove('otvoren'); var b = li.querySelector('.pod-dugme'); if (b) b.setAttribute('aria-expanded', 'false'); } });
  }
  stavke.forEach(function (li) {
    var b = li.querySelector('.pod-dugme');
    b.addEventListener('click', function () {
      var otvori = b.getAttribute('aria-expanded') !== 'true';
      zatvoriSve(li); li.classList.remove('zatvoren-esc');
      li.classList.toggle('otvoren', otvori); b.setAttribute('aria-expanded', otvori ? 'true' : 'false');
    });
    li.addEventListener('mouseleave', function () { li.classList.remove('zatvoren-esc'); });
    li.addEventListener('keydown', function (e) {
      /* Primer ActionMenu: strelice gore/dole, Home i End kroz stavke podmenija */
      var linkovi = Array.prototype.slice.call(li.querySelectorAll('.podmeni a'));
      var i = linkovi.indexOf(document.activeElement);
      var pomeri = function (j) { if (!li.classList.contains('otvoren')) { zatvoriSve(li); li.classList.add('otvoren'); b.setAttribute('aria-expanded', 'true'); } linkovi[(j + linkovi.length) % linkovi.length].focus(); e.preventDefault(); };
      if (e.key === 'ArrowDown' && (e.target === b || i >= 0)) pomeri(i + 1);
      else if (e.key === 'ArrowUp' && (e.target === b || i >= 0)) pomeri(i >= 0 ? i - 1 : -1);
      else if (e.key === 'Home' && i >= 0) pomeri(0);
      else if (e.key === 'End' && i >= 0) pomeri(-1);
      if (e.key === 'Escape') { li.classList.remove('otvoren'); li.classList.add('zatvoren-esc'); b.setAttribute('aria-expanded', 'false'); b.focus(); e.stopPropagation(); }
    });
    li.addEventListener('focusout', function (e) {
      if (!li.contains(e.relatedTarget) && window.matchMedia('(min-width: 1280px)').matches) { li.classList.remove('otvoren'); b.setAttribute('aria-expanded', 'false'); }
    });
  });
  document.addEventListener('click', function (e) { if (!e.target.closest('.ima-pod') && window.matchMedia('(min-width: 1280px)').matches) zatvoriSve(null); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { document.querySelectorAll('.ima-pod:hover').forEach(function (li) { li.classList.add('zatvoren-esc'); }); } });
})();

/* --- Pretraga sajta: početna, zaglavlje i stranica Pretraga (indeks se učitava tek kad zatreba) --- */
var orsPretraga = (function () {
  var lang = document.documentElement.lang, en = lang === 'en', cir = lang === 'sr-Cyrl';
  var CIR = 'абвгдђежзијклљмнњопрстћуфхцчџш', LAT = ['a','b','v','g','d','dj','e','z','z','i','j','k','l','lj','m','n','nj','o','p','r','s','t','c','u','f','h','c','c','dz','s'];
  function norm(t) {
    t = (t || '').toLowerCase(); var o = '';
    for (var i = 0; i < t.length; i++) { var k = CIR.indexOf(t[i]); o += k >= 0 ? LAT[k] : t[i]; }
    return o.replace(/dž/g, 'dz').replace(/[čć]/g, 'c').replace(/š/g, 's').replace(/ž/g, 'z').replace(/đ/g, 'dj');
  }
  var indeks = null, cekam = null, posleTeksta = [];
  function ucitaj(url) {
    if (cekam) return cekam;
    cekam = fetch(url).then(function (r) { return r.json(); }).then(function (d) {
      indeks = d.map(function (x) { return { u: x.u, t: x.t, d: x.d, nt: norm(x.t), nd: norm(x.d + ' ' + (x.k || '')), nb: '' }; });
      return indeks;
    });
    return cekam;
  }
  /* Pun tekst stranica (oko 400 KB) stiže tek kad neko zaista pretražuje, ne već pri fokusu na polje */
  var tekstCekam = null;
  function ucitajTekst(url) {
    if (tekstCekam) return;
    tekstCekam = ucitaj(url).then(function () {
      return fetch(url.replace('pretraga.json', 'pretraga-tekst.json')).then(function (r) { return r.json(); }).then(function (t) {
        indeks.forEach(function (x) { x.nb = ' ' + (t[x.u] || '') + ' '; }); posleTeksta.forEach(function (f) { f(); });
      });
    }).catch(function () {});
  }
  function nadji(upit) {
    var reci = norm(upit).trim().split(/\s+/).filter(function (r) { return r.length > 1; });
    if (!reci.length) return null;
    return indeks.map(function (x) {
      var s = 0, hit = 0;
      for (var i = 0; i < reci.length; i++) { var alt = orsProsiri(reci[i]); if (alt.some(function (a) { return x.nt.indexOf(a) >= 0; })) { s += 3; hit++; } else if (alt.some(function (a) { return x.nd.indexOf(a) >= 0; })) { s += 1; hit++; } else if (alt.some(function (a) { return x.nb.indexOf(' ' + a) >= 0; })) { s += 0.5; hit++; } }
      if (hit < reci.length) return null;
      if (/^(bolest-|lek-|nova-|podrska|clanstvo|lekovi|materijali|bolesti|kontakt|donacije)/.test(x.u)) s += 6;
      return { x: x, s: s };
    }).filter(Boolean).sort(function (a, b) { return b.s - a.s; });
  }
  /* polje: input sa data-indeks; lista: <ul>; status: aria-live; max: broj prikazanih rezultata; svi: link "Svi rezultati" (opciono) */
  return function (polje, lista, status, max, svi, opcije) {
    if (!polje) return;
    var url = polje.getAttribute('data-indeks'), koren = url.replace(/pretraga\.json$/, '');
    function trazi(fokus) {
      lista.innerHTML = '';
      if (!norm(polje.value).trim().split(/\s+/).some(function (r) { return r.length > 1; })) { status.textContent = ''; lista.hidden = true; if (svi) svi.hidden = true; if (opcije) opcije(0); return; }
      ucitajTekst(url);
      ucitaj(url).then(function () {
        var rez = nadji(polje.value) || [];
        rez.slice(0, max).forEach(function (r, i) {
          var li = document.createElement('li'), a = document.createElement('a'), b = document.createElement('strong'), sp = document.createElement('span');
          a.href = koren + r.x.u; b.textContent = r.x.t; sp.textContent = r.x.d; a.appendChild(b); a.appendChild(sp); li.appendChild(a); lista.appendChild(li);
          if (opcije) { li.setAttribute('role', 'option'); li.id = lista.id + '-' + i; li.setAttribute('aria-selected', 'false'); a.tabIndex = -1; }
        });
        lista.hidden = rez.length === 0;
        if (opcije) opcije(rez.length);
        if (svi) { svi.hidden = rez.length <= max; svi.href = svi.getAttribute('data-osnova') + '?q=' + encodeURIComponent(polje.value.trim()); }
        status.textContent = rez.length ? (en ? 'Results: ' : cir ? 'Резултати: ' : 'Rezultati: ') + Math.min(rez.length, max) + (rez.length > max ? (en ? ' of ' : cir ? ' од ' : ' od ') + rez.length : '')
          : (en ? 'Nothing found. Try another word or call a helper.' : cir ? 'Нема резултата. Покушајте другу реч или позовите хелпера.' : 'Nema rezultata. Pokušajte drugu reč ili pozovite helpera.');
        if (fokus === true) { var a = lista.querySelector('a'); if (a) a.focus(); }
      });
    }
    posleTeksta.push(function () { if (polje.value) trazi(); });
    polje.addEventListener('focus', function () { ucitaj(url); });
    var tajmer;
    polje.addEventListener('input', function () { clearTimeout(tajmer); tajmer = setTimeout(trazi, 150); });
    polje.addEventListener('keydown', function (e) { if (e.key === 'Escape' && polje.value && !polje.closest('dialog')) { e.stopPropagation(); polje.value = ''; trazi(); } });
    return trazi;
  };
})();

/* Početna: Enter vodi na prvi rezultat */
(function () {
  var polje = document.getElementById('pocetna-trazi'); if (!polje) return;
  var trazi = orsPretraga(polje, document.getElementById('pocetna-rezultati'), document.getElementById('pocetna-status'), 8);
  polje.form.addEventListener('submit', function (e) { e.preventDefault(); trazi(true); });
})();

/* Stranica Pretraga: čita ?q= iz adrese, prikazuje do 40 rezultata */
(function () {
  var polje = document.getElementById('strana-trazi'); if (!polje) return;
  var trazi = orsPretraga(polje, document.getElementById('strana-rezultati'), document.getElementById('strana-status'), 40);
  var q = new URLSearchParams(location.search).get('q');
  if (q) { polje.value = q; trazi(); } else polje.focus();
  polje.form.addEventListener('submit', function (e) {
    e.preventDefault(); trazi(true);
    try { history.replaceState(null, '', '?q=' + encodeURIComponent(polje.value.trim())); } catch (x) {}
  });
})();

/* Zaglavlje: dugme Pretraga otvara prozor na sredini ekrana (Ctrl/Cmd+K). Bez JS-a vodi na stranicu Pretraga. */
(function () {
  var dugme = document.querySelector('.trazi-dugme'), prozor = document.getElementById('zaglavlje-pretraga');
  if (!dugme || !prozor || !prozor.showModal) return;
  var polje = document.getElementById('zaglavlje-trazi'), lista = document.getElementById('zaglavlje-rezultati'), aktivna = -1, izvor = null;
  function opcije() { return lista.querySelectorAll('[role="option"]'); }
  function oznaci(i) {
    var o = opcije(); aktivna = i;
    o.forEach(function (li, k) { li.setAttribute('aria-selected', k === i ? 'true' : 'false'); });
    if (i >= 0 && o[i]) { polje.setAttribute('aria-activedescendant', o[i].id); o[i].scrollIntoView({ block: 'nearest' }); }
    else polje.removeAttribute('aria-activedescendant');
  }
  orsPretraga(polje, lista, document.getElementById('zaglavlje-status'), 8, document.getElementById('zaglavlje-svi'), function (n) {
    polje.setAttribute('aria-expanded', n ? 'true' : 'false'); oznaci(n ? 0 : -1);
  });
  dugme.setAttribute('role', 'button'); dugme.setAttribute('aria-haspopup', 'dialog');
  var mac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
  dugme.setAttribute('aria-keyshortcuts', mac ? 'Meta+K' : 'Control+K');
  dugme.title = (dugme.textContent.trim()) + (mac ? ' (⌘K)' : ' (Ctrl+K)');
  function otvori() {
    if (prozor.open) { polje.focus(); return; }
    izvor = document.activeElement; prozor.showModal(); document.documentElement.classList.add('bez-skrola'); polje.focus(); polje.select();
  }
  prozor.addEventListener('close', function () {
    document.documentElement.classList.remove('bez-skrola');
    if (izvor && izvor.focus) izvor.focus(); else dugme.focus();
  });
  dugme.addEventListener('click', function (e) { e.preventDefault(); izvor = dugme; otvori(); });
  dugme.addEventListener('keydown', function (e) { if (e.key === ' ') { e.preventDefault(); izvor = dugme; otvori(); } });
  document.addEventListener('keydown', function (e) {
    if ((e.ctrlKey || e.metaKey) && !e.altKey && (e.key === 'k' || e.key === 'K')) { e.preventDefault(); otvori(); }
  });
  prozor.querySelector('[data-zatvori]').addEventListener('click', function () { prozor.close(); });
  prozor.addEventListener('click', function (e) { if (e.target === prozor) prozor.close(); });
  polje.addEventListener('keydown', function (e) {
    var o = opcije();
    if (e.key === 'ArrowDown' && o.length) { e.preventDefault(); oznaci((aktivna + 1) % o.length); }
    else if (e.key === 'ArrowUp' && o.length) { e.preventDefault(); oznaci((aktivna - 1 + o.length) % o.length); }
    else if (e.key === 'Enter' && aktivna >= 0 && o[aktivna]) { e.preventDefault(); location.href = o[aktivna].querySelector('a').href; }
    else if (e.key === 'Escape') { e.preventDefault(); prozor.close(); }
  });
  lista.addEventListener('mousemove', function (e) { var li = e.target.closest('[role="option"]'); if (li) oznaci(Array.prototype.indexOf.call(opcije(), li)); });
})();

/* Izbor grada na stranici Kontakt: prikazuje helpere i podružnicu za izabrani grad */
(function () {
  var s = document.querySelector('[data-izbor-grada]');
  if (!s) return;
  s.hidden = false;
  var sel = s.querySelector('select'), rez = s.querySelector('.izbor-grada-rezultat');
  function prikazi() {
    var g = sel.value;
    rez.innerHTML = '';
    if (!g) return;
    if (g === 'drugi') {
      rez.appendChild(document.getElementById('grad-drugi').content.cloneNode(true));
    } else {
      document.querySelectorAll('.kontakt-kartica[data-grad="' + g + '"]').forEach(function (k) {
        if (rez.contains(k)) return;
        var c = k.cloneNode(true);
        c.removeAttribute('data-grad');
        c.removeAttribute('id');
        rez.appendChild(c);
      });
    }
    try { history.replaceState(null, '', '#grad-' + g); } catch (e) {}
  }
  sel.addEventListener('change', prikazi);
  s.querySelectorAll('[data-grad-mapa]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      sel.value = a.getAttribute('data-grad-mapa'); prikazi();
      s.querySelectorAll('[data-grad-mapa]').forEach(function (b) { b.classList.toggle('izabran', b === a); });
      var r = s.querySelector('.izbor-grada-rezultat'); if (r && r.firstElementChild) r.firstElementChild.scrollIntoView({ block: 'nearest', behavior: document.documentElement.classList.contains('mirno') ? 'auto' : 'smooth' });
    });
  });
  var h = location.hash.match(/^#grad-([\w-]+)$/);
  if (h && sel.querySelector('option[value="' + h[1] + '"]')) { sel.value = h[1]; prikazi(); }
})();

/* Donacije: izbor iznosa menja IPS QR kod */
(function () {
  var f = document.querySelector('[data-iznosi]'), qr = document.querySelector('[data-qr-donacija]');
  if (!f || !qr) return;
  f.addEventListener('change', function (e) {
    if (!e.target.value) return;
    qr.querySelectorAll('img[data-iznos]').forEach(function (i) { i.hidden = i.getAttribute('data-iznos') !== e.target.value; });
  });
})();

/* Prijava za članstvo: proveri polja, pa je pošalji u CMS udruženja (ako je uključeno, data-obrasci na site.js)
   ili pripremi poruku u programu za e-poštu */
(function () {
  var f = document.querySelector('[data-prijava]');
  if (!f) return;
  var skr = document.querySelector('script[data-obrasci]');
  var OBRASCI = skr ? skr.getAttribute('data-obrasci') : '';
  var ucitano = Date.now();
  function $(id) { return document.getElementById(id); }
  function oznaci(polje, greska, los) {
    if (polje) { if (los) polje.setAttribute('aria-invalid', 'true'); else polje.removeAttribute('aria-invalid'); }
    $(greska).hidden = !los;
  }
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var ime = $('p-ime'), mesto = $('p-mesto'), tel = $('p-tel'), mejl = $('p-mejl'), sag = $('p-saglasnost');
    var greske = [];
    oznaci(ime, 'g-ime', !ime.value.trim()); if (!ime.value.trim()) greske.push(ime);
    oznaci(mesto, 'g-mesto', !mesto.value.trim()); if (!mesto.value.trim()) greske.push(mesto);
    var losMejl = mejl.value.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mejl.value.trim());
    oznaci(mejl, 'g-mejl', losMejl); if (losMejl) greske.push(mejl);
    var bezKontakta = !tel.value.trim() && !mejl.value.trim();
    oznaci(tel, 'g-kontakt', bezKontakta); if (bezKontakta) { mejl.setAttribute('aria-invalid', 'true'); greske.push(tel); }
    oznaci(sag, 'g-saglasnost', !sag.checked); if (!sag.checked) greske.push(sag);
    var saz = $('greske-sazetak');
    if (greske.length) {
      /* Primer: spisak grešaka na vrhu obrasca, sa linkovima do polja */
      var ul = saz.querySelector('ul'); ul.innerHTML = '';
      f.querySelectorAll('.greska:not([hidden])').forEach(function (g) {
        var polje = f.querySelector('[aria-describedby~="' + g.id + '"]');
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = '#' + (polje ? polje.id : ''); a.textContent = g.textContent;
        a.addEventListener('click', function (ev) { ev.preventDefault(); if (polje) polje.focus(); });
        li.appendChild(a); ul.appendChild(li);
      });
      saz.hidden = false; saz.focus(); return;
    }
    saz.hidden = true;
    var redovi = [];
    f.querySelectorAll('.polje-red').forEach(function (r) {
      var p = r.querySelector('input, select, textarea'), l = r.querySelector('label');
      if (!p || !l || p.type === 'checkbox' || !p.value.trim()) return;
      redovi.push(l.textContent.replace(/\*/g, '').trim() + ': ' + p.value.trim());
    });
    redovi.push('', sag.parentNode.querySelector('label').textContent.replace(/\*/g, '').trim() + ' ✓');
    var tekst = redovi.join('\n');
    var st = f.querySelector('.obrazac-status');
    if (OBRASCI && window.fetch) {
      var telo = new URLSearchParams();
      telo.append('_vrsta', 'clanstvo'); telo.append('_pocetak', String(ucitano)); telo.append('_web', '');
      telo.append('_stranica', location.pathname);
      f.querySelectorAll('.polje-red').forEach(function (r) {
        var p = r.querySelector('input, select, textarea'), l = r.querySelector('label');
        if (!p || !l) return;
        var ime = l.textContent.replace(/\*/g, '').trim();
        if (p.type === 'checkbox') { if (p.checked) telo.append('Saglasnost', 'Da'); return; }
        if (p.value.trim()) telo.append(ime, p.value.trim());
      });
      var b = f.querySelector('button[type="submit"]'); b.disabled = true;
      fetch(OBRASCI, { method: 'POST', body: telo }).then(function (o) { return o.ok ? o.json() : { ok: false }; }).then(function (o) {
        if (!o.ok) throw new Error();
        var gotovo = document.createElement('div');
        gotovo.className = 'obrazac-status'; gotovo.setAttribute('role', 'status'); gotovo.tabIndex = -1;
        gotovo.innerHTML = '<p><strong>Prijava je poslata.</strong> Javićemo vam se uskoro. Ne zaboravite da potvrdu o uplati članarine pošaljete na <a href="mailto:helper.bg@ors.rs">helper.bg@ors.rs</a>.</p>';
        f.replaceWith(gotovo); gotovo.focus();
      }).catch(function () {
        b.disabled = false;
        st.querySelector('[data-prijava-tekst]').value = tekst; st.hidden = false;
        location.href = 'mailto:helper.bg@ors.rs?subject=' + encodeURIComponent(document.getElementById('prijava').textContent.trim()) + '&body=' + encodeURIComponent(tekst);
      });
      return;
    }
    st.querySelector('[data-prijava-tekst]').value = tekst;
    st.hidden = false;
    location.href = 'mailto:helper.bg@ors.rs?subject=' + encodeURIComponent(document.getElementById('prijava').textContent.trim()) + '&body=' + encodeURIComponent(tekst);
  });
  var k = f.querySelector('[data-prijava-kopiraj]');
  if (k) k.addEventListener('click', function () {
    var t = f.querySelector('[data-prijava-tekst]');
    t.select();
    var gotovo = function () { var s = k.textContent; k.textContent = k.getAttribute('data-gotovo'); setTimeout(function () { k.textContent = s; }, 2000); };
    if (navigator.clipboard) navigator.clipboard.writeText(t.value).then(gotovo, function () { document.execCommand('copy'); gotovo(); });
    else { document.execCommand('copy'); gotovo(); }
  });
})();

/* dugme za štampu (lista za pregled, listići) */
document.querySelectorAll('[data-stampaj]').forEach(function (b) {
  b.addEventListener('click', function () { window.print(); });
});

/* Čitanje naglas glasom pretraživača (Web Speech API). Čita naslov i glavni tekst stranice, deo po deo. */
(function () {
  var dugme = document.querySelector('[data-citaj]');
  var tekst = document.querySelector('article.tekst');
  if (!dugme || !tekst) return;
  /* Kontrole: pauza (samo glas uređaja) i brzina čitanja; brzina se pamti */
  var kontrole = document.querySelector('[data-citaj-kontrole]'), pauzaD = document.querySelector('[data-citaj-pauza]');
  var brzina = [0.75, 0.95, 1.2].indexOf(parseFloat(procitajB())) >= 0 ? parseFloat(procitajB()) : 0.95, naBrzinu = null;
  function procitajB() { try { return localStorage.getItem('ors-brzina'); } catch (e) { return null; } }
  function oznaciBrzinu() {
    if (kontrole) kontrole.querySelectorAll('[data-brzina]').forEach(function (b) { b.setAttribute('aria-pressed', parseFloat(b.getAttribute('data-brzina')) === brzina ? 'true' : 'false'); });
  }
  if (kontrole) {
    oznaciBrzinu();
    kontrole.addEventListener('click', function (e) {
      var b = e.target.closest('[data-brzina]'); if (!b) return;
      brzina = parseFloat(b.getAttribute('data-brzina')); oznaciBrzinu();
      try { localStorage.setItem('ors-brzina', String(brzina)); } catch (x) {}
      if (naBrzinu) naBrzinu();
    });
  }
  /* Snimak srpskim neuralnim glasom (alati/glas.py), ako postoji za ovu stranicu */
  var snimak = dugme.getAttribute('data-audio');
  if (snimak) {
    var zvuk = null;
    var prikazi = function (svira) {
      dugme.setAttribute('aria-pressed', svira ? 'true' : 'false');
      dugme.querySelector('.citaj-start').hidden = svira; dugme.querySelector('.citaj-stop').hidden = !svira;
    };
    dugme.hidden = false;
    dugme.addEventListener('click', function () {
      if (!zvuk) {
        zvuk = new Audio(snimak); zvuk.preload = 'auto'; zvuk.playbackRate = brzina / 0.95;
        naBrzinu = function () { zvuk.playbackRate = brzina / 0.95; };
        if (kontrole) kontrole.hidden = false;
        zvuk.addEventListener('ended', function () { prikazi(false); zvuk.currentTime = 0; });
        zvuk.addEventListener('pause', function () { prikazi(false); });
        zvuk.addEventListener('play', function () { prikazi(true); });
      }
      if (zvuk.paused) zvuk.play(); else zvuk.pause();
    });
    window.addEventListener('pagehide', function () { if (zvuk) zvuk.pause(); });
    return;
  }
  if (!('speechSynthesis' in window) || typeof SpeechSynthesisUtterance === 'undefined') return;
  var jezik = document.documentElement.lang || 'sr';
  var osnovni = jezik.slice(0, 2);
  /* Najbolji dostupan glas: srpski, pa hrvatski i bosanski (isti izgovor); među njima prednost imaju
     „prirodni“ (neuralni) glasovi. Glasovi se u Chrome-u učitavaju naknadno, zato čekamo voiceschanged. */
  function glas() {
    var svi = speechSynthesis.getVoices();
    var redosled = osnovni === 'sr' ? ['sr', 'hr', 'bs', 'sh'] : [osnovni];
    var bolji = /natural|neural|online|enhanced|premium|google/i;
    for (var i = 0; i < redosled.length; i++) {
      var kand = svi.filter(function (v) { return v.lang && v.lang.toLowerCase().replace('_', '-').indexOf(redosled[i]) === 0; });
      if (kand.length) return kand.filter(function (v) { return bolji.test(v.name); })[0] || kand[0];
    }
    return null;
  }
  /* Izgovor: srpski glasovi (sr-RS) najbolje čitaju ćirilicu, hrvatski/bosanski i sr-Latn samo latinicu.
     Zato tekst prvo prebacujemo u latinicu, raspisujemo skraćenice, pa ga dajemo glasu na pismu koje on čita. */
  var CL = { 'а':'a','б':'b','в':'v','г':'g','д':'d','ђ':'đ','е':'e','ж':'ž','з':'z','и':'i','ј':'j','к':'k','л':'l','љ':'lj','м':'m','н':'n','њ':'nj','о':'o','п':'p','р':'r','с':'s','т':'t','ћ':'ć','у':'u','ф':'f','х':'h','ц':'c','ч':'č','џ':'dž','ш':'š' };
  var LC = {}; Object.keys(CL).forEach(function (k) { LC[CL[k]] = k; });
  function uLat(t) { return t.replace(/[а-шђјљњћџ]/gi, function (c) { var l = CL[c.toLowerCase()] || c; return c === c.toLowerCase() ? l : l.charAt(0).toUpperCase() + l.slice(1); }); }
  function uCir(t) {
    return t.replace(/(dž|lj|nj|[a-zčćđšž])/gi, function (c) { var k = LC[c.toLowerCase()]; if (!k) return c; return c.charAt(0) === c.charAt(0).toLowerCase() ? k : k.toUpperCase(); })
      .replace(/[qwxy]/gi, function (c) { return ({ q: 'кју', w: 'в', x: 'кс', y: 'ј' })[c.toLowerCase()]; });
  }
  var SKR = [
    [/\bORS(-[a-zčćšž]+)?\b/g, 'O R S$1'], [/\bEULAR(-[a-zčćšž]+)?\b/g, 'Eular$1'], [/\bRFZO(-[a-zčćšž]+)?\b/g, 'R F Z O$1'],
    [/\bnpr\./gi, 'na primer'], [/\btj\./gi, 'to jest'], [/\bitd\./gi, 'i tako dalje'], [/\bodn\./gi, 'odnosno'], [/\bdr\b\.?/g, 'doktor'], [/\bprof\./g, 'profesor'],
    [/\bbr\./g, 'broj'], [/\bgod\./g, 'godine'], [/\bmg\b/g, 'miligrama'], [/\bml\b/g, 'mililitara'], [/\bkg\b/g, 'kilograma'],
    [/(\d)\s*[–-]\s*(\d)/g, '$1 do $2'], [/(\d)\s*h\b/g, '$1 časova'], [/(\d)\s*%/g, '$1 posto'], [/\s[–—]\s/g, ', '], [/[„“”«»]/g, '']
  ];
  function izgovor(t, g) {
    if (osnovni !== 'sr') return t;
    t = uLat(t); SKR.forEach(function (p) { t = t.replace(p[0], p[1]); });
    var l = (g && g.lang || '').toLowerCase();
    return l.indexOf('sr') === 0 && l.indexOf('latn') < 0 ? uCir(t) : t;
  }
  function sacekajGlasove(gotovo) {
    if (speechSynthesis.getVoices().length) { gotovo(); return; }
    var kraj = false, f = function () { if (!kraj) { kraj = true; gotovo(); } };
    speechSynthesis.addEventListener('voiceschanged', f, { once: true });
    setTimeout(f, 1200);
  }
  /* Delovi za čitanje: [element, tekst]; element se ističe dok se čita */
  function delovi() {
    var out = [];
    var h1 = document.querySelector('h1'); if (h1) out.push([h1, h1.textContent.replace(/\s+/g, ' ').trim()]);
    tekst.querySelectorAll('h2, h3, p, li, dt, dd, td, th, summary').forEach(function (el) {
      if (el.closest('.ne-citaj, nav, [hidden], .ne-stampaj')) return;
      if (el.querySelector('p, li, h3')) return; // čita se najdublji element, da nema ponavljanja
      var t = el.textContent.replace(/\s+/g, ' ').trim();
      if (t) out.push([el, t]);
    });
    return out;
  }
  var red = [], i = 0, g = null, krug = 0, aktivan = null;
  function istakni(el) {
    if (aktivan) aktivan.classList.remove('citam-naglas');
    aktivan = el;
    if (!el) return;
    el.classList.add('citam-naglas');
    /* zatvoren harmonika: otvori ga da se vidi šta se čita */
    var d = el.closest('details'); if (d && !d.open && el.tagName !== 'SUMMARY') d.open = true;
    var r = el.getBoundingClientRect();
    if (r.top < 90 || r.bottom > window.innerHeight - 40) el.scrollIntoView({ block: 'center', behavior: document.documentElement.classList.contains('mirno') ? 'auto' : 'smooth' });
  }
  function postaviDugme(cita) {
    dugme.setAttribute('aria-pressed', cita ? 'true' : 'false');
    dugme.querySelector('.citaj-start').hidden = cita; dugme.querySelector('.citaj-stop').hidden = !cita;
    if (kontrole) kontrole.hidden = !cita;
    if (pauzaD) { pauzaD.hidden = !cita; pauzaD.setAttribute('aria-pressed', 'false'); }
  }
  function stani() {
    krug++; speechSynthesis.cancel(); istakni(null); postaviDugme(false); i = 0;
  }
  function citajOd(k) {
    krug++; var moj = krug; speechSynthesis.cancel();
    i = k;
    if (i >= red.length) { stani(); return; }
    istakni(red[i][0]);
    var u = new SpeechSynthesisUtterance(izgovor(red[i][1], g));
    u.lang = g ? g.lang : jezik; if (g) u.voice = g; u.rate = brzina;
    u.onend = function () { if (moj === krug) citajOd(i + 1); };
    u.onerror = function (e) { if (moj === krug && e.error !== 'interrupted' && e.error !== 'canceled') citajOd(i + 1); };
    speechSynthesis.speak(u);
  }
  naBrzinu = function () { if (dugme.getAttribute('aria-pressed') === 'true' && (!pauzaD || pauzaD.getAttribute('aria-pressed') !== 'true')) citajOd(i); };
  if (pauzaD) {
    pauzaD.addEventListener('click', function () {
      var pauza = pauzaD.getAttribute('aria-pressed') !== 'true';
      pauzaD.setAttribute('aria-pressed', pauza ? 'true' : 'false');
      /* pauza = prekid i pamćenje dela; „pause()“ ne radi pouzdano na Android-u */
      if (pauza) { krug++; speechSynthesis.cancel(); } else citajOd(i);
    });
  }
  dugme.hidden = false;
  dugme.addEventListener('click', function () {
    if (dugme.getAttribute('aria-pressed') === 'true') { stani(); return; }
    speechSynthesis.cancel();
    sacekajGlasove(function () { pokreni(); });
  });
  function pokreni() {
    g = glas();
    if (!g && osnovni === 'sr') {
      /* Bez srpskog, hrvatskog ili bosanskog glasa uređaj bi čitao engleskim izgovorom, što se ne razume. */
      var n = document.getElementById('citaj-napomena');
      if (n) n.hidden = false;
      return;
    }
    red = delovi(); postaviDugme(true); citajOd(0);
  }
  window.addEventListener('pagehide', function () { speechSynthesis.cancel(); });
})();

/* Rad bez interneta: service worker (sw.js u korenu sajta, pored manifest.webmanifest) */
(function () {
  if (!('serviceWorker' in navigator) || !window.isSecureContext) return;
  var m = document.querySelector('link[rel="manifest"]');
  if (!m) return;
  window.addEventListener('load', function () {
    navigator.serviceWorker.register(new URL('sw.js', m.href).href).catch(function () {});
  });
})();

/* Početna: baner za svetski dan (7 dana pre datuma) i brzi izbor leka/grada */
(function () {
  var b = document.querySelector('[data-svetski-dani]');
  if (b) {
    var d = new Date(), md = ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2), ima = false;
    b.querySelectorAll('[data-od]').forEach(function (p) {
      if (!ima && md >= p.getAttribute('data-od') && md <= p.getAttribute('data-do')) { p.hidden = false; ima = true; }
    });
    if (ima) b.hidden = false;
  }
  document.querySelectorAll('[data-brzo-izbor]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      var v = f.querySelector('select').value;
      if (v) { e.preventDefault(); location.href = v; }
    });
  });
})();

/* Galerija: fotografija u punoj veličini u prozoru (dialog), strelice levo/desno, Esc zatvara. Bez JS-a link otvara sliku. */
(function () {
  var prozor = document.getElementById('galerija-prozor'); if (!prozor || !prozor.showModal) return;
  var img = prozor.querySelector('img'), opis = prozor.querySelector('figcaption'), broj = prozor.querySelector('.galerija-broj');
  var en = document.documentElement.lang === 'en', cir = document.documentElement.lang === 'sr-Cyrl';
  var grupa = [], k = 0, izvor = null;
  function prikazi() {
    var a = grupa[k], m = a.querySelector('img');
    img.src = a.href; img.alt = m.alt; opis.textContent = m.alt;
    broj.textContent = (k + 1) + (en ? ' of ' : cir ? ' од ' : ' od ') + grupa.length;
    prozor.querySelectorAll('[data-g="-1"],[data-g="1"]').forEach(function (b) { b.hidden = grupa.length < 2; });
  }
  document.querySelectorAll('[data-galerija]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault(); izvor = a;
      grupa = Array.prototype.slice.call(document.querySelectorAll('[data-galerija="' + a.getAttribute('data-galerija') + '"]'));
      k = grupa.indexOf(a); prikazi(); prozor.showModal();
    });
  });
  prozor.addEventListener('click', function (e) {
    var b = e.target.closest('[data-g]');
    if (b) { var g = +b.getAttribute('data-g'); if (!g) prozor.close(); else { k = (k + g + grupa.length) % grupa.length; prikazi(); } }
    else if (e.target === prozor) prozor.close();
  });
  prozor.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { k = (k + (e.key === 'ArrowRight' ? 1 : -1) + grupa.length) % grupa.length; prikazi(); }
  });
  prozor.addEventListener('close', function () { img.removeAttribute('src'); if (izvor) izvor.focus(); });
})();

/* Galerija: niz događaja levo-desno. Dugmad sa strelicama, tastatura (fokus na nizu + strelice) i dodir. */
(function () {
  var okvir = document.getElementById('gal-niz'); if (!okvir) return;
  var dugmad = document.querySelectorAll('[data-gal]');
  var mirno = false; /* „Smanji pokrete“ (i sistemsko podešavanje) je klasa mirno na <html> */
  function korak() { var li = okvir.querySelector('li'); return li ? li.getBoundingClientRect().width + 20 : okvir.clientWidth * .8; }
  function stanje() {
    var kraj = okvir.scrollWidth - okvir.clientWidth - 2;
    dugmad[0].disabled = okvir.scrollLeft <= 2; dugmad[1].disabled = okvir.scrollLeft >= kraj;
  }
  dugmad.forEach(function (b) {
    b.addEventListener('click', function () { okvir.scrollBy({ left: +b.getAttribute('data-gal') * korak(), behavior: (mirno || document.documentElement.classList.contains('mirno')) ? 'auto' : 'smooth' }); });
  });
  okvir.addEventListener('scroll', function () { window.requestAnimationFrame(stanje); }, { passive: true });
  window.addEventListener('resize', stanje); stanje();
})();

/* Događaji koji se ponavljaju svake nedelje: kockica uvek pokazuje sledeći termin (sajt se ne pravi svaki dan) */
(function () {
  var kocke = document.querySelectorAll('.kal[data-dani]');
  if (!kocke.length) return;
  var jezik = document.documentElement.lang || 'sr-Latn';
  var meseci = {
    'sr-Latn': ['Jan', 'Feb', 'Mar', 'Apr', 'Maj', 'Jun', 'Jul', 'Avg', 'Sep', 'Okt', 'Nov', 'Dec'],
    'sr-Cyrl': ['Јан', 'Феб', 'Мар', 'Апр', 'Мај', 'Јун', 'Јул', 'Авг', 'Сеп', 'Окт', 'Нов', 'Дец'],
    'en': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
  }[jezik] || null;
  if (!meseci) return;
  var oznake = ['SU', 'MO', 'TU', 'WE', 'TH', 'FR', 'SA'];
  Array.prototype.forEach.call(kocke, function (k) {
    var dani = k.getAttribute('data-dani').split(',').map(function (x) { return oznake.indexOf(x.trim()); });
    var t = new Date();
    for (var i = 0; i < 7; i++) {
      if (dani.indexOf(t.getDay()) !== -1) break;
      t.setDate(t.getDate() + 1);
    }
    k.querySelector('.d').textContent = t.getDate();
    k.querySelector('.m').textContent = meseci[t.getMonth()];
    k.querySelector('.g').textContent = t.getFullYear();
  });
})();

/* Jezik: zatvori padajući meni klikom van njega ili tasterom Esc */
(function () {
  document.querySelectorAll('details.jezik').forEach(function (j) {
    document.addEventListener('click', function (e) { if (j.open && !j.contains(e.target)) j.open = false; });
    j.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && j.open) { j.open = false; j.querySelector('summary').focus(); e.stopPropagation(); }
    });
    j.addEventListener('focusout', function (e) { if (j.open && e.relatedTarget && !j.contains(e.relatedTarget)) j.open = false; });
  });
})();

// Pretplata na kalendar: webcal:// otvara aplikaciju za kalendar i pretplaćuje se (umesto jednokratnog preuzimanja).
(function () {
  var a = document.querySelector("a[data-webcal]");
  if (!a) return;
  var u = new URL(a.getAttribute("href"), location.href);
  a.href = "webcal://" + u.host + u.pathname;
  var k = document.querySelector("[data-kal-adresa]");
  if (k) k.textContent = u.href;
})();
