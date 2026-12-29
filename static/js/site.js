/* ORS — skripte sajta (jedina spoljna biblioteka je Lenis za glatki skrol, self-hostovan u static/js/vendor/) */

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
  'sjogren': ['sjogren', 'segren'], 'segren': ['segren', 'sjogren'], 'suvoca': ['segren', 'suv'],
  'ulozi': ['giht'], 'urati': ['giht', 'mokracn'], 'mokracna': ['giht', 'mokracn'], 'alopurinol': ['giht', 'alopurinol'],
  'pmr': ['polimijalg'], 'temporalni': ['arteritis', 'polimijalg', 'vaskulit'], 'arteritis': ['arteritis', 'vaskulit'],
  'anca': ['vaskulit'], 'gpa': ['vaskulit'], 'vegener': ['vaskulit'], 'wegener': ['vaskulit'], 'behcet': ['vaskulit', 'behcet'], 'purpura': ['vaskulit'],
  'miozitis': ['miozit'], 'dermatomiozitis': ['miozit', 'dermatomiozit'], 'polimiozitis': ['miozit', 'polimiozit'], 'misici': ['miozit', 'misic'],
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
  't2t': ['t2t', 'ciljan'], 'das28': ['das', 'aktivnost bolesti'],
  'kortizon': ['glukokortikoid', 'kortikosteroid', 'pronizon', 'prednizon', 'metilprednizolon'], 'kortikosteroidi': ['glukokortikoid', 'kortikosteroid'],
  'pronison': ['pronizon', 'prednizon', 'glukokortikoid'], 'pronizon': ['pronizon', 'prednizon', 'glukokortikoid'], 'medrol': ['metilprednizolon', 'glukokortikoid'],
  'trudnoca': ['trudno', 'reproduktiv', 'porodilj'], 'trudna': ['trudno', 'reproduktiv'], 'beba': ['trudno', 'reproduktiv', 'dojenj'],
  'vakcina': ['vakcin', 'imuniz'], 'vakcinacija': ['vakcin', 'imuniz'], 'grip': ['vakcin', 'imuniz', 'grip'],
  'dijeta': ['ishran', 'dijet'], 'hrana': ['ishran'], 'vezbanje': ['vezb', 'fizik'], 'fizikalna': ['fizik', 'rehabilit', 'vezb'],
  'penzija': ['penzij', 'invalid', 'pio'], 'posao': ['posao', 'posl', 'rad'], 'bol': ['bol'], 'ukocenost': ['ukocen', 'jutarnj'],
  'analize': ['analiz', 'nalaz', 'crp', 'sediment'], 'nalaz': ['nalaz', 'analiz'], 'sedimentacija': ['sediment', 'se'],
  'injekcija': ['injekc', 'pen', 'subkut'], 'pen': ['injekc', 'pen'], 'psiholog': ['psiholo', 'emoc', 'depres'], 'depresija': ['depres', 'psiholo', 'emoc']
};
function orsProsiri(r) { return ORS_SINONIMI[r] ? ORS_SINONIMI[r].concat(r.length > 3 ? [r] : []) : [r]; }

/* --- Cloudflare Turnstile: zaštita obrazaca od robota (bez kolačića; uključuje se kad build.py ima TURNSTILE_SITEKEY).
   Skripta se učitava tek kad stranica ima obrazac, a vidljivo polje se pojavljuje samo ako Cloudflare posumnja na robota. --- */
var orsTurnstile = (function () {
  var skr = document.querySelector('script[data-turnstile]');
  var KLJUC = skr ? skr.getAttribute('data-turnstile') : '', ucitavanje = null;
  function ucitaj() {
    if (ucitavanje) return ucitavanje;
    ucitavanje = new Promise(function (gotovo, greska) {
      window.orsTurnstileSpreman = function () { gotovo(window.turnstile); };
      var s = document.createElement('script');
      s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=orsTurnstileSpreman';
      s.async = true; s.onerror = greska; document.head.appendChild(s);
    });
    return ucitavanje;
  }
  return function (forma) {
    var mesto = forma && forma.querySelector('[data-turnstile-mesto]');
    if (!KLJUC || !mesto || mesto.getAttribute('data-id')) return;
    mesto.setAttribute('data-id', 'ucitava');
    var lang = document.documentElement.lang;
    ucitaj().then(function (t) {
      var id = t.render(mesto, {
        sitekey: KLJUC, appearance: 'interaction-only', size: 'flexible',
        theme: document.documentElement.getAttribute('data-tema') === 'tamna' ? 'dark' : 'light',
        language: lang === 'en' ? 'en' : 'sr'
      });
      mesto.setAttribute('data-id', id);
    }).catch(function () { mesto.removeAttribute('data-id'); });
  };
})();
function orsTurnstileZeton(forma) {
  var m = forma.querySelector('[data-turnstile-mesto]'), id = m && m.getAttribute('data-id');
  try { return id && id !== 'ucitava' && window.turnstile ? window.turnstile.getResponse(id) || '' : ''; } catch (e) { return ''; }
}
function orsTurnstileIznova(forma) {
  var m = forma.querySelector('[data-turnstile-mesto]'), id = m && m.getAttribute('data-id');
  try { if (id && id !== 'ucitava' && window.turnstile) window.turnstile.reset(id); } catch (e) {}
}

/* --- Plutajuće obaveštenje (components/toast.css), zajedničko za sve obrasce:
   orsBaner({ vrsta: 'uspeh' | 'greska' | 'upozorenje' | 'info', naslov + tekst, ili izvor (element čiji se sadržaj prepisuje),
   trajanje (ms), povratak (element koji dobija fokus kad se zatvori X-om ili Esc-om) }). Vraća { zatvori }.
   Stoji 24 px ispod zaglavlja, nestaje sam, a vreme stoji dok je miš ili fokus na njemu i dok je kartica u pozadini (WCAG 2.2.1).
   Fokus se ne pomera: uspeh čita zona role="status", grešku zona role="alert". Ista poruka se ne niže, najviše 3 odjednom. --- */
var orsBaner = (function () {
  var IKONE = {
    uspeh: 'M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8Zm1.5 0a6.5 6.5 0 1 0 13 0 6.5 6.5 0 0 0-13 0Zm10.28-1.72-4.5 4.5a.75.75 0 0 1-1.06 0l-2-2a.751.751 0 0 1 .018-1.042.751.751 0 0 1 1.042-.018l1.47 1.47 3.97-3.97a.751.751 0 0 1 1.042.018.751.751 0 0 1 .018 1.042Z',
    greska: 'M4.47.22A.749.749 0 0 1 5 0h6c.199 0 .389.079.53.22l4.25 4.25c.141.14.22.331.22.53v6a.749.749 0 0 1-.22.53l-4.25 4.25A.749.749 0 0 1 11 16H5a.749.749 0 0 1-.53-.22L.22 11.53A.749.749 0 0 1 0 11V5c0-.199.079-.389.22-.53Zm.84 1.28L1.5 5.31v5.38l3.81 3.81h5.38l3.81-3.81V5.31L10.69 1.5ZM8 4a.75.75 0 0 1 .75.75v3.5a.75.75 0 0 1-1.5 0v-3.5A.75.75 0 0 1 8 4Zm0 8a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z',
    upozorenje: 'M6.457 1.047c.659-1.234 2.427-1.234 3.086 0l6.082 11.378A1.75 1.75 0 0 1 14.082 15H1.918a1.75 1.75 0 0 1-1.543-2.575Zm1.763.707a.25.25 0 0 0-.44 0L1.698 13.132a.25.25 0 0 0 .22.368h12.164a.25.25 0 0 0 .22-.368Zm.53 3.996v2.5a.75.75 0 0 1-1.5 0v-2.5a.75.75 0 0 1 1.5 0ZM9 11a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z',
    info: 'M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8Zm8-6.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM6.5 7.75A.75.75 0 0 1 7.25 7h1a.75.75 0 0 1 .75.75v2.75h.25a.75.75 0 0 1 0 1.5h-2a.75.75 0 0 1 0-1.5h.25v-2h-.25a.75.75 0 0 1-.75-.75ZM8 6a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z',
    x: 'M3.72 3.72a.75.75 0 0 1 1.06 0L8 6.94l3.22-3.22a.749.749 0 0 1 1.275.326.749.749 0 0 1-.215.734L9.06 8l3.22 3.22a.749.749 0 0 1-.326 1.275.749.749 0 0 1-.734-.215L8 9.06l-3.22 3.22a.751.751 0 0 1-1.042-.018.751.751 0 0 1-.018-1.042L6.94 8 3.72 4.78a.75.75 0 0 1 0-1.06Z'
  };
  var TRAJANJE = { uspeh: 6000, info: 8000, upozorenje: 10000, greska: 10000 };
  var zona, status, uzbuna, zaglavlje;
  function svg(d) { return '<svg aria-hidden="true" focusable="false" viewBox="0 0 16 16" fill="currentColor"><path d="' + d + '"/></svg>'; }
  function oznakaZatvori() {
    var l = document.documentElement.lang;
    return l === 'en' ? 'Close notification' : l === 'sr-Cyrl' ? 'Затвори обавештење' : 'Zatvori obaveštenje';
  }
  /* 24 px ispod donje ivice zaglavlja (zaglavlje je sticky, pa je to i posle skrola njegova visina) */
  function postaviVrh() {
    if (!zona || !zona.querySelector('.tost')) return;
    var dno = zaglavlje ? Math.max(0, zaglavlje.getBoundingClientRect().bottom) : 0;
    zona.style.setProperty('--tost-vrh', Math.round(dno + 24) + 'px');
  }
  /* Zone za čitač ekrana postoje od učitavanja stranice, da bi poruka upisana kasnije bila pročitana */
  function pripremi() {
    if (zona || !document.body) return;
    zaglavlje = document.querySelector('header.zaglavlje');
    zona = document.createElement('div'); zona.className = 'tost-zona';
    status = document.createElement('div'); status.setAttribute('role', 'status');
    uzbuna = document.createElement('div'); uzbuna.setAttribute('role', 'alert');
    zona.appendChild(uzbuna); zona.appendChild(status);
    /* odmah posle zaglavlja: tasterom Tab se do X stiže brzo */
    if (zaglavlje && zaglavlje.parentNode === document.body) zaglavlje.parentNode.insertBefore(zona, zaglavlje.nextSibling);
    else document.body.appendChild(zona);
    window.addEventListener('resize', postaviVrh);
    window.addEventListener('scroll', postaviVrh, { passive: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', pripremi); else pripremi();

  return function (o) {
    pripremi();
    var vrsta = IKONE[o.vrsta] && o.vrsta !== 'x' ? o.vrsta : 'info';
    var el = document.createElement('div');
    /* klase pune, ne sastavljene: css_po_stranici.py ih traži kao reči u site.js */
    el.className = { uspeh: 'tost tost-uspeh', greska: 'tost tost-greska', upozorenje: 'tost tost-upozorenje', info: 'tost tost-info' }[vrsta];
    var tekst = document.createElement('div'); tekst.className = 'tost-tekst';
    if (o.izvor) tekst.innerHTML = o.izvor.innerHTML;
    else {
      var p = document.createElement('p');
      if (o.naslov) { var b = document.createElement('strong'); b.textContent = o.naslov; p.appendChild(b); p.appendChild(document.createTextNode(' ')); }
      p.appendChild(document.createTextNode(o.tekst || '')); tekst.appendChild(p);
    }
    var kljuc = vrsta + ':' + tekst.textContent.replace(/\s+/g, ' ').trim();
    var oblast = vrsta === 'greska' || vrsta === 'upozorenje' ? uzbuna : status;
    /* ista poruka dvaput zaredom: stara se sklanja, nova se ponovo čita */
    Array.prototype.forEach.call(zona.querySelectorAll('.tost'), function (t) { if (t.getAttribute('data-kljuc') === kljuc && t.orsZatvori) t.orsZatvori(true); });
    el.setAttribute('data-kljuc', kljuc);
    var ikonica = document.createElement('span'); ikonica.className = 'tost-ikonica'; ikonica.innerHTML = svg(IKONE[vrsta]);
    var x = document.createElement('button'); x.type = 'button'; x.className = 'tost-zatvori';
    x.setAttribute('aria-label', oznakaZatvori()); x.innerHTML = svg(IKONE.x);
    el.appendChild(ikonica); el.appendChild(tekst); el.appendChild(x);

    /* duži tekst stoji duže: najmanje osnovno vreme, a oko 60 ms po znaku */
    var ostalo = o.trajanje || Math.max(TRAJANJE[vrsta], tekst.textContent.length * 60), pocetak = 0, tajmer = null, zadrzano = {};
    function kreni() { if (tajmer || zatvoreno || Object.keys(zadrzano).length) return; pocetak = Date.now(); tajmer = setTimeout(function () { zatvori(); }, ostalo); }
    function stani(razlog) { zadrzano[razlog] = 1; if (tajmer) { clearTimeout(tajmer); tajmer = null; ostalo = Math.max(2000, ostalo - (Date.now() - pocetak)); } }
    function nastavi(razlog) { delete zadrzano[razlog]; kreni(); }
    function vidljivost() { if (document.hidden) stani('kartica'); else nastavi('kartica'); }
    var zatvoreno = false;
    function zatvori(odmah, rucno) {
      if (zatvoreno) return; zatvoreno = true;
      clearTimeout(tajmer); document.removeEventListener('visibilitychange', vidljivost);
      var imaFokus = el.contains(document.activeElement), h = document.documentElement;
      var mirno = h.classList.contains('mirno') || (!h.classList.contains('pokreti') && window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
      var ukloni = function () { if (el.parentNode) el.parentNode.removeChild(el); };
      if (odmah || mirno) ukloni(); else { el.classList.add('tost-izlazi'); el.addEventListener('animationend', ukloni); setTimeout(ukloni, 400); }
      /* fokus se pomera samo ako je bio na obaveštenju, da ne nestane u prazno */
      if (!(rucno || imaFokus)) return;
      if (o.povratak && document.contains(o.povratak)) o.povratak.focus();
      else if (imaFokus) { var m = document.getElementById('sadrzaj'); if (m) { m.setAttribute('tabindex', '-1'); m.focus(); } }
    }
    el.orsZatvori = zatvori;
    x.addEventListener('click', function () { zatvori(false, true); });
    el.addEventListener('keydown', function (e) { if (e.key === 'Escape') { e.stopPropagation(); zatvori(false, true); } });
    el.addEventListener('mouseenter', function () { stani('mis'); });
    el.addEventListener('mouseleave', function () { nastavi('mis'); });
    el.addEventListener('focusin', function () { stani('fokus'); });
    el.addEventListener('focusout', function (e) { if (!el.contains(e.relatedTarget)) nastavi('fokus'); });
    document.addEventListener('visibilitychange', vidljivost);

    var stari = zona.querySelectorAll('.tost');
    if (stari.length >= 3 && stari[0].orsZatvori) stari[0].orsZatvori(true);
    oblast.appendChild(el);
    postaviVrh();
    if (document.hidden) stani('kartica'); else kreni();
    return { zatvori: function () { zatvori(); } };
  };
})();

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
  document.querySelectorAll('[data-prijava-problem]').forEach(function (a) {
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
    prozorP.addEventListener('close', function () { prozorP.classList.remove('is-closing'); dugmeP.setAttribute('aria-expanded', 'false'); if (statusP) statusP.textContent = ''; dugmeP.focus(); });
    /* Zatvaranje sa animacijom: panel prvo isklizi udesno (is-closing u display-panel.css), pa se dialog zatvori.
       Uz „Smanji pokrete“ zatvara se odmah; rezervni tajmer zatvara i ako animationend ne stigne. */
    var zatvoriP = function () {
      if (!prozorP.open || prozorP.classList.contains('is-closing')) return;
      if (html.classList.contains('mirno')) { prozorP.close(); return; }
      prozorP.classList.add('is-closing');
      var gotovo = false, kraj = function () { if (gotovo) return; gotovo = true; prozorP.removeEventListener('animationend', naKraj); prozorP.close(); };
      var naKraj = function (e) { if (e.target === prozorP) kraj(); };
      prozorP.addEventListener('animationend', naKraj);
      setTimeout(kraj, 500);
    };
    prozorP.addEventListener('cancel', function (e) { if (!html.classList.contains('mirno')) { e.preventDefault(); zatvoriP(); } });
    prozorP.addEventListener('click', function (e) {
      if (e.target === prozorP) { zatvoriP(); return; }
      var b = e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-profil')) {
        var da = b.getAttribute('aria-pressed') !== 'true'; postaviProfil(b.getAttribute('data-profil'), da);
        var pp = prozorP.querySelector('.pr-poruka-profil');
        javi(da ? b.getAttribute('data-label') : (pp ? pp.textContent : ''));
      }
      else if (b.hasAttribute('data-zatvori')) zatvoriP();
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
  // Cloudflare Web Analytics (bez kolačića): učitava se tek kad je stranica prikazana, da ne usporava prikaz (Lighthouse LCP). Token dolazi iz build.py (CF_ANALITIKA_TOKEN) kao data-cf-analitika.
  (function () {
    var s = document.querySelector('script[data-cf-analitika]');
    if (!s) return;
    var ucitaj = function () {
      var b = document.createElement('script');
      b.src = 'https://static.cloudflareinsights.com/beacon.min.js';
      b.defer = true;
      b.setAttribute('data-cf-beacon', JSON.stringify({ token: s.getAttribute('data-cf-analitika') }));
      document.body.appendChild(b);
    };
    // Prvi dodir, točkić miša ili taster (ne „scroll“: njega šalje i sam sajt pri učitavanju), a najkasnije 3 s posle učitavanja. Merenje brzine (LCP, CLS) Cloudflare i
    // tada dobija, jer pregledač ove vrednosti čuva od početka posete.
    var jednom = false, dogadjaji = ['pointerdown', 'keydown', 'wheel', 'touchstart'];
    var sad = function () {
      if (jednom) return; jednom = true;
      dogadjaji.forEach(function (d) { window.removeEventListener(d, sad, true); });
      ('requestIdleCallback' in window) ? requestIdleCallback(ucitaj, { timeout: 2000 }) : setTimeout(ucitaj, 0);
    };
    dogadjaji.forEach(function (d) { window.addEventListener(d, sad, { capture: true, passive: true }); });
    var kasnije = function () { setTimeout(sad, 3000); };
    if (document.readyState === 'complete') kasnije(); else window.addEventListener('load', kasnije, { once: true });
  })();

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
    /* visina trake ide u --kolacici-h (razmak ispod podnožja). Meri se u sledećem kadru, ne odmah: čitanje
       offsetHeight odmah posle prikaza tera pregledač da usred skripte rasporedi celu stranicu (dug zadatak). */
    var visinaCeka = false;
    function visina() {
      if (visinaCeka) return; visinaCeka = true;
      requestAnimationFrame(function () {
        visinaCeka = false;
        if (!traka.hidden) document.documentElement.style.setProperty('--kolacici-h', (traka.offsetHeight + 24) + 'px');
      });
    }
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
    document.documentElement.classList.remove('kol-ceka'); /* od sada traku vodi samo atribut hidden */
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
  /* Tolerancija grešaka u kucanju: reč koja ne postoji ni u jednoj stranici zamenjuje se najbližom rečju iz naslova i opisa
     (jedna greška za reči od 4 do 6 slova, dve za duže; slovo viška, manjka, pogrešno ili zamenjena dva susedna slova) */
  var recnik = null;
  function rastojanje(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    var p = [], q = [], r = [], i, j;
    for (j = 0; j <= b.length; j++) q[j] = j;
    for (i = 1; i <= a.length; i++) {
      r = [i]; var min = i;
      for (j = 1; j <= b.length; j++) {
        var c = a[i - 1] === b[j - 1] ? 0 : 1;
        r[j] = Math.min(q[j] + 1, r[j - 1] + 1, q[j - 1] + c);
        if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) r[j] = Math.min(r[j], p[j - 2] + 1);
        if (r[j] < min) min = r[j];
      }
      if (min > max) return max + 1;
      p = q; q = r;
    }
    return q[b.length];
  }
  function ispravi(rec) {
    if (rec.length < 4 || ORS_SINONIMI[rec]) return [];
    if (!recnik) {
      var sve = {};
      indeks.forEach(function (x) { (x.nt + ' ' + x.nd).split(/[^a-z0-9]+/).forEach(function (w) { if (w.length > 3) sve[w] = (sve[w] || 0) + 1; }); });
      Object.keys(ORS_SINONIMI).forEach(function (w) { if (w.length > 3) sve[w] = (sve[w] || 0) + 5; });
      recnik = Object.keys(sve).map(function (w) { return [w, sve[w]]; });
    }
    var max = rec.length > 6 ? 2 : 1, kandidati = [];
    recnik.forEach(function (par) {
      var w = par[0];
      if (w === rec || w.indexOf(rec) === 0) return;
      /* reč u indeksu može biti duža (npr. „reumatoidnog“ za „reumatoidni“): poredi se i početak iste dužine */
      var d = Math.min(rastojanje(rec, w, max), w.length > rec.length ? rastojanje(rec, w.slice(0, rec.length), max) : max + 1);
      if (d <= max) kandidati.push({ w: w.length > rec.length && rastojanje(rec, w.slice(0, rec.length), max) === d ? w.slice(0, rec.length) : w, p: w, d: d, f: par[1] });
    });
    kandidati.sort(function (a, b) { return a.d - b.d || b.f - a.f; });
    return kandidati.slice(0, 8);
  }
  function postoji(alt, x) { return alt.some(function (a) { return x.nt.indexOf(a) >= 0 || x.nd.indexOf(a) >= 0 || x.nb.indexOf(' ' + a) >= 0; }); }
  var poslednjaIspravka = '';
  function nadji(upit) {
    var reci = norm(upit).trim().split(/\s+/).filter(function (r) { return r.length > 1; });
    if (!reci.length) return null;
    poslednjaIspravka = '';
    var ispravljeno = false, prikaz = [];
    function broj(alt) { var n = 0; indeks.forEach(function (x) { if (postoji(alt, x)) n++; }); return n; }
    reci = reci.map(function (r) {
      var koliko = broj(orsProsiri(r));
      if (koliko >= 20) { prikaz.push(r); return r; }
      /* retka reč (često greška u kucanju, ponekad i u samom tekstu): ponudi blisku reč koja daje više nego dvostruko više rezultata */
      var naj = null, najBroj = koliko * 2;
      ispravi(r).forEach(function (n) { if (n.w === r) return; var k = broj(orsProsiri(n.w)); if (k > najBroj) { naj = n; najBroj = k; } });
      if (naj) {
        /* za prikaz: najkraći oblik reči sa istim početkom (npr. „fibromijalgija“, a ne „fibromijalgije“) */
        var oblik = naj.p, f = 0;
        recnik.forEach(function (par) { if (par[0].indexOf(naj.w) === 0 && (par[0].length < oblik.length || (par[0].length === oblik.length && par[1] > f))) { oblik = par[0]; f = par[1]; } });
        ispravljeno = true; prikaz.push(oblik); return naj.w;
      }
      prikaz.push(r);
      return r;
    });
    if (ispravljeno) poslednjaIspravka = cir ? prikaz.join(' ').replace(/nj|lj|dj|dz|[a-z]/g, function (c) {
      var m = { nj: 'њ', lj: 'љ', dj: 'ђ', dz: 'џ', z: 'з', c: 'ц', s: 'с' }; if (m[c]) return m[c]; var i = LAT.indexOf(c); return i >= 0 ? CIR[i] : c;
    }) : prikaz.join(' ');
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
        var isp = poslednjaIspravka ? (en ? 'Showing results for “' : cir ? 'Приказујем резултате за „' : 'Prikazujem rezultate za „') + poslednjaIspravka + (en ? '”. ' : '“. ') : '';
        status.textContent = rez.length ? isp + (en ? 'Results: ' : cir ? 'Резултати: ' : 'Rezultati: ') + Math.min(rez.length, max) + (rez.length > max ? (en ? ' of ' : cir ? ' од ' : ' od ') + rez.length : '')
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

/* Skorije pretrage ovog uređaja: pamte se SAMO ako ih osoba uključi prekidačem „Pamti moje pretrage“ u prozoru pretrage
   (podrazumevano isključeno; pretrage mogu da otkriju bolest, a računar može biti deljen). Čuvaju se samo u lokalnom skladištu
   pregledača (ors-pretrage-pamti, ors-pretrage), nikome se ne šalju. Najviše 5, najduže 90 dana. Isključivanje briše sve.
   Upit se pamti tek kad osoba otvori rezultat ili pošalje pretragu, ne dok kuca. */
var orsSkorije = (function () {
  var KLJUC = 'ors-pretrage', PAMTI = 'ors-pretrage-pamti', MAX = 5, ROK = 90 * 864e5;
  function ukljuceno() { try { return localStorage.getItem(PAMTI) === '1'; } catch (e) { return false; } }
  function citaj() {
    if (!ukljuceno()) return [];
    try {
      var l = JSON.parse(localStorage.getItem(KLJUC) || '[]');
      return Array.isArray(l) ? l.filter(function (x) { return x && typeof x.q === 'string' && Date.now() - x.d < ROK; }) : [];
    } catch (e) { return []; }
  }
  function upisi(l) { try { if (l.length) localStorage.setItem(KLJUC, JSON.stringify(l)); else localStorage.removeItem(KLJUC); } catch (e) {} }
  function kljuc(q) { return q.toLowerCase().replace(/\s+/g, ' ').trim(); }
  /* stari zapisi (pre prekidača) se brišu ako pamćenje nije uključeno */
  if (!ukljuceno()) upisi([]);
  return {
    ukljuceno: ukljuceno,
    ukljuci: function (da) { try { if (da) localStorage.setItem(PAMTI, '1'); else { localStorage.removeItem(PAMTI); upisi([]); } } catch (e) {} },
    lista: function () { return citaj().map(function (x) { return x.q; }); },
    dodaj: function (q) {
      if (!ukljuceno()) return;
      q = (q || '').replace(/\s+/g, ' ').trim().slice(0, 80);
      if (q.length < 2) return;
      var k = kljuc(q);
      upisi([{ q: q, d: Date.now() }].concat(citaj().filter(function (x) { return kljuc(x.q) !== k; })).slice(0, MAX));
    },
    obrisi: function () { upisi([]); }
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
  if (q) { polje.value = q; trazi(); orsSkorije.dodaj(q); } else polje.focus();
  polje.form.addEventListener('submit', function (e) {
    e.preventDefault(); trazi(true); orsSkorije.dodaj(polje.value);
    try { history.replaceState(null, '', '?q=' + encodeURIComponent(polje.value.trim())); } catch (x) {}
  });
})();

/* Zaglavlje: dugme Pretraga otvara prozor na sredini ekrana (Ctrl/Cmd+K). Bez JS-a vodi na stranicu Pretraga.
   Dok je polje prazno, prozor nudi skorije pretrage ovog uređaja i „Često traženo“ (iz CMS-a, build.py predlozi_pretrage). */
(function () {
  var dugme = document.querySelector('.trazi-dugme'), prozor = document.getElementById('zaglavlje-pretraga');
  if (!dugme || !prozor || !prozor.showModal) return;
  var polje = document.getElementById('zaglavlje-trazi'), lista = document.getElementById('zaglavlje-rezultati'), aktivna = -1, izvor = null;
  var predlozi = document.getElementById('zaglavlje-predlozi'), skorije = predlozi && predlozi.querySelector('.pp-skorije');
  var obrisi = document.getElementById('zaglavlje-obrisi'), status = document.getElementById('zaglavlje-status');
  var pamti = document.getElementById('zaglavlje-pamti'), pamtiRed = document.getElementById('zaglavlje-pamti-red');
  var lang = document.documentElement.lang, en = lang === 'en', cir = lang === 'sr-Cyrl';
  var IKONA = '<svg aria-hidden="true" focusable="false" fill="currentColor" viewBox="0 0 16 16" width="16" height="16"><path d="m.427 1.927 1.215 1.215a8.002 8.002 0 1 1-1.6 5.685.75.75 0 1 1 1.493-.154 6.5 6.5 0 1 0 1.18-4.458l1.358 1.358A.25.25 0 0 1 3.896 6H.25A.25.25 0 0 1 0 5.75V2.104a.25.25 0 0 1 .427-.177ZM7.75 4a.75.75 0 0 1 .75.75v2.992l2.028.812a.75.75 0 0 1-.557 1.392l-2.5-1A.751.751 0 0 1 7 8.25v-3.5A.75.75 0 0 1 7.75 4Z"/></svg>';
  function uPredlozima() { return predlozi && !predlozi.hidden; }
  function opcije() { return (uPredlozima() ? predlozi : lista).querySelectorAll('[role="option"]'); }
  function oznaci(i) {
    var o = opcije(); aktivna = i;
    o.forEach(function (li, k) { li.setAttribute('aria-selected', k === i ? 'true' : 'false'); });
    if (i >= 0 && o[i]) { polje.setAttribute('aria-activedescendant', o[i].id); o[i].scrollIntoView({ block: 'nearest' }); }
    else polje.removeAttribute('aria-activedescendant');
  }
  /* Panel predloga: prikazuje se samo dok je polje prazno */
  function prikaziPredloge(da) {
    if (!predlozi) return;
    if (da) {
      var l = orsSkorije.lista();
      skorije.querySelectorAll('[role="option"]').forEach(function (li) { li.remove(); });
      l.forEach(function (q, i) {
        var li = document.createElement('li');
        li.setAttribute('role', 'option'); li.id = 'pp-skorije-' + i; li.className = 'pp-skora'; li.setAttribute('aria-selected', 'false');
        li.setAttribute('data-notr', ''); li.innerHTML = IKONA; var t = document.createElement('span'); t.textContent = q; li.appendChild(t);
        skorije.appendChild(li);
      });
      skorije.hidden = !l.length; if (obrisi) obrisi.hidden = !l.length;
      if (pamti) { pamtiRed.hidden = false; pamti.setAttribute('aria-pressed', orsSkorije.ukljuceno() ? 'true' : 'false'); }
      var ima = !!predlozi.querySelector('[role="option"]');
      predlozi.hidden = !ima; lista.hidden = true;
      polje.setAttribute('aria-controls', ima ? predlozi.id : lista.id);
      polje.setAttribute('aria-expanded', ima ? 'true' : 'false');
      oznaci(-1);
    } else {
      predlozi.hidden = true; if (obrisi) obrisi.hidden = true; if (pamtiRed) pamtiRed.hidden = true;
      polje.setAttribute('aria-controls', lista.id);
    }
  }
  var trazi = orsPretraga(polje, lista, status, 8, document.getElementById('zaglavlje-svi'), function (n) {
    if (!polje.value.trim()) { prikaziPredloge(true); return; }
    prikaziPredloge(false);
    polje.setAttribute('aria-expanded', n ? 'true' : 'false'); oznaci(n ? 0 : -1);
  });
  /* Izbor iz panela: pojam sa linkom vodi pravo na stranicu, ostali se upisuju u polje i pretražuju */
  function izaberi(li) {
    var link = li.getAttribute('data-link'), q = li.textContent.trim();
    if (link) { orsSkorije.dodaj(q); location.href = (polje.getAttribute('data-indeks') || '').replace(/pretraga\.json$/, '') + link; return; }
    polje.value = q; polje.focus(); trazi();
  }
  dugme.setAttribute('role', 'button'); dugme.setAttribute('aria-haspopup', 'dialog');
  var mac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
  dugme.setAttribute('aria-keyshortcuts', mac ? 'Meta+K' : 'Control+K');
  dugme.title = (dugme.textContent.trim()) + (mac ? ' (⌘K)' : ' (Ctrl+K)');
  function otvori() {
    if (prozor.open) { polje.focus(); return; }
    izvor = document.activeElement; prozor.showModal(); document.documentElement.classList.add('bez-skrola'); polje.focus(); polje.select();
    if (!polje.value.trim()) prikaziPredloge(true);
  }
  /* Meni za označeni tekst: „Pretraži“ otvara ovaj prozor sa već upisanim pojmom */
  window.orsOtvoriPretragu = function (q) { izvor = document.activeElement; polje.value = q; otvori(); trazi(); };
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
    else if (e.key === 'Enter' && aktivna >= 0 && o[aktivna]) {
      e.preventDefault();
      if (uPredlozima()) izaberi(o[aktivna]);
      else { orsSkorije.dodaj(polje.value); location.href = o[aktivna].querySelector('a').href; }
    }
    else if (e.key === 'Escape') { e.preventDefault(); prozor.close(); }
  });
  /* Upit se pamti kad osoba otvori rezultat ili pošalje pretragu (stranica Pretraga) */
  lista.addEventListener('click', function (e) { if (e.target.closest('a')) orsSkorije.dodaj(polje.value); });
  var svi = document.getElementById('zaglavlje-svi');
  if (svi) svi.addEventListener('click', function () { orsSkorije.dodaj(polje.value); });
  polje.form.addEventListener('submit', function () { orsSkorije.dodaj(polje.value); });
  lista.addEventListener('mousemove', function (e) { var li = e.target.closest('[role="option"]'); if (li) oznaci(Array.prototype.indexOf.call(opcije(), li)); });
  if (predlozi) {
    predlozi.addEventListener('mousemove', function (e) { var li = e.target.closest('[role="option"]'); if (li) oznaci(Array.prototype.indexOf.call(opcije(), li)); });
    predlozi.addEventListener('mousedown', function (e) { if (e.target.closest('[role="option"]')) e.preventDefault(); }); /* fokus ostaje u polju */
    predlozi.addEventListener('click', function (e) { var li = e.target.closest('[role="option"]'); if (li) izaberi(li); });
  }
  if (pamti) pamti.addEventListener('click', function () {
    var da = !orsSkorije.ukljuceno(); orsSkorije.ukljuci(da); prikaziPredloge(true);
    status.textContent = da ? (en ? 'Your searches will be remembered on this device.' : cir ? 'Ваше претраге ће се памтити на овом уређају.' : 'Vaše pretrage će se pamtiti na ovom uređaju.')
      : (en ? 'Searches are no longer remembered and have been deleted.' : cir ? 'Претраге се више не памте и обрисане су.' : 'Pretrage se više ne pamte i obrisane su.');
  });
  if (obrisi) obrisi.addEventListener('click', function () {
    orsSkorije.obrisi(); prikaziPredloge(true); polje.focus();
    status.textContent = en ? 'Recent searches cleared.' : cir ? 'Скорије претраге су обрисане.' : 'Skorije pretrage su obrisane.';
  });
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

/* Donacije: izbor ili upis iznosa menja IPS QR kod, iznos u podacima za uplatu i popunjenu uplatnicu.
   Ponuđeni iznosi imaju gotove SVG kodove (rade i bez JS-a); za „drugi iznos“ kod se pravi u pregledaču
   (static/js/vendor/qrcode-generator, učitava se tek kada zatreba). Tekst koda je u data-ips, iznos ide umesto {IZNOS}. */
(function () {
  var f = document.querySelector('[data-iznosi]'), qr = document.querySelector('[data-qr-donacija]');
  if (!f || !qr) return;
  var lang = document.documentElement.lang, en = lang === 'en', cir = lang === 'sr-Cyrl';
  var T = en ? { gotovo: 'The QR code and payment slip are ready for RSD ', greska: 'Enter an amount between 10 and 10,000,000 dinars.', alt: 'IPS QR code for a donation of RSD ' }
    : cir ? { gotovo: 'QR код и уплатница су припремљени за износ од ', greska: 'Упишите износ од 10 до 10.000.000 динара.', alt: 'IPS QR код за донацију од ' }
    : { gotovo: 'QR kod i uplatnica su pripremljeni za iznos od ', greska: 'Upišite iznos od 10 do 10.000.000 dinara.', alt: 'IPS QR kod za donaciju od ' };
  var drugi = f.querySelector('[data-iznos-drugi]'), unos = document.querySelector('[data-iznos-unos]');
  var polje = unos && unos.querySelector('input'), greska = unos && unos.querySelector('.iznos-greska');
  var dinamicki = qr.querySelector('[data-qr-dinamicki]'), sacuvaj = qr.querySelector('[data-qr-sacuvaj]');
  var najava = document.querySelector('[data-uplata-najava]');
  var skripta = document.querySelector('script[src*="static/js/site.js"]');
  var biblioteka = skripta ? skripta.src.replace(/site\.js.*$/, 'vendor/qrcode-generator-2.0.4.js') : '';
  var blobUrl = null, tajmer = null;
  if (drugi && unos && polje && biblioteka) drugi.hidden = false;

  function lepo(n) { /* 1500.5 -> „1.500,50“ (kako piše na uplatnici) */
    var c = Math.round(n * 100), cela = String(Math.floor(c / 100)), dec = String(c % 100);
    return cela.replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ',' + (dec.length < 2 ? '0' + dec : dec);
  }
  function procitaj(t) { /* „1.500“, „1 500“, „1500,50“ -> 1500 / 1500.5; inače NaN */
    t = (t || '').replace(/[\s ]/g, '').replace(/(din\.?|rsd)$/i, '');
    if (/^\d{1,3}(,\d{3})+(\.\d{1,2})?$|^\d+\.\d{1,2}$/.test(t)) return parseFloat(t.replace(/,/g, '')); /* engleski zapis: 1,500.50 */
    if (!/^\d{1,3}(\.\d{3})*(,\d{1,2})?$|^\d+(,\d{1,2})?$/.test(t)) return NaN;
    return parseFloat(t.replace(/\./g, '').replace(',', '.'));
  }
  function postaviIznos(n) {
    document.querySelectorAll('[data-uplata-iznos]').forEach(function (s) { s.textContent = lepo(n); });
  }
  function najavi(n) { if (najava) najava.textContent = T.gotovo + lepo(n) + (en ? '.' : (cir ? ' динара.' : ' dinara.')); }
  function nalogQr(cvor) { /* QR kod i na uplatnici za štampu */
    var mesto = document.querySelector('[data-nalog-qr]');
    if (!mesto) return;
    mesto.innerHTML = '';
    if (cvor) { var k = cvor.cloneNode(true); k.removeAttribute('hidden'); k.removeAttribute('loading'); k.removeAttribute('id'); mesto.appendChild(k); }
  }
  function gotovi(v) {
    var slika = null;
    dinamicki.hidden = true;
    qr.querySelectorAll('img[data-iznos]').forEach(function (i) { var da = i.getAttribute('data-iznos') === v; i.hidden = !da; if (da) slika = i; });
    if (sacuvaj && slika) { sacuvaj.href = slika.getAttribute('src'); sacuvaj.setAttribute('download', 'ors-donacija-' + v + '.svg'); }
    nalogQr(slika);
    postaviIznos(+v); najavi(+v);
  }
  function napravi(n) {
    var q = window.qrcode(0, 'M');
    /* standard NBS traži CRLF između imena i adrese primaoca; HTML ga svodi na LF */
    q.addData(qr.getAttribute('data-ips').replace(/\r?\n/g, '\r\n').replace('{IZNOS}', lepo(n).replace(/\./g, '')), 'Byte');
    q.make();
    var br = q.getModuleCount(), m = 4, vel = br + 2 * m, d = '';
    for (var r = 0; r < br; r++) for (var c = 0; c < br; c++) if (q.isDark(r, c)) d += 'M' + (c + m) + ' ' + (r + m) + 'h1v1h-1z';
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + vel + ' ' + vel + '" shape-rendering="crispEdges">' +
      '<rect width="' + vel + '" height="' + vel + '" fill="#fff"/><path fill="#000" d="' + d + '"/></svg>';
    if (blobUrl) URL.revokeObjectURL(blobUrl);
    blobUrl = URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml' }));
    var img = document.createElement('img');
    img.src = blobUrl; img.width = 200; img.height = 200; img.alt = T.alt + lepo(n) + (en ? '' : (cir ? ' динара' : ' dinara'));
    dinamicki.innerHTML = ''; dinamicki.appendChild(img); dinamicki.hidden = false;
    qr.querySelectorAll('img[data-iznos]').forEach(function (i) { i.hidden = true; });
    if (sacuvaj) { sacuvaj.href = blobUrl; sacuvaj.setAttribute('download', 'ors-donacija-' + lepo(n).replace(/\./g, '').replace(',00', '') + '.svg'); }
    nalogQr(img);
    postaviIznos(n); najavi(n);
  }
  var ucitava = null;
  function biblio(gotovo) {
    if (window.qrcode) return gotovo();
    if (!ucitava) {
      ucitava = [];
      var s = document.createElement('script'); s.src = biblioteka; s.async = true;
      s.onload = function () { var l = ucitava; ucitava = null; l.forEach(function (fn) { fn(); }); };
      document.head.appendChild(s);
    }
    ucitava.push(gotovo);
  }
  function izDrugog(odmah) {
    var n = procitaj(polje.value), los = polje.value.trim() !== '' && !(n >= 10 && n <= 10000000);
    greska.hidden = !los; greska.textContent = T.greska;
    if (los) polje.setAttribute('aria-invalid', 'true'); else polje.removeAttribute('aria-invalid');
    if (los || !(n >= 10)) return;
    clearTimeout(tajmer);
    tajmer = setTimeout(function () { biblio(function () { napravi(n); }); }, odmah ? 0 : 350);
  }
  f.addEventListener('change', function (e) {
    var v = e.target.value;
    if (!v || e.target.name !== 'iznos') return;
    if (unos) unos.hidden = v !== 'drugi';
    if (v === 'drugi') { biblio(function () {}); if (polje.value.trim()) izDrugog(true); return; }
    clearTimeout(tajmer);
    gotovi(v);
  });
  if (polje) {
    polje.addEventListener('input', function () { izDrugog(false); });
    polje.addEventListener('change', function () { izDrugog(true); });
  }
  var pocetni = f.querySelector('input[name="iznos"]:checked');
  if (pocetni && pocetni.value !== 'drugi') nalogQr(qr.querySelector('img[data-iznos="' + pocetni.value + '"]'));
  else if (pocetni) { unos.hidden = false; izDrugog(true); } /* povratak na stranicu: pregledač pamti izbor */

  /* Štampa samo uplatnice */
  var dugme = document.querySelector('[data-stampaj-nalog]');
  if (dugme) dugme.addEventListener('click', function () {
    var h = document.documentElement, kopija = document.createElement('div');
    kopija.className = 'nalog-stampa';
    kopija.appendChild(document.querySelector('[data-nalog]').cloneNode(true));
    document.body.appendChild(kopija);
    h.classList.add('stampa-nalog');
    var kraj = function () { h.classList.remove('stampa-nalog'); if (kopija.parentNode) kopija.parentNode.removeChild(kopija); window.removeEventListener('afterprint', kraj); };
    window.addEventListener('afterprint', kraj);
    window.print();
    setTimeout(kraj, 1000);
  });
})();

/* Prijava za članstvo: proveri polja, pa je pošalji u CMS udruženja (ako je uključeno, data-obrasci na site.js)
   ili pripremi poruku u programu za e-poštu */
(function () {
  var f = document.querySelector('form[data-prijava]');
  if (!f) return;
  var skr = document.querySelector('script[data-obrasci]');
  var OBRASCI = skr ? skr.getAttribute('data-obrasci') : '';
  var ucitano = Date.now();
  orsTurnstile(f);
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
      var zeton = orsTurnstileZeton(f); if (zeton) telo.append('_turnstile', zeton);
      var b = f.querySelector('button[type="submit"]'); b.disabled = true;
      fetch(OBRASCI, { method: 'POST', body: telo }).then(function (o) { return o.ok ? o.json() : { ok: false }; }).then(function (o) {
        if (!o.ok) throw new Error();
        var gotovo = document.createElement('div');
        gotovo.className = 'obrazac-status'; gotovo.setAttribute('role', 'status'); gotovo.tabIndex = -1;
        gotovo.innerHTML = '<p><strong>Prijava je poslata.</strong> Javićemo vam se uskoro. Ne zaboravite da potvrdu o uplati članarine pošaljete na <a href="mailto:helper.bg@ors.rs">helper.bg@ors.rs</a>.</p>';
        f.replaceWith(gotovo); gotovo.focus();
      }).catch(function () {
        b.disabled = false; orsTurnstileIznova(f);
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

/* --- Obrasci iz CMS-a (blok „Obrazac“: volonteri, upit kompanije, prijava na događaj).
   Proveri obavezna polja (spisak grešaka na vrhu, kao Primer), pošalji ih u CMS udruženja (Prijave sa sajta),
   a ako slanje ne uspe ili CMS nije uključen, pripremi poruku u programu za e-poštu.
   Prijava na događaj: ?d=oznaka u adresi bira događaj; CMS kaže koliko je mesta zauzeto (samo broj). --- */
(function () {
  var forme = document.querySelectorAll('form[data-obrazac]');
  if (!forme.length) return;
  var skr = document.querySelector('script[data-obrasci]');
  var OBRASCI = skr ? skr.getAttribute('data-obrasci') : '';
  var MEJL_OK = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  function ime(red) { return red.getAttribute('data-polje-ime') || ''; }
  function vrednost(red) {
    var tip = red.getAttribute('data-polje');
    if (tip === 'vise') return Array.prototype.map.call(red.querySelectorAll('input:checked'), function (k) { return k.value; }).join(', ');
    if (tip === 'saglasnost') return red.querySelector('input').checked ? 'Da' : '';
    var p = red.querySelector('input, select, textarea');
    if (tip === 'dogadjaj' && p.selectedIndex > 0) return p.options[p.selectedIndex].text;
    return p ? p.value.trim() : '';
  }
  forme.forEach(function (f) {
    var ucitano = Date.now(), blok = f.closest('[data-obrazac-blok]');
    var redovi = f.querySelectorAll('[data-polje]');
    var izbor = f.querySelector('[data-dogadjaj-izbor]');
    var zauzeto = {};
    /* Turnstile tek kad posetilac počne da popunjava (ne usporava učitavanje stranice) */
    f.addEventListener('focusin', function () { orsTurnstile(f); }, { once: true });
    function oznaci(red, los) {
      var p = red.querySelector('input:not([type="checkbox"]), select, textarea') || red;
      if (los) p.setAttribute('aria-invalid', 'true'); else p.removeAttribute('aria-invalid');
      var g = red.querySelector('.greska[id]'); if (g) g.hidden = !los;
    }
    function stanjeDogadjaja() {
      if (!izbor) return true;
      var o = izbor.options[izbor.selectedIndex], mesta = o && +o.getAttribute('data-mesta');
      var info = f.querySelector('[data-mesta]'), puno = f.querySelector('[data-popunjeno]');
      info.hidden = true; puno.hidden = true;
      if (!o || !o.value || !mesta) return true;
      var slobodno = mesta - (zauzeto[o.value] || 0);
      if (slobodno <= 0) { puno.hidden = false; return false; }
      if (o.value in zauzeto) { info.querySelector('[data-mesta-broj]').textContent = String(slobodno); info.hidden = false; }
      return true;
    }
    if (izbor) {
      var trazeno = (location.search.match(/[?&]d=([a-z0-9-]+)/) || [])[1];
      if (trazeno) for (var i = 0; i < izbor.options.length; i++) if (izbor.options[i].value === trazeno) izbor.selectedIndex = i;
      izbor.addEventListener('change', stanjeDogadjaja);
      var sa = Array.prototype.filter.call(izbor.options, function (o) { return o.getAttribute('data-mesta'); }).map(function (o) { return o.value; });
      if (OBRASCI && sa.length && window.fetch) {
        fetch(OBRASCI.replace(/\/prijava$/, '/zauzeto') + '?d=' + encodeURIComponent(sa.join(','))).then(function (o) { return o.ok ? o.json() : {}; })
          .then(function (o) { zauzeto = o.zauzeto || {}; stanjeDogadjaja(); }).catch(function () {});
      }
      if (izbor.options.length < 2) { /* nijedan događaj trenutno ne prima prijave */
        var nema = f.querySelector('[data-nema-dogadjaja]');
        if (nema) nema.hidden = false;
        f.querySelector('button[type="submit"]').disabled = true;
      }
    }
    /* dugme „Pitajte za ovaj paket“: izabere paket u obrascu */
    document.querySelectorAll('[data-izaberi]').forEach(function (a) {
      a.addEventListener('click', function () {
        var s = f.querySelector('select:not([data-dogadjaj-izbor])'), n = +a.getAttribute('data-izaberi');
        if (s && n > 0 && n < s.options.length) s.selectedIndex = n;
      });
    });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var greske = [];
      redovi.forEach(function (red) {
        var tip = red.getAttribute('data-polje'), v = vrednost(red);
        var los = red.hasAttribute('data-obavezno') && !v;
        if (!los && tip === 'eposta' && v && !MEJL_OK.test(v)) los = true;
        oznaci(red, los); if (los) greske.push(red);
      });
      var kg = f.querySelector('[data-kontakt-greska]');
      if (kg) {
        var kontakt = Array.prototype.some.call(redovi, function (r) { var t = r.getAttribute('data-polje'); return (t === 'eposta' || t === 'telefon') && vrednost(r); });
        kg.hidden = kontakt;
        if (!kontakt) f.querySelectorAll('[data-polje="eposta"] input, [data-polje="telefon"] input').forEach(function (p) { p.setAttribute('aria-invalid', 'true'); });
      }
      var dogOk = stanjeDogadjaja();
      var saz = f.querySelector('[data-greske]'), ul = saz.querySelector('ul');
      if (greske.length || (kg && !kg.hidden) || !dogOk) {
        ul.innerHTML = '';
        f.querySelectorAll('.greska:not([hidden])').forEach(function (g) {
          var red = g.closest('[data-polje]'), polje = red ? red.querySelector('input, select, textarea') : f.querySelector('[data-polje="eposta"] input, [data-polje="telefon"] input');
          var li = document.createElement('li'), a = document.createElement('a');
          a.href = '#' + (polje && polje.id ? polje.id : f.id); a.textContent = g.textContent;
          a.addEventListener('click', function (ev) { ev.preventDefault(); if (polje) polje.focus(); });
          li.appendChild(a); ul.appendChild(li);
        });
        saz.hidden = false; saz.focus(); return;
      }
      saz.hidden = true;
      var tekst = [];
      redovi.forEach(function (red) { var v = vrednost(red); if (v && red.getAttribute('data-polje') !== 'saglasnost') tekst.push(ime(red) + ': ' + v); });
      tekst = tekst.join('\n');
      var st = f.querySelector('[data-mejl-status]');
      function mejlom() {
        st.querySelector('[data-prijava-tekst]').value = tekst; st.hidden = false;
        location.href = 'mailto:' + f.getAttribute('data-mejl') + '?subject=' + encodeURIComponent(f.getAttribute('data-naslov-mejla')) + '&body=' + encodeURIComponent(tekst);
      }
      if (!OBRASCI || !window.fetch) { mejlom(); return; }
      var telo = new URLSearchParams();
      telo.append('_vrsta', f.getAttribute('data-obrazac')); telo.append('_pocetak', String(ucitano));
      telo.append('_web', (f.querySelector('[name="_web"]') || {}).value || ''); telo.append('_stranica', location.pathname);
      redovi.forEach(function (red) { var v = vrednost(red); if (v) telo.append(ime(red) || 'Polje', v); });
      if (izbor && izbor.value) {
        var o = izbor.options[izbor.selectedIndex];
        telo.append('_dogadjaj', o.value); telo.append('_naziv', o.text);
        if (o.getAttribute('data-mesta')) telo.append('_mesta', o.getAttribute('data-mesta'));
        if (o.getAttribute('data-rok')) telo.append('_rok', o.getAttribute('data-rok'));
        var br = f.querySelector('[data-polje="broj"] input'); telo.append('_osoba', String(Math.min(20, Math.max(1, parseInt(br && br.value, 10) || 1))));
      }
      var z = orsTurnstileZeton(f); if (z) telo.append('_turnstile', z);
      var b = f.querySelector('button[type="submit"]'); b.disabled = true;
      fetch(OBRASCI, { method: 'POST', body: telo }).then(function (o) {
        return o.json().catch(function () { return { ok: false }; });
      }).then(function (o) {
        if (o.greska === 'popunjeno' || o.greska === 'zatvoreno') {
          b.disabled = false; orsTurnstileIznova(f);
          if (o.greska === 'popunjeno' && izbor) { zauzeto[izbor.value] = +(izbor.options[izbor.selectedIndex].getAttribute('data-mesta') || 0); stanjeDogadjaja(); }
          var p = f.querySelector(o.greska === 'popunjeno' ? '[data-popunjeno]' : '[data-zatvoreno]'); p.hidden = false; p.setAttribute('tabindex', '-1'); p.focus();
          return;
        }
        if (!o.ok) throw new Error();
        var gotovo = blok ? blok.querySelector('[data-uspeh]') : null;
        f.hidden = true;
        if (gotovo) { gotovo.hidden = false; gotovo.focus(); }
      }).catch(function () { b.disabled = false; orsTurnstileIznova(f); mejlom(); });
    });
    var k = f.querySelector('[data-prijava-kopiraj]');
    if (k) k.addEventListener('click', function () {
      var t = f.querySelector('[data-prijava-tekst]'); t.select();
      var gotovo = function () { var s = k.textContent; k.textContent = k.getAttribute('data-gotovo'); setTimeout(function () { k.textContent = s; }, 2000); };
      if (navigator.clipboard) navigator.clipboard.writeText(t.value).then(gotovo, function () { document.execCommand('copy'); gotovo(); });
      else { document.execCommand('copy'); gotovo(); }
    });
  });
})();

/* dugme za štampu (lista za pregled, listići) */
document.querySelectorAll('[data-stampaj]').forEach(function (b) {
  b.addEventListener('click', function () { window.print(); });
});

/* Zajednički alati za čitanje glasom uređaja: izbor glasa i izgovor (koriste ih „Čitaj naglas“ za celu stranicu i meni za označeni tekst) */
var orsGovor = (function () {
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
  return { jezik: jezik, osnovni: osnovni, glas: glas, izgovor: izgovor, sacekaj: sacekajGlasove,
    ima: 'speechSynthesis' in window && typeof SpeechSynthesisUtterance !== 'undefined',
    brzina: function () { var b = null; try { b = parseFloat(localStorage.getItem('ors-brzina')); } catch (e) {} return [0.75, 0.95, 1.2].indexOf(b) >= 0 ? b : 0.95; } };
})();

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
  if (!('speechSynthesis' in window) || typeof SpeechSynthesisUtterance === 'undefined') { dugme.classList.add('citaj-nema'); return; }
  var jezik = orsGovor.jezik, osnovni = orsGovor.osnovni, glas = orsGovor.glas, izgovor = orsGovor.izgovor, sacekajGlasove = orsGovor.sacekaj;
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

/* Meni za označeni tekst: kad posetilac označi tekst u sadržaju (<main>), pojavi se traka
   Čitaj naglas · Kopiraj · Podeli · Pretraži (components/selection-menu.css).
   - Čitaj naglas: glasom uređaja (orsGovor), samo označeni deo; dugme postaje „Zaustavi“. Celu stranicu i dalje čita dugme na vrhu teksta.
   - Kopiraj: označeni tekst u ostavu (clipboard).
   - Podeli: link koji otvara stranicu baš na označenom delu i ističe ga (#:~:text=…); telefon nudi deljenje, računar kopira link.
   - Pretraži: otvara pretragu sajta (Ctrl/Cmd+K) sa označenim rečima.
   Tasterom Tab fokus ulazi u traku, strelice levo/desno idu po dugmadima, Esc zatvara. Ništa se ne šalje nikome. */
(function () {
  var main = document.querySelector('main');
  if (!main || !window.getSelection) return;
  var lang = document.documentElement.lang, en = lang === 'en', cir = lang === 'sr-Cyrl';
  function t(l, c, e) { return en ? e : cir ? c : l; }
  var IK = {
    citaj: '<path d="M7.563 2.069A.75.75 0 0 1 8 2.75v10.5a.751.751 0 0 1-1.238.57L3.472 11H1.75A1.75 1.75 0 0 1 0 9.25v-2.5C0 5.784.784 5 1.75 5h1.723l3.289-2.82a.75.75 0 0 1 .801-.111ZM6.5 4.38 4.238 6.319a.748.748 0 0 1-.488.181h-2a.25.25 0 0 0-.25.25v2.5c0 .138.112.25.25.25h2c.179 0 .352.064.488.18L6.5 11.62Zm6.096-2.038a.75.75 0 0 1 1.06 0 8 8 0 0 1 0 11.314.751.751 0 0 1-1.042-.018.751.751 0 0 1-.018-1.042 6.5 6.5 0 0 0 0-9.193.75.75 0 0 1 0-1.06Zm-1.06 2.121-.001.001a5 5 0 0 1 0 7.07.749.749 0 0 1-1.275-.326.749.749 0 0 1 .215-.734 3.5 3.5 0 0 0 0-4.95.75.75 0 1 1 1.061-1.061Z"/>',
    stop: '<path d="M5.75 4h4.5c.966 0 1.75.784 1.75 1.75v4.5A1.75 1.75 0 0 1 10.25 12h-4.5A1.75 1.75 0 0 1 4 10.25v-4.5C4 4.784 4.784 4 5.75 4Z"/>',
    kopiraj: '<path d="M0 6.75C0 5.784.784 5 1.75 5h1.5a.75.75 0 0 1 0 1.5h-1.5a.25.25 0 0 0-.25.25v7.5c0 .138.112.25.25.25h7.5a.25.25 0 0 0 .25-.25v-1.5a.75.75 0 0 1 1.5 0v1.5A1.75 1.75 0 0 1 9.25 16h-7.5A1.75 1.75 0 0 1 0 14.25Z"/><path d="M5 1.75C5 .784 5.784 0 6.75 0h7.5C15.216 0 16 .784 16 1.75v7.5A1.75 1.75 0 0 1 14.25 11h-7.5A1.75 1.75 0 0 1 5 9.25Zm1.75-.25a.25.25 0 0 0-.25.25v7.5c0 .138.112.25.25.25h7.5a.25.25 0 0 0 .25-.25v-7.5a.25.25 0 0 0-.25-.25Z"/>',
    podeli: '<path d="M15 3a3 3 0 0 1-5.175 2.066l-3.92 2.179a2.994 2.994 0 0 1 0 1.51l3.92 2.179a3 3 0 1 1-.73 1.31l-3.92-2.178a3 3 0 1 1 0-4.133l3.92-2.178A3 3 0 1 1 15 3Zm-1.5 10a1.5 1.5 0 1 0-3.001.001A1.5 1.5 0 0 0 13.5 13Zm-9-5a1.5 1.5 0 1 0-3.001.001A1.5 1.5 0 0 0 4.5 8Zm9-5a1.5 1.5 0 1 0-3.001.001A1.5 1.5 0 0 0 13.5 3Z"/>',
    trazi: '<path d="M10.68 11.74a6 6 0 0 1-7.922-8.982 6 6 0 0 1 8.982 7.922l3.04 3.04a.749.749 0 0 1-.326 1.275.749.749 0 0 1-.734-.215ZM11.5 7a4.499 4.499 0 1 0-8.997 0A4.499 4.499 0 0 0 11.5 7Z"/>'
  };
  function svg(p) { return '<svg aria-hidden="true" focusable="false" viewBox="0 0 16 16" fill="currentColor">' + p + '</svg>'; }
  var NAT = {
    citaj: t('Čitaj naglas', 'Читај наглас', 'Read aloud'), stop: t('Zaustavi', 'Заустави', 'Stop'),
    kopiraj: t('Kopiraj', 'Копирај', 'Copy'), podeli: t('Podeli', 'Подели', 'Share'), trazi: t('Pretraži', 'Претражи', 'Search')
  };
  var meni = document.createElement('div');
  meni.className = 'izbor-meni'; meni.hidden = true;
  meni.setAttribute('role', 'toolbar'); meni.setAttribute('aria-label', t('Označeni tekst', 'Означени текст', 'Selected text'));
  meni.setAttribute('data-notr', ''); meni.setAttribute('data-lenis-prevent', '');
  function dugme(k) {
    var b = document.createElement('button'); b.type = 'button'; b.setAttribute('data-izbor', k); b.tabIndex = -1;
    b.innerHTML = svg(IK[k]) + '<span>' + NAT[k] + '</span>'; meni.appendChild(b); return b;
  }
  var govor = window.orsGovor && orsGovor.ima ? orsGovor : null;
  var bCitaj = govor ? dugme('citaj') : null;
  if (bCitaj) bCitaj.setAttribute('aria-pressed', 'false');
  dugme('kopiraj'); dugme('podeli');
  if (window.orsOtvoriPretragu) dugme('trazi');
  meni.firstChild.tabIndex = 0;
  document.body.appendChild(meni);

  var dodir = window.matchMedia && matchMedia('(pointer: coarse)').matches;
  var izabrano = '', celeReci = '', opseg = null, cita = false, krug = 0, povratak = null, odlozeno = 0;

  /* Važi samo oznaka u sadržaju stranice, a ne u poljima, meniju, pretrazi i dijalozima */
  function trenutno() {
    var s = getSelection();
    if (!s || s.isCollapsed || !s.rangeCount) return null;
    var r = s.getRangeAt(0), c = r.commonAncestorContainer;
    var el = c.nodeType === 1 ? c : c.parentElement;
    if (!el || !main.contains(el) || el.closest('input, textarea, select, [contenteditable], dialog, .izbor-meni, [data-bez-izbor-menija]')) return null;
    var txt = s.toString().replace(/\s+/g, ' ').trim();
    if (txt.length < 2) return null;
    return { r: r, txt: txt };
  }
  function postavi() {
    if (!opseg) return;
    var rects = opseg.getClientRects(); if (!rects.length) return;
    var prvi = rects[0], posl = rects[rects.length - 1];
    for (var i = 0; i < rects.length && !prvi.width; i++) prvi = rects[i];
    var w = meni.offsetWidth, h = meni.offsetHeight, vw = document.documentElement.clientWidth;
    var zag = document.querySelector('header.zaglavlje'), vrh = zag ? Math.max(0, zag.getBoundingClientRect().bottom) : 0;
    var gore = prvi.top - h - 10, dole = posl.bottom + (dodir ? 18 : 10), y, sidro;
    /* računar: iznad oznake; telefon: ispod, jer telefon iznad pokazuje svoj meni */
    if (dodir) { y = dole + h > window.innerHeight - 8 && gore > vrh + 8 ? gore : dole; }
    else { y = gore > vrh + 8 ? gore : dole; }
    sidro = y === gore ? prvi : posl;
    var x = Math.min(Math.max(8, sidro.left + sidro.width / 2 - w / 2), vw - w - 8);
    meni.style.transform = 'translate(' + Math.round(x + window.scrollX) + 'px,' + Math.round(y + window.scrollY) + 'px)';
  }
  /* Oznaka često počne ili se završi usred reči; link do dela i pretraga traže cele reči, pa se odsečene reči izostave */
  var SLOVO = /[0-9A-Za-zÀ-žА-яЀ-ӿ]/;
  function ceoTekst(r, txt) {
    var reci = txt.split(' ');
    function slovoNa(n, k) { return n && n.nodeType === 3 && k >= 0 && k < n.textContent.length && SLOVO.test(n.textContent.charAt(k)); }
    if (reci.length > 1 && slovoNa(r.startContainer, r.startOffset - 1)) reci.shift();
    if (reci.length > 1 && slovoNa(r.endContainer, r.endOffset)) reci.pop();
    return reci.join(' ');
  }
  function prikazi() {
    var z = trenutno();
    if (!z) { if (!cita) sakrij(); return; }
    izabrano = z.txt; opseg = z.r.cloneRange(); celeReci = ceoTekst(z.r, z.txt);
    meni.hidden = false; postavi();
  }
  function sakrij() {
    if (meni.hidden) return;
    if (meni.contains(document.activeElement)) vratiFokus();
    meni.hidden = true; opseg = null;
  }
  function vratiFokus() { var p = povratak; povratak = null; if (p && p.focus && document.contains(p)) p.focus(); else if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); }

  /* Kada se meni pojavljuje: posle puštanja miša, posle Shift+strelica, a na telefonu kad se oznaka smiri */
  document.addEventListener('pointerup', function (e) {
    if (meni.contains(e.target)) return;
    setTimeout(prikazi, 10);
  });
  document.addEventListener('keyup', function (e) {
    if (e.shiftKey || /^(Shift|Arrow|Home|End)/.test(e.key) || ((e.ctrlKey || e.metaKey) && (e.key === 'a' || e.key === 'A'))) {
      if (!meni.contains(document.activeElement)) prikazi();
    }
  });
  document.addEventListener('selectionchange', function () {
    clearTimeout(odlozeno);
    var z = trenutno();
    if (!z) { if (!cita && !meni.contains(document.activeElement)) sakrij(); return; }
    if (dodir) odlozeno = setTimeout(prikazi, 450);
    else if (!meni.hidden) { opseg = z.r.cloneRange(); izabrano = z.txt; celeReci = ceoTekst(z.r, z.txt); postavi(); }
  });
  window.addEventListener('resize', function () { if (!meni.hidden) postavi(); });

  /* Tastatura: Tab ulazi u traku dok je oznaka aktivna; u traci strelice, Home/End; Esc i Tab izlaze */
  document.addEventListener('keydown', function (e) {
    if (meni.hidden) return;
    var u = meni.contains(document.activeElement);
    if (!u && e.key === 'Tab' && !e.shiftKey && !e.altKey && !e.ctrlKey && !e.metaKey) {
      var a = document.activeElement;
      if (a && a.matches && a.matches('input, textarea, select')) return;
      e.preventDefault(); povratak = a; (meni.querySelector('[tabindex="0"]') || meni.firstChild).focus(); return;
    }
    if (e.key === 'Escape') { e.preventDefault(); if (cita) stani(); sakrij(); vratiFokus(); return; }
    if (!u) return;
    var d = Array.prototype.slice.call(meni.querySelectorAll('button')), i = d.indexOf(document.activeElement), n = -1;
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') n = (i + 1) % d.length;
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') n = (i - 1 + d.length) % d.length;
    else if (e.key === 'Home') n = 0; else if (e.key === 'End') n = d.length - 1;
    else if (e.key === 'Tab') { e.preventDefault(); sakrij(); vratiFokus(); return; }
    if (n >= 0) { e.preventDefault(); d.forEach(function (b, k) { b.tabIndex = k === n ? 0 : -1; }); d[n].focus(); }
  });
  /* Klik na dugme ne sme da poništi oznaku */
  meni.addEventListener('mousedown', function (e) { e.preventDefault(); });

  function poruka(vrsta, tekst) { if (window.orsBaner) orsBaner({ vrsta: vrsta, tekst: tekst }); }
  function kopirajTekst(s, gotovo) {
    function staro() {
      var ta = document.createElement('textarea'); ta.value = s; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); var ok = false; try { ok = document.execCommand('copy'); } catch (x) {}
      ta.remove(); gotovo(ok);
    }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(s).then(function () { gotovo(true); }, staro);
    else staro();
  }
  /* Link do označenog dela (Text Fragments): duži tekst se zadaje početkom i krajem */
  function linkDoDela(s) {
    var enc = function (x) { return encodeURIComponent(x).replace(/-/g, '%2D').replace(/,/g, '%2C'); };
    var reci = s.split(' '), frag;
    if (reci.length <= 10 && s.length <= 120) frag = enc(s);
    else frag = enc(reci.slice(0, 5).join(' ')) + ',' + enc(reci.slice(-5).join(' '));
    return location.href.split('#')[0] + '#:~:text=' + frag;
  }

  /* Čitanje označenog teksta: rečenicu po rečenicu (duži iskaz Chrome ume da prekine posle ~15 s) */
  function delovi(s) {
    var r = s.match(/[^.!?…]+[.!?…]*[»“”"')\]]*\s*/g) || [s], out = [];
    r.forEach(function (x) {
      x = x.trim(); if (!x) return;
      while (x.length > 220) { var k = x.lastIndexOf(' ', 220); if (k < 80) k = 220; out.push(x.slice(0, k)); x = x.slice(k).trim(); }
      if (x) out.push(x);
    });
    return out;
  }
  function stanje(da) {
    cita = da; if (!bCitaj) return;
    bCitaj.setAttribute('aria-pressed', da ? 'true' : 'false');
    bCitaj.innerHTML = svg(da ? IK.stop : IK.citaj) + '<span>' + (da ? NAT.stop : NAT.citaj) + '</span>';
  }
  function stani() { krug++; speechSynthesis.cancel(); stanje(false); }
  function citaj() {
    /* zaustavi čitanje cele stranice (glas ili snimak), da se dva čitanja ne preklope */
    var celo = document.querySelector('[data-citaj][aria-pressed="true"]'); if (celo) celo.click();
    var tekst = izabrano; speechSynthesis.cancel();
    govor.sacekaj(function () {
      var g = govor.glas();
      if (!g && govor.osnovni === 'sr') {
        poruka('upozorenje', t('Ovaj uređaj nema srpski, hrvatski ni bosanski glas. U podešavanjima telefona ili računara (Pristupačnost, Izgovor ili Glas) preuzmite srpski ili hrvatski glas, pa pokušajte ponovo.',
          'Овај уређај нема српски, хрватски ни босански глас. У подешавањима телефона или рачунара (Приступачност, Изговор или Глас) преузмите српски или хрватски глас, па покушајте поново.', ''));
        return;
      }
      var red = delovi(tekst), i = 0, moj = ++krug;
      stanje(true);
      (function sledeci() {
        if (moj !== krug) return;
        if (i >= red.length) { stanje(false); if (!trenutno()) sakrij(); return; }
        var u = new SpeechSynthesisUtterance(govor.izgovor(red[i++], g));
        u.lang = g ? g.lang : govor.jezik; if (g) u.voice = g; u.rate = govor.brzina();
        u.onend = sledeci;
        u.onerror = function (e) { if (e.error !== 'interrupted' && e.error !== 'canceled') sledeci(); };
        speechSynthesis.speak(u);
      })();
    });
  }

  meni.addEventListener('click', function (e) {
    var b = e.target.closest('[data-izbor]'); if (!b || !izabrano) return;
    var k = b.getAttribute('data-izbor');
    if (k === 'citaj') { if (cita) stani(); else citaj(); return; }
    if (k === 'kopiraj') {
      kopirajTekst(izabrano, function (ok) {
        poruka(ok ? 'uspeh' : 'greska', ok ? t('Tekst je kopiran.', 'Текст је копиран.', 'Text copied.')
          : t('Kopiranje nije uspelo. Pritisnite Ctrl+C (na Mac-u ⌘C).', 'Копирање није успело. Притисните Ctrl+C (на Mac-у ⌘C).', 'Copying failed. Press Ctrl+C (⌘C on a Mac).'));
      });
      return;
    }
    if (k === 'podeli') {
      var url = linkDoDela(celeReci || izabrano), kratko = izabrano.length > 200 ? izabrano.slice(0, 197).replace(/\s+\S*$/, '') + '…' : izabrano;
      if (dodir && navigator.share) { navigator.share({ title: document.title, text: (en ? '"' : '„') + kratko + (en ? '"' : '“'), url: url }).catch(function () {}); return; }
      kopirajTekst(url, function (ok) {
        poruka(ok ? 'uspeh' : 'greska', ok ? t('Link do označenog dela je kopiran. Ko ga otvori, stranica se otvara baš na tom delu.', 'Линк до означеног дела је копиран. Ко га отвори, страница се отвара баш на том делу.', 'Link to the selected part copied. It opens the page right at that part.')
          : t('Kopiranje linka nije uspelo.', 'Копирање линка није успело.', 'Copying the link failed.'));
      });
      return;
    }
    if (k === 'trazi') {
      var q = (celeReci || izabrano).split(' ').slice(0, 8).join(' ').slice(0, 80).replace(/[.,;:!?…„“”"«»()]+$/g, '');
      if (cita) stani();
      sakrij(); povratak = null; orsOtvoriPretragu(q);
    }
  });
  window.addEventListener('pagehide', function () { if (cita) stani(); });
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

  /* Važni datumi: sledeća tri od današnjeg dana (build ih je poređao po danu objave) */
  document.querySelectorAll('[data-sledeci]').forEach(function (ul) {
    var t = new Date(), danas = ('0' + (t.getMonth() + 1)).slice(-2) + '-' + ('0' + t.getDate()).slice(-2), n = +ul.getAttribute('data-sledeci');
    var stavke = Array.prototype.slice.call(ul.children);
    var kljuc = function (li) { var m = li.getAttribute('data-md'); return (m < danas ? '1' : '0') + m; };
    var red = stavke.slice().sort(function (a, b) { return kljuc(a) < kljuc(b) ? -1 : 1; });
    if (red[0] === stavke[0]) return;
    red.forEach(function (li, i) { li.hidden = i >= n; ul.appendChild(li); });
  });

  /* „Moja bolest“: izbor ostaje u pregledaču (ors-bolest), nikome se ne šalje. „Promenite izbor“ ga briše. */
  var forma = document.querySelector('[data-moja-bolest]');
  if (!forma) return;
  var KLJUC = 'ors-bolest', izbor = forma.querySelector('select');
  function okvir(v) { return /^[a-z-]+$/.test(v || '') ? document.querySelector('.moja-bolest[data-bolest="' + v + '"]') : null; }
  function prikazi(v) {
    document.querySelectorAll('.moja-bolest').forEach(function (o) { o.hidden = o.getAttribute('data-bolest') !== v; });
    forma.hidden = !!v;
  }
  var ranije = null; try { ranije = localStorage.getItem(KLJUC); } catch (e) {}
  if (okvir(ranije)) prikazi(ranije);
  forma.addEventListener('submit', function (e) {
    var o = okvir(izbor.value);
    e.preventDefault();
    if (!o) { izbor.focus(); return; }
    try { localStorage.setItem(KLJUC, izbor.value); } catch (x) {}
    prikazi(izbor.value); o.querySelector('h3').focus();
  });
  document.querySelectorAll('[data-mb-promeni]').forEach(function (b) {
    b.addEventListener('click', function () {
      try { localStorage.removeItem(KLJUC); } catch (x) {}
      prikazi(''); izbor.value = ''; izbor.focus();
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

/* Galerija: filteri arhive po godini i vrsti događaja. Bez JavaScript-a filteri su skriveni, a vidi se sve.
   Adresa galerija.html?godina=2024&vrsta=dan otvara već filtrirano (linkovi sa stranice događaja). */
(function () {
  var okvir = document.querySelector('[data-gal-filteri]'); if (!okvir) return;
  var arhiva = okvir.closest('.gal-arhiva');
  var godine = Array.prototype.slice.call(arhiva.querySelectorAll('.gal-godina'));
  var stavke = Array.prototype.slice.call(arhiva.querySelectorAll('.gal-mreza > li'));
  var stanjeEl = okvir.querySelector('[data-gf-stanje]');
  var prazno = arhiva.querySelector('[data-gf-prazno]');
  var jezik = document.documentElement.lang;
  var izbor = { godina: '', vrsta: '' };
  var url = new URLSearchParams(location.search);
  ['godina', 'vrsta'].forEach(function (k) {
    var v = url.get(k) || '';
    if (v && okvir.querySelector('[data-gf-' + k + '="' + v.replace(/[^a-z0-9-]/gi, '') + '"]')) izbor[k] = v;
  });
  function primeni(najavi) {
    var n = 0;
    stavke.forEach(function (li) {
      var ok = (!izbor.godina || li.getAttribute('data-godina') === izbor.godina) && (!izbor.vrsta || li.getAttribute('data-vrsta') === izbor.vrsta);
      li.hidden = !ok; if (ok) n++;
    });
    godine.forEach(function (g) {
      var k = g.querySelectorAll('.gal-mreza > li:not([hidden])').length, b = g.querySelector('.gal-godina-broj');
      g.hidden = !k;
      if (b) b.textContent = k + ' ' + (jezik === 'en' ? (k === 1 ? 'event' : 'events') : ((k % 10 === 1 && k % 100 !== 11) ? (jezik === 'sr-Cyrl' ? 'догађај' : 'događaj') : (jezik === 'sr-Cyrl' ? 'догађаја' : 'događaja')));
    });
    ['godina', 'vrsta'].forEach(function (k) {
      okvir.querySelectorAll('[data-gf-' + k + ']').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-gf-' + k) === izbor[k] ? 'true' : 'false'); });
    });
    if (prazno) prazno.hidden = n > 0;
    if (stanjeEl && najavi) stanjeEl.textContent = (jezik === 'en' ? 'Events shown: ' : (jezik === 'sr-Cyrl' ? 'Приказано догађаја: ' : 'Prikazano događaja: ')) + n;
    if (history.replaceState) {
      var q = new URLSearchParams(location.search);
      ['godina', 'vrsta'].forEach(function (k) { if (izbor[k]) q.set(k, izbor[k]); else q.delete(k); });
      var s = q.toString();
      history.replaceState(history.state, '', location.pathname + (s ? '?' + s : '') + location.hash);
    }
  }
  okvir.addEventListener('click', function (e) {
    var b = e.target.closest('.filter-cip'); if (!b) return;
    var k = b.hasAttribute('data-gf-godina') ? 'godina' : 'vrsta';
    izbor[k] = b.getAttribute('data-gf-' + k);
    primeni(true);
  });
  if (prazno) prazno.querySelector('[data-gf-ponisti]').addEventListener('click', function () {
    izbor.godina = ''; izbor.vrsta = ''; primeni(true);
    var prvi = okvir.querySelector('.filter-cip'); if (prvi) prvi.focus();
  });
  okvir.hidden = false;
  primeni(false);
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

/* --- Prijava problema sa pristupačnošću: kratak obrazac u prozoru; ide u CMS (Prijave sa sajta), a ako slanje ne uspe, otvara mejl --- */
(function () {
  var d = document.getElementById('prijava-prozor');
  if (!d || typeof d.showModal !== 'function') return;
  var f = d.querySelector('form'), opis = d.querySelector('#pp-opis'), mejl = d.querySelector('#pp-mejl'), st = d.querySelector('.obrazac-status');
  var lang = document.documentElement.lang, en = lang === 'en', cir = lang === 'sr-Cyrl';
  var skr = document.querySelector('script[data-obrasci]'), OBRASCI = skr ? skr.getAttribute('data-obrasci') : '';
  var otvoreno = 0, vratiNa = null, link = null;
  /* bez JavaScript-a ovo je mejl-link; kad dijalog radi, postaje pravo dugme (Gestalt/ARIA: nativni <button>, ne link koji otvara prozor) */
  document.querySelectorAll('a[data-prijava-problem]').forEach(function (a) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = a.className + ' link-dugme'; b.innerHTML = a.innerHTML;
    b.setAttribute('data-prijava-problem', ''); b.setAttribute('aria-haspopup', 'dialog');
    a.parentNode.replaceChild(b, a);
  });
  document.querySelectorAll('[data-prijava-problem]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault(); link = a; vratiNa = document.activeElement;
      var prikaz = a.closest('dialog'); if (prikaz && prikaz !== d && prikaz.open) prikaz.close();
      f.hidden = false; st.hidden = true; otvoreno = Date.now();
      orsTurnstile(f); d.showModal(); opis.focus();
    });
  });
  d.querySelector('[data-zatvori]').addEventListener('click', function () { d.close(); });
  d.addEventListener('close', function () { if (vratiNa && document.contains(vratiNa) && vratiNa.offsetParent) vratiNa.focus(); else if (link && link.offsetParent) link.focus(); });
  d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
  function oznaci(p, g, los) { if (los) p.setAttribute('aria-invalid', 'true'); else p.removeAttribute('aria-invalid'); document.getElementById(g).hidden = !los; }
  function poruka(t) { st.textContent = t; st.hidden = false; st.focus(); }
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var prazno = !opis.value.trim(), losMejl = mejl.value.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mejl.value.trim());
    oznaci(opis, 'pp-g-opis', prazno); oznaci(mejl, 'pp-g-mejl', losMejl);
    if (prazno) { opis.focus(); return; } if (losMejl) { mejl.focus(); return; }
    var mailto = link ? link.href : 'mailto:udruzenje@ors.rs';
    var posaljiMejlom = function () {
      location.href = mailto.replace(/body=[^&]*/, 'body=' + encodeURIComponent((en ? 'Page: ' : cir ? 'Страница: ' : 'Stranica: ') + location.href + '\n\n' + opis.value.trim()));
      poruka(en ? 'Your email program should open with the message. If it does not, write to udruzenje@ors.rs.' : cir ? 'Требало би да се отвори програм за е-пошту са поруком. Ако се не отвори, пишите на udruzenje@ors.rs.' : 'Trebalo bi da se otvori program za e-poštu sa porukom. Ako se ne otvori, pišite na udruzenje@ors.rs.');
    };
    if (!OBRASCI || !window.fetch) { posaljiMejlom(); return; }
    var telo = new URLSearchParams();
    telo.append('_vrsta', 'problem'); telo.append('_pocetak', String(otvoreno)); telo.append('_web', '');
    telo.append('_stranica', location.pathname);
    var z = orsTurnstileZeton(f); if (z) telo.append('_turnstile', z);
    telo.append('Opis', opis.value.trim()); if (mejl.value.trim()) telo.append('E-pošta', mejl.value.trim());
    telo.append('Stranica', location.href.split('#')[0]);
    var b = f.querySelector('button[type="submit"]'); b.disabled = true;
    fetch(OBRASCI, { method: 'POST', body: telo }).then(function (o) { return o.ok ? o.json() : { ok: false }; }).then(function (o) {
      if (!o.ok) throw new Error();
      b.disabled = false; opis.value = ''; mejl.value = '';
      poruka(en ? 'Thank you. The message has been sent.' : cir ? 'Хвала. Порука је послата.' : 'Hvala. Poruka je poslata.');
    }).catch(function () { b.disabled = false; orsTurnstileIznova(f); posaljiMejlom(); });
  });
})();

/* Stranica komponente.html: dugmad koja prikazuju pravo plutajuće obaveštenje */
document.querySelectorAll('[data-tost-primer]').forEach(function (b) {
  b.addEventListener('click', function () {
    var v = b.getAttribute('data-tost-primer'), p = document.querySelector('.tost-primer .tost-' + v + ' .tost-tekst');
    orsBaner({ vrsta: v, izvor: p, povratak: b });
  });
});

/* --- Mesečni bilten: prijava (podnožje i stranica bilten.html) i stranice za potvrdu i odjavu.
   Šalje samo adresu i pismo stranice u CMS (ors-bilten); CMS šalje mejl za potvrdu (dvostruka potvrda, GDPR/ZZPL).
   Token iz mejla je u delu adrese posle # (ne šalje se serveru sajta ni u Referer), a posle čitanja se briše iz adrese. --- */
(function () {
  var skr = document.querySelector('script[data-obrasci]');
  var API = skr ? skr.getAttribute('data-obrasci').replace(/ors-obrasci\/prijava$/, 'ors-bilten/') : '';
  var lang = document.documentElement.lang, jezik = lang === 'en' ? 'en' : lang === 'sr-Cyrl' ? 'cir' : 'sr';
  var ucitano = Date.now();
  /* ishod na stranicama potvrde i odjave: ostaje na mestu (to je sadržaj stranice), boja po vrsti */
  function prikazi(okvir, st, kljuc, vrsta) {
    var izvor = okvir.querySelector('[data-bilten-poruka="' + kljuc + '"]');
    st.innerHTML = izvor ? izvor.innerHTML : ''; st.setAttribute('data-vrsta', vrsta || 'info'); st.hidden = false; st.focus();
  }
  var EPOSTA = /^[^\s@]+@[^\s@.]+(\.[^\s@.]+)*\.[^\s@.]{2,}$/;
  /* česte greške u kucanju domena; predlog se nudi jednom, a drugi klik na Prijavite se šalje adresu kako je upisana */
  var DOMENI = { 'gmial.com': 'gmail.com', 'gmai.com': 'gmail.com', 'gmal.com': 'gmail.com', 'gamil.com': 'gmail.com', 'gnail.com': 'gmail.com',
    'gmail.co': 'gmail.com', 'gmail.con': 'gmail.com', 'gmail.cm': 'gmail.com', 'gmail.rs': 'gmail.com', 'gmaill.com': 'gmail.com',
    'yaho.com': 'yahoo.com', 'yahoo.co': 'yahoo.com', 'yahoo.con': 'yahoo.com', 'hotmial.com': 'hotmail.com', 'hotmail.co': 'hotmail.com',
    'hotmal.com': 'hotmail.com', 'outlok.com': 'outlook.com', 'outlook.co': 'outlook.com', 'iclod.com': 'icloud.com', 'icloud.co': 'icloud.com',
    'eunet.com': 'eunet.rs', 'open.telekom.com': 'open.telekom.rs', 'mts.com': 'mts.rs', 'sbb.com': 'sbb.rs' };
  function predlogZa(adresa) {
    var i = adresa.lastIndexOf('@'), d = adresa.slice(i + 1).toLowerCase();
    return i > 0 && DOMENI[d] ? adresa.slice(0, i + 1) + DOMENI[d] : '';
  }
  document.querySelectorAll('form[data-bilten]').forEach(function (f) {
    var polje = f.querySelector('input[type="email"]'), b = f.querySelector('button[type="submit"]');
    var predlog = f.querySelector('.bilten-predlog'), predlogAdresa = f.querySelector('[data-predlog-adresa]');
    var salje = false, pokusano = false, ponudjeno = '';
    function poruka(kljuc) { return f.querySelector('[data-bilten-poruka="' + kljuc + '"]'); }
    function baner(vrsta, kljuc) { orsBaner({ vrsta: vrsta, izvor: poruka(kljuc), povratak: polje }); }
    /* greška ispod polja: prazno ili neispravno (null skida grešku) */
    var redGreske = f.querySelector('.greska'), opis = f.querySelector('.bilten-opis');
    /* opis polja: samo ono što se vidi (sakriveni tekst iz aria-describedby čitač bi ipak pročitao) */
    function opisi() {
      var ids = [];
      if (polje.getAttribute('aria-invalid') === 'true') ids.push(redGreske.id);
      if (predlog && !predlog.hidden) ids.push(predlog.id);
      ids.push(opis.id);
      polje.setAttribute('aria-describedby', ids.join(' '));
    }
    function greska(vrsta) {
      f.querySelectorAll('[data-greska]').forEach(function (g) { g.hidden = g.getAttribute('data-greska') !== vrsta; });
      if (vrsta) polje.setAttribute('aria-invalid', 'true'); else polje.removeAttribute('aria-invalid');
      opisi();
    }
    function sakrijPredlog() { if (predlog && !predlog.hidden) { predlog.hidden = true; opisi(); } }
    function proveri(adresa) { return !adresa ? 'prazno' : adresa.length > 254 || !EPOSTA.test(adresa) ? 'neispravno' : null; }
    function stanje(da) {
      salje = da;
      /* aria-disabled umesto disabled: dugme ne gubi fokus tokom slanja, a drugi klik se ne šalje */
      if (da) { b.setAttribute('aria-busy', 'true'); b.setAttribute('aria-disabled', 'true'); }
      else { b.removeAttribute('aria-busy'); b.removeAttribute('aria-disabled'); }
      polje.readOnly = da;
    }
    /* posle prvog pokušaja greška se osvežava dok osoba kuca, i nestaje čim je adresa ispravna */
    polje.addEventListener('input', function () {
      if (pokusano) greska(proveri(polje.value.trim()));
      if (polje.value.trim() !== ponudjeno.orig) sakrijPredlog();
    });
    polje.addEventListener('blur', function () {
      var v = polje.value.trim();
      if (v && pokusano) greska(proveri(v));
    });
    var primeni = f.querySelector('[data-predlog-primeni]');
    if (primeni) primeni.addEventListener('click', function () {
      polje.value = ponudjeno.novo; sakrijPredlog(); greska(null); polje.focus();
    });
    /* Turnstile se učitava tek kad posetilac krene da piše (obrazac je u podnožju svake stranice) */
    f.addEventListener('focusin', function () { orsTurnstile(f); });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      if (salje) return;
      pokusano = true;
      var adresa = polje.value.trim();
      polje.value = adresa;
      var los = proveri(adresa);
      greska(los);
      if (los) { polje.focus(); return; }
      var novo = predlogZa(adresa);
      if (novo && predlog && ponudjeno.orig !== adresa) {
        ponudjeno = { orig: adresa, novo: novo };
        predlogAdresa.textContent = novo; predlog.hidden = false; opisi(); primeni.focus(); return;
      }
      sakrijPredlog();
      if (!API || !window.fetch) {
        location.href = 'mailto:udruzenje@ors.rs?subject=' + encodeURIComponent('Prijava na bilten') + '&body=' + encodeURIComponent('Molim da me prijavite na mesečni bilten ORS-a: ' + adresa);
        baner('info', 'mejl'); return;
      }
      if (navigator.onLine === false) { baner('greska', 'mreza'); return; }
      var telo = new URLSearchParams();
      telo.append('eposta', adresa); telo.append('jezik', jezik);
      telo.append('_web', f.querySelector('input[name="_web"]').value); telo.append('_pocetak', String(ucitano));
      telo.append('_stranica', location.pathname);
      var z = orsTurnstileZeton(f); if (z) telo.append('_turnstile', z);
      stanje(true);
      /* posle 20 s odustaje, da dugme ne ostane zauvek u slanju */
      var prekid = window.AbortController ? new AbortController() : null;
      var rok = setTimeout(function () { if (prekid) prekid.abort(); }, 20000);
      fetch(API + 'prijava', { method: 'POST', body: telo, signal: prekid ? prekid.signal : undefined })
        .then(function (o) { return o.json().catch(function () { return { ok: false, status: o.status }; }); })
        .then(function (o) {
          clearTimeout(rok); stanje(false);
          if (o.ok) { polje.value = ''; pokusano = false; ponudjeno = ''; greska(null); baner('uspeh', 'poslato'); return; }
          if (o.greska === 'eposta') { greska('neispravno'); polje.focus(); return; }
          orsTurnstileIznova(f);
          baner('greska', o.greska === 'previse' ? 'previse' : o.greska === 'mejl' ? 'mejl-nije-poslat' : o.greska === 'turnstile' ? 'zastita' : 'greska');
        })
        /* fetch pada i kad CMS ne odgovori (ili odgovori bez dozvole za ovaj sajt): bez interneta je posebna poruka */
        .catch(function () { clearTimeout(rok); stanje(false); orsTurnstileIznova(f); baner('greska', navigator.onLine === false ? 'mreza' : 'greska'); });
    });
  });

  var okvir = document.querySelector('[data-bilten-akcija]');
  if (!okvir) return;
  var akcija = okvir.getAttribute('data-bilten-akcija'), st = okvir.querySelector('.bilten-status');
  var korak = okvir.querySelector('[data-korak="pitanje"]'), dugme = okvir.querySelector('[data-bilten-dugme]');
  var m = /(?:^|[#&])t=([\w-]{20,64})/.exec(location.hash), t = m ? m[1] : '';
  if (t && history.replaceState) history.replaceState(null, '', location.pathname + location.search);
  if (!t) { korak.hidden = true; prikazi(okvir, st, 'bez-linka', 'info'); return; }
  if (!API || !window.fetch) { korak.hidden = true; prikazi(okvir, st, 'greska', 'greska'); return; }
  /* Potvrda i odjava tek na klik: programi za zaštitu pošte otvaraju linkove iz mejlova sami, pa ne smeju ništa da promene */
  dugme.addEventListener('click', function () {
    dugme.disabled = true; dugme.setAttribute('aria-busy', 'true');
    fetch(API + (akcija === 'odjava' ? 'odjava' : 'potvrdi'), { method: 'POST', body: new URLSearchParams({ t: t }) })
      .then(function (o) { return o.json().catch(function () { return { ok: false }; }); })
      .then(function (o) {
        korak.hidden = true;
        prikazi(okvir, st, o.ok ? 'uspeh' : o.greska === 'nevazeci' ? 'nevazeci' : 'greska', o.ok ? 'uspeh' : 'greska');
      })
      .catch(function () { dugme.disabled = false; dugme.removeAttribute('aria-busy'); prikazi(okvir, st, 'greska', 'greska'); });
  });
})();

/* --- „Da li vam je ova stranica pomogla?“: šalje samo stranicu i Da/Ne (i razlog sa spiska), bez podataka o posetiocu --- */
(function () {
  var s = document.querySelector('[data-pomogla]');
  var skr = document.querySelector('script[data-obrasci]');
  if (!s || !skr || !window.fetch || !window.URLSearchParams) return;
  var URL_OCENA = skr.getAttribute('data-obrasci').replace(/\/prijava$/, '/ocena');
  var lang = document.documentElement.lang, en = lang === 'en', cir = lang === 'sr-Cyrl';
  var kljuc = 'ors-ocena:' + location.pathname, hvala = s.querySelector('.pomogla-hvala');
  var k1 = s.querySelector('[data-pomogla-korak="1"]'), k2 = s.querySelector('[data-pomogla-korak="2"]');
  var T = {
    hvala: en ? 'Thank you for your answer.' : cir ? 'Хвала на одговору.' : 'Hvala na odgovoru.',
    vec: en ? 'You have already rated this page. Thank you.' : cir ? 'Већ сте оценили ову страницу. Хвала.' : 'Već ste ocenili ovu stranicu. Hvala.',
    ne: en ? 'Thank you. We will try to improve this page.' : cir ? 'Хвала. Потрудићемо се да страницу поправимо.' : 'Hvala. Potrudićemo se da stranicu popravimo.'
  };
  function posalji(polja) {
    var telo = new URLSearchParams(polja); telo.append('stranica', location.pathname);
    return fetch(URL_OCENA, { method: 'POST', body: telo }).catch(function () {});
  }
  function zavrsi(t) { k1.hidden = true; k2.hidden = true; hvala.textContent = t; hvala.focus(); }
  s.hidden = false;
  var ranije = null; try { ranije = localStorage.getItem(kljuc); } catch (e) {}
  if (ranije) { k1.hidden = true; hvala.textContent = T.vec; return; }
  s.querySelectorAll('[data-ocena]').forEach(function (b) {
    b.addEventListener('click', function () {
      var o = b.getAttribute('data-ocena');
      try { localStorage.setItem(kljuc, o); } catch (e) {}
      posalji({ ocena: o });
      if (o === 'da') zavrsi(T.hvala);
      else { k1.hidden = true; k2.hidden = false; var prvo = k2.querySelector('button'); if (prvo) prvo.focus(); }
    });
  });
  s.querySelectorAll('[data-razlog]').forEach(function (b) {
    b.addEventListener('click', function () { posalji({ ocena: 'razlog', razlog: b.getAttribute('data-razlog') }); zavrsi(T.ne); });
  });
})();

/* --- Rečnik u tekstu: pojam (a.pojam) dobija oblačić sa kratkim objašnjenjem.
   Mišem ili tastaturom (fokus) oblačić se pojavi, Esc ga sklanja, može se preći mišem preko njega (WCAG 1.4.13).
   Na dodir: prvi dodir otvara oblačić sa linkom ka rečniku, drugi dodir na isti pojam vodi u rečnik. --- */
(function () {
  var pojmovi = document.querySelectorAll('a.pojam[data-pojam]');
  if (!pojmovi.length || !window.fetch) return;
  var lang = document.documentElement.lang, en = lang === 'en', cir = lang === 'sr-Cyrl';
  var skr = document.querySelector('script[src*="static/js/site.js"]');
  var koren = skr ? skr.getAttribute('src').replace(/static\/js\/site\.js.*$/, '') : '';
  var url = koren + (en ? 'en/' : cir ? '' : 'lat/') + 'recnik-kratko.json';
  var podaci = null, cekam = null, aktivan = null, sakrij = null;
  var o = document.createElement('div');
  o.className = 'pojam-oblacic'; o.id = 'pojam-oblacic'; o.setAttribute('role', 'tooltip'); o.hidden = true;
  document.body.appendChild(o);
  function ucitaj() { return cekam || (cekam = fetch(url).then(function (r) { return r.json(); }).then(function (d) { podaci = d; return d; }).catch(function () { cekam = null; })); }
  function postavi(a) {
    var r = a.getBoundingClientRect(), sirina = Math.min(340, document.documentElement.clientWidth - 24);
    o.style.maxWidth = sirina + 'px';
    var levo = Math.max(12, Math.min(r.left + window.scrollX, window.scrollX + document.documentElement.clientWidth - sirina - 12));
    o.style.left = levo + 'px'; o.style.top = (r.bottom + window.scrollY + 8) + 'px';
    var vis = o.offsetHeight;
    if (r.bottom + vis + 16 > window.innerHeight && r.top > vis + 16) o.style.top = (r.top + window.scrollY - vis - 8) + 'px';
  }
  function prikazi(a, dodir) {
    clearTimeout(sakrij);
    ucitaj().then(function () {
      var p = podaci && podaci[a.getAttribute('data-pojam')];
      if (!p) return;
      o.innerHTML = '';
      var b = document.createElement('strong'); b.textContent = p[0];
      var t = document.createElement('span'); t.textContent = p[1];
      o.appendChild(b); o.appendChild(t);
      if (dodir) {
        var l = document.createElement('a'); l.href = a.href;
        l.textContent = en ? 'Open the glossary' : cir ? 'Отвори речник' : 'Otvori rečnik';
        o.appendChild(l);
      }
      if (aktivan && aktivan !== a) aktivan.removeAttribute('aria-describedby');
      aktivan = a; a.setAttribute('aria-describedby', o.id);
      o.hidden = false; postavi(a);
    });
  }
  function skloni(odmah) {
    clearTimeout(sakrij);
    sakrij = setTimeout(function () { o.hidden = true; if (aktivan) aktivan.removeAttribute('aria-describedby'); aktivan = null; }, odmah ? 0 : 250);
  }
  var dodirnuto = null;
  pojmovi.forEach(function (a) {
    a.addEventListener('mouseenter', function () { prikazi(a, false); });
    a.addEventListener('mouseleave', function () { skloni(false); });
    a.addEventListener('focus', function () { if (!dodirnuto) prikazi(a, false); });
    a.addEventListener('blur', function () { skloni(false); });
    a.addEventListener('pointerdown', function (e) { dodirnuto = e.pointerType === 'touch' ? a : null; });
    a.addEventListener('click', function (e) {
      if (dodirnuto !== a) return;
      if (aktivan === a && !o.hidden && o.querySelector('a')) return;   /* drugi dodir: idi u rečnik */
      e.preventDefault(); prikazi(a, true);
    });
  });
  o.addEventListener('mouseenter', function () { clearTimeout(sakrij); });
  o.addEventListener('mouseleave', function () { skloni(false); });
  o.addEventListener('focusin', function () { clearTimeout(sakrij); });
  o.addEventListener('focusout', function (e) { if (!o.contains(e.relatedTarget) && e.relatedTarget !== aktivan) skloni(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !o.hidden) { skloni(true); } });
  document.addEventListener('pointerdown', function (e) { if (!o.hidden && !o.contains(e.target) && !e.target.closest('a.pojam')) skloni(true); });
  window.addEventListener('resize', function () { if (aktivan && !o.hidden) postavi(aktivan); });
})();

/* --- Brošure bez interneta: dugme „Sačuvaj za čitanje bez interneta“ čuva stranicu, njene slike i PDF u pregledaču.
   Spisak sačuvanih je na offline.html (data-sacuvane). Keš „sacuvano-ors“ se ne briše pri novoj verziji sajta. --- */
var ORS_SACUVANO = 'sacuvano-ors';
(function () {
  var lang = document.documentElement.lang, en = lang === 'en', cir = lang === 'sr-Cyrl';
  if (!('caches' in window) || !window.isSecureContext) { document.querySelectorAll('[data-sacuvaj-offline]').forEach(function (b) { b.classList.add('sacuvaj-nema'); }); return; }
  function spisak() { try { return JSON.parse(localStorage.getItem('ors-sacuvano') || '{}'); } catch (e) { return {}; } }
  function upisi(s) { try { localStorage.setItem('ors-sacuvano', JSON.stringify(s)); } catch (e) {} }
  var adresa = location.href.split('#')[0].split('?')[0];
  var T = {
    sacuvaj: en ? 'Save for reading offline' : cir ? 'Сачувај за читање без интернета' : 'Sačuvaj za čitanje bez interneta',
    cuvam: en ? 'Saving…' : cir ? 'Чувам…' : 'Čuvam…',
    sacuvano: en ? 'Saved for offline reading (remove)' : cir ? 'Сачувано за читање без интернета (уклони)' : 'Sačuvano za čitanje bez interneta (ukloni)',
    greska: en ? 'Could not save. Check your connection and try again.' : cir ? 'Чување није успело. Проверите везу и покушајте поново.' : 'Čuvanje nije uspelo. Proverite vezu i pokušajte ponovo.'
  };
  document.querySelectorAll('[data-sacuvaj-offline]').forEach(function (b) {
    function stanje() { var da = !!spisak()[adresa]; b.textContent = da ? T.sacuvano : T.sacuvaj; b.setAttribute('aria-pressed', da ? 'true' : 'false'); }
    b.hidden = false; stanje();
    b.addEventListener('click', function () {
      var s = spisak();
      if (s[adresa]) {
        caches.open(ORS_SACUVANO).then(function (c) { (s[adresa].delovi || [adresa]).forEach(function (u) { c.delete(u); }); });
        delete s[adresa]; upisi(s); stanje(); return;
      }
      var delovi = [adresa];
      document.querySelectorAll('main img[src]').forEach(function (i) { delovi.push(i.currentSrc || i.src); });
      document.querySelectorAll('main a[href$=".pdf"]').forEach(function (a) { if (a.origin === location.origin) delovi.push(a.href); });
      delovi = delovi.filter(function (u, i) { return u && delovi.indexOf(u) === i && u.indexOf(location.origin) === 0; });
      b.textContent = T.cuvam; b.disabled = true;
      caches.open(ORS_SACUVANO).then(function (c) {
        return Promise.all(delovi.map(function (u) { return c.add(new Request(u, { credentials: 'same-origin' })).catch(function () { if (u === adresa) throw new Error(); }); }));
      }).then(function () {
        s[adresa] = { naslov: document.title.replace(/ \| ORS$/, ''), delovi: delovi, datum: new Date().toISOString().slice(0, 10) };
        upisi(s); b.disabled = false; stanje();
      }).catch(function () { b.disabled = false; b.textContent = T.greska; setTimeout(stanje, 4000); });
    });
  });
  /* offline.html: spisak sačuvanih brošura */
  var lista = document.querySelector('[data-sacuvane]');
  if (lista) {
    var s = spisak(), kljucevi = Object.keys(s);
    if (kljucevi.length) {
      lista.innerHTML = '';
      kljucevi.forEach(function (u) { var li = document.createElement('li'), a = document.createElement('a'); a.href = u; a.textContent = s[u].naslov; li.appendChild(a); lista.appendChild(li); });
      var prazno = document.querySelector('[data-sacuvane-prazno]'); if (prazno) prazno.hidden = true;
      lista.hidden = false;
    }
  }
})();

/* --- Instalacija sajta na telefon (PWA). Chrome i Android nude dugme; na iPhone-u: Podeli › Dodaj na početni ekran. --- */
(function () {
  var dugmad = document.querySelectorAll('[data-instaliraj]'), zahtev = null;
  if (!dugmad.length) return;
  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault(); zahtev = e;
    dugmad.forEach(function (b) { b.hidden = false; });
  });
  dugmad.forEach(function (b) {
    b.addEventListener('click', function () {
      if (!zahtev) return;
      zahtev.prompt();
      zahtev.userChoice.then(function () { zahtev = null; dugmad.forEach(function (x) { x.hidden = true; }); });
    });
  });
  window.addEventListener('appinstalled', function () { dugmad.forEach(function (x) { x.hidden = true; }); });
})();

/* --- Slajder događaja na početnoj: niz kartica (--o mesto, --a udaljenost od sredine).
   Menja se sam na N sekundi (data-slajder-sekunde); tačkice i strelice kruže bez kraja.
   Staje dok je miš ili fokus u slajderu, kad kartica nije na ekranu, i trajno dugmetom Zaustavi (WCAG 2.2.2).
   Uz „Smanji pokrete“ (sistem ili panel Prikaz) ne kreće sam. Najava za čitač ekrana samo kad posetilac sam menja. --- */
(function () {
  var s = document.querySelector('.slajder');
  if (!s) return;
  var slajdovi = s.querySelectorAll('.slajd'), tacke = s.querySelectorAll('.slajder-tacka');
  var kontrole = s.querySelector('.slajder-kontrole'), najava = s.querySelector('[data-slajder="najava"]');
  var pauza = s.querySelector('[data-slajder="pauza"]');
  var L = slajdovi.length;
  if (L < 2 || !kontrole) return;
  var html = document.documentElement, i = 0, zaustavljen = false, mis = false, fokus = false, vidljiv = true, proteklo = 0;
  var trajanje = (parseFloat(s.getAttribute('data-slajder-sekunde')) || 8) * 1000, KORAK = 100;
  kontrole.hidden = false;

  function mirno() { return html.classList.contains('mirno'); }
  function tece() { return !zaustavljen && !mirno(); }
  function stanje() {
    var z = !tece();
    pauza.hidden = mirno();   /* uz „Smanji pokrete“ nema automatskog menjanja, pa ni dugmeta */
    pauza.setAttribute('aria-pressed', z ? 'true' : 'false');
    pauza.querySelector('.slajder-ikona-pauza').hidden = z;
    pauza.querySelector('.slajder-ikona-pusti').hidden = !z;
  }
  function idi(n, najavi) {
    n = ((n % L) + L) % L;
    slajdovi.forEach(function (sl, k) {
      var o = ((k - n) % L + L) % L;
      if (o > L / 2) o -= L;
      var a = Math.abs(o);
      sl.style.setProperty('--o', o); sl.style.setProperty('--a', a);
      sl.classList.toggle('aktivan', a === 0);
      sl.classList.toggle('daleko', a >= 2);
      sl.classList.toggle('van', a > 2);
      if (a === 0) sl.removeAttribute('inert'); else sl.setAttribute('inert', '');
    });
    tacke.forEach(function (t, k) { if (k === n) t.setAttribute('aria-current', 'true'); else t.removeAttribute('aria-current'); });
    i = n; proteklo = 0;
    if (najavi && najava) {
      var nas = slajdovi[n].querySelector('.slajd-naslov');
      najava.textContent = (n + 1) + ' / ' + L + ': ' + (nas ? nas.textContent : '');
    }
  }
  /* sat: broji samo dok slajder sme da se menja */
  setInterval(function () {
    if (!tece() || mis || fokus || !vidljiv || document.hidden) return;
    proteklo += KORAK;
    if (proteklo >= trajanje) idi(i + 1, false);
  }, KORAK);
  if (window.IntersectionObserver) new IntersectionObserver(function (e) { vidljiv = e[0].isIntersecting; }).observe(s);

  tacke.forEach(function (t) { t.addEventListener('click', function () { idi(+t.getAttribute('data-slajd'), true); }); });
  s.querySelector('[data-slajder="nazad"]').addEventListener('click', function () { idi(i - 1, true); });
  s.querySelector('[data-slajder="napred"]').addEventListener('click', function () { idi(i + 1, true); });
  pauza.addEventListener('click', function () { zaustavljen = !zaustavljen; proteklo = 0; stanje(); });
  s.addEventListener('mouseenter', function () { mis = true; });
  s.addEventListener('mouseleave', function () { mis = false; });
  s.addEventListener('focusin', function () { fokus = true; });
  s.addEventListener('focusout', function (e) { if (!s.contains(e.relatedTarget)) fokus = false; });
  /* klik na bočnu karticu je dovodi u sredinu (inert kartice ne primaju klik, pa se gleda mesto klika) */
  s.querySelector('.slajdovi').addEventListener('click', function (e) {
    if (e.target.closest('.slajd.aktivan')) return;
    var akt = slajdovi[i].getBoundingClientRect();
    if (e.clientX < akt.left) idi(i - 1, true); else if (e.clientX > akt.right) idi(i + 1, true);
  });
  /* strelice na tastaturi kad je fokus na kontrolama */
  kontrole.addEventListener('keydown', function (e) {
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    e.preventDefault(); idi(i + (e.key === 'ArrowLeft' ? -1 : 1), true);
    if (e.target.classList.contains('slajder-tacka')) tacke[i].focus();
  });
  /* prevlačenje prstom */
  var x0 = null, y0 = 0, okvir = s.querySelector('.slajdovi');
  okvir.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
  okvir.addEventListener('touchend', function (e) {
    if (x0 === null) return;
    var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) idi(i + (dx < 0 ? 1 : -1), true);
  }, { passive: true });
  /* „Smanji pokrete“ uključen/isključen u panelu Prikaz */
  if (window.MutationObserver) new MutationObserver(stanje).observe(html, { attributes: true, attributeFilter: ['class'] });
  stanje();
})();

/* --- Zavesa u boji na naslovima (components/text-reveal.css). Naslov sa klasom text-reveal:
   tekst se umotava u span, a kad naslov uđe u ekran (jednom) za svaki red teksta dobija traku i klasu is-revealed.
   Uz „Smanji pokrete“ nema traka ni animacije, naslov se samo prikaže. --- */
(function () {
  var html = document.documentElement;
  var naslovi = document.querySelectorAll('.text-reveal');
  if (!naslovi.length) return;
  naslovi.forEach(function (h) {
    if (!h.querySelector('.text-reveal-content')) {
      var s = document.createElement('span');
      s.className = 'text-reveal-content';
      while (h.firstChild) s.appendChild(h.firstChild);
      h.appendChild(s);
    }
    h.classList.add('text-reveal-ready');
  });
  /* redovi teksta: delovi iz Range.getClientRects() spojeni po visini */
  function redovi(el) {
    var r = document.createRange(); r.selectNodeContents(el);
    var out = [];
    Array.prototype.forEach.call(r.getClientRects(), function (b) {
      if (b.width < 1 || b.height < 1) return;
      var red = out.filter(function (x) { return b.top < x.bottom - 2 && b.bottom > x.top + 2; })[0];
      if (red) { red.left = Math.min(red.left, b.left); red.right = Math.max(red.right, b.right); red.top = Math.min(red.top, b.top); red.bottom = Math.max(red.bottom, b.bottom); }
      else out.push({ left: b.left, right: b.right, top: b.top, bottom: b.bottom });
    });
    return out;
  }
  function otkrij(h) {
    if (!html.classList.contains('mirno')) {
      var o = h.getBoundingClientRect(), sadrzaj = h.querySelector('.text-reveal-content');
      redovi(sadrzaj).forEach(function (b) {
        var t = document.createElement('span');
        t.className = 'text-reveal-curtain'; t.setAttribute('aria-hidden', 'true');
        t.style.left = (b.left - o.left - h.clientLeft) + 'px'; t.style.top = (b.top - o.top - h.clientTop) + 'px';
        t.style.width = (b.right - b.left) + 'px'; t.style.height = (b.bottom - b.top) + 'px';
        t.addEventListener('animationend', function () { t.remove(); });
        h.appendChild(t);
      });
      setTimeout(function () { h.querySelectorAll('.text-reveal-curtain').forEach(function (t) { t.remove(); }); }, 3000);
    }
    h.classList.add('is-revealed');
  }
  if (!window.IntersectionObserver) { naslovi.forEach(otkrij); return; }
  var io = new IntersectionObserver(function (stavke) {
    stavke.forEach(function (s) { if (s.isIntersecting) { otkrij(s.target); io.unobserve(s.target); } });
  }, { rootMargin: '0px 0px -12% 0px' });
  naslovi.forEach(function (h) { io.observe(h); });
})();

/* --- Blago izranjanje fotografija (components/image-reveal.css). Slika sa klasom image-reveal:
   kad uđe u ekran i učita se (jednom), dobija is-revealed; posle animacije klase se skidaju.
   Uz „Smanji pokrete“ CSS ne animira ništa, slika se samo prikaže. --- */
(function () {
  var slike = document.querySelectorAll('img.image-reveal');
  if (!slike.length) return;
  function ocisti(img) { img.classList.remove('image-reveal', 'image-reveal-ready', 'is-revealed', 'image-reveal-clipped'); }
  /* slika u okviru koji je seče (overflow) samo se pojavi, bez pomeranja, da se ne vidi prazna traka okvira */
  function isecena(img) {
    var od = img.parentElement && img.parentElement.tagName === 'PICTURE' ? img.parentElement.parentElement : img.parentElement; // <picture> nema kutiju
    for (var el = od, i = 0; el && i < 3; el = el.parentElement, i++) {
      if (getComputedStyle(el).overflow !== 'visible') return true;
    }
    return false;
  }
  slike.forEach(function (img) {
    img.classList.add('image-reveal-ready');
    img.addEventListener('animationend', function (e) { if (e.animationName === 'image-reveal') ocisti(img); });
  });
  function pokreni(img) {
    if (document.documentElement.classList.contains('mirno')) { ocisti(img); return; }
    /* isečenost se proverava tek sada, za jednu sliku: getComputedStyle za sve slike pri učitavanju je bio dug zadatak */
    if (isecena(img)) img.classList.add('image-reveal-clipped');
    img.classList.add('is-revealed');
    setTimeout(function () { ocisti(img); }, 2500); // ako animationend izostane
  }
  function otkrij(img) {
    if (img.complete) { pokreni(img); return; }
    var gotovo = false;
    function jednom() { if (!gotovo) { gotovo = true; pokreni(img); } }
    img.addEventListener('load', jednom, { once: true });
    img.addEventListener('error', jednom, { once: true });
    setTimeout(jednom, 4000); // spora mreža: bolje otkriti prazan okvir nego ostaviti sakrivenu sliku
  }
  if (!window.IntersectionObserver) { slike.forEach(otkrij); return; }
  var io = new IntersectionObserver(function (stavke) {
    stavke.forEach(function (s) { if (s.isIntersecting) { otkrij(s.target); io.unobserve(s.target); } });
  }, { threshold: 0.15 });
  slike.forEach(function (img) { io.observe(img); });
})();

/* --- Ulazak sadržaja pri skrolu (components/scroll-reveal.css): pasusi, kartice, stavke liste, citati.
   Obeležavaju se SAMO elementi koji su pri učitavanju ispod vidljivog dela ekrana (ono što je odmah vidljivo,
   uključujući LCP, nikad se ne sakriva). Kad uđu u ekran, izranjaju jedan za drugim (--motion-stagger), jednom.
   Element unutar kartice koja već ulazi ne animira se posebno. Uz „Smanji pokrete“ ne radi ništa. --- */
(function () {
  var html = document.documentElement, glavni = document.getElementById('sadrzaj');
  if (!glavni || html.classList.contains('mirno') || !window.IntersectionObserver) return;
  var SEL = '.kartica, .vest-kartica, .kartica-veza, .ulaz, .brojka, .kontakt-kartica, .osoba, .dogadjaj, .dani > li, .fajlovi > li, ' +
            '.bolesti-lista > li, .koraci > li, details.pitanje, blockquote, figure, p, li, h2:not(.text-reveal), h3';
  var BEZ = 'nav, dialog, form, table, details:not([open]), .stranica-zaglavlje, .hero, .slajd, .partneri-slajder, .galerija-prozor, ' +
            '.ps-niz, .jezik-lista, .vidljivo-samo-citacu, .text-reveal, [data-bez-ulaza], .kolacici, .glavni-meni';
  var MAX = 800, POMAK = 60, NAJVISE = 6;
  var vis = window.innerHeight, izabrani = [], skup = new Set();
  var kandidati = glavni.querySelectorAll(SEL);
  for (var i = 0; i < kandidati.length && izabrani.length < MAX; i++) {
    var el = kandidati[i];
    if (el.matches('.vidljivo-samo-citacu, .text-reveal, [data-bez-ulaza]') || (el.parentElement && el.parentElement.closest(BEZ))) continue;
    var pretek = false;
    for (var p = el.parentElement; p && p !== glavni; p = p.parentElement) { if (skup.has(p)) { pretek = true; break; } }
    if (pretek) continue;
    skup.add(el);   /* i element u ekranu ulazi u skup, da se njegova deca ne bi animirala posebno */
    var r = el.getBoundingClientRect();
    if (!r.height || r.top < vis) continue;
    izabrani.push(el);
  }
  if (!izabrani.length) return;
  izabrani.forEach(function (el) { el.classList.add('scroll-reveal'); });
  function ocisti(el) { el.classList.remove('scroll-reveal', 'is-revealed'); el.style.removeProperty('--scroll-reveal-delay'); }
  var io = new IntersectionObserver(function (stavke) {
    var n = 0;
    stavke.forEach(function (s) {
      if (!s.isIntersecting) return;
      var el = s.target; io.unobserve(el);
      if (html.classList.contains('mirno')) { ocisti(el); return; }
      var kasni = Math.min(n++, NAJVISE) * POMAK;
      el.style.setProperty('--scroll-reveal-delay', kasni + 'ms');
      el.classList.add('is-revealed');
      setTimeout(function () { ocisti(el); }, kasni + 700);
    });
  }, { rootMargin: '0px 0px -8% 0px' });
  izabrani.forEach(function (el) { io.observe(el); });
  /* „Smanji pokrete“ uključen usred čitanja: sve odmah vidljivo */
  new MutationObserver(function () {
    if (html.classList.contains('mirno')) izabrani.forEach(function (el) { io.unobserve(el); ocisti(el); });
  }).observe(html, { attributes: true, attributeFilter: ['class'] });
})();

/* --- Brojači (components/count-up.css): broj u .brojka se odbroji od 0 do vrednosti kad uđe u ekran, jednom.
   Godine (npr. 2007.) se ne odbrojavaju. Čitač ekrana dobija samo konačnu vrednost. --- */
(function () {
  var html = document.documentElement;
  var brojke = document.querySelectorAll('.brojka > b');
  if (!brojke.length || html.classList.contains('mirno') || !window.IntersectionObserver || !window.requestAnimationFrame) return;
  var spremne = [];
  brojke.forEach(function (b) {
    if (b.children.length) return;
    var t = b.textContent.trim(), m = t.match(/^(\D*)(\d{1,3}(?:[.,\s]\d{3})+|\d+)(\D*)$/);
    if (!m) return;
    var vrednost = parseInt(m[2].replace(/\D/g, ''), 10);
    if (!vrednost || (vrednost >= 1900 && vrednost <= 2100 && !/[.,\s]/.test(m[2]))) return; /* godina */
    var razdvajac = (m[2].match(/\D/) || [''])[0];
    var cilj = document.createElement('span'); cilj.className = 'vidljivo-samo-citacu'; cilj.textContent = t;
    var vidljivo = document.createElement('span'); vidljivo.setAttribute('aria-hidden', 'true'); vidljivo.textContent = t;
    b.textContent = ''; b.classList.add('count-up'); b.appendChild(vidljivo); b.appendChild(cilj);
    spremne.push({ b: b, el: vidljivo, v: vrednost, pre: m[1], posle: m[3], raz: razdvajac, tekst: t });
  });
  function pisi(x, n) {
    var s = String(n);
    if (x.raz) s = s.replace(/\B(?=(\d{3})+(?!\d))/g, x.raz);
    x.el.textContent = x.pre + s + x.posle;
  }
  function brojanje(x) {
    if (html.classList.contains('mirno')) { x.el.textContent = x.tekst; return; }
    var trajanje = 1200, pocetak = null;
    function korak(ts) {
      if (pocetak === null) pocetak = ts;
      var k = Math.min((ts - pocetak) / trajanje, 1), e = 1 - Math.pow(1 - k, 3);
      pisi(x, Math.round(x.v * e));
      if (k < 1) requestAnimationFrame(korak); else x.el.textContent = x.tekst;
    }
    pisi(x, 0);
    requestAnimationFrame(korak);
  }
  var io = new IntersectionObserver(function (stavke) {
    stavke.forEach(function (s) {
      if (!s.isIntersecting) return;
      io.unobserve(s.target);
      spremne.forEach(function (x) { if (x.b === s.target) brojanje(x); });
    });
  }, { threshold: 0.6 });
  spremne.forEach(function (x) {
    var r = x.b.getBoundingClientRect();
    if (r.bottom > 0 && r.top < window.innerHeight * 0.9) { brojanje(x); return; } /* već u ekranu: odmah */
    pisi(x, 0);
    io.observe(x.b);
  });
})();

/* --- Accordion (components/accordion.css): glatko otvaranje i zatvaranje (animira se visina), chevron se
   samo okrene. Važi za details sa chevronom (ne za jezik, vise, arhiva-godina, vk-ceo ni details u zaglavlju/meniju).
   Uz „Smanji pokrete“, „Otvori sve“ i pretragu u stranici (Ctrl+F) details se otvara odmah, kao ranije. --- */
(function () {
  var html = document.documentElement;
  if (!document.body.animate) return;
  var SEL = 'details:not(.jezik, .vise, .arhiva-godina, .vk-ceo)';
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button !== 0 || html.classList.contains('mirno')) return;
    var s = e.target.closest && e.target.closest('summary');
    if (!s) return;
    var d = s.parentElement;
    if (!d || d.tagName !== 'DETAILS' || d.firstElementChild !== s || !d.matches(SEL) || d.closest('header, nav, dialog, .glavni-meni')) return;
    if (e.target.closest('a, button, input, select, textarea') && e.target.closest('a, button, input, select, textarea') !== s) return;
    e.preventDefault();
    var pocetak = d.offsetHeight;
    if (d._anim) { d._anim.cancel(); d._anim = null; }
    var otvara = !d.open || d.classList.contains('is-closing');
    d.classList.remove('is-closing');
    /* krajnja visina: privremeno postavi konačno stanje (bez iscrtavanja između) */
    var bilo = d.open;
    d.open = true; var otvoreno = d.offsetHeight;
    d.open = false; var zatvoreno = d.offsetHeight;
    d.open = bilo;
    var kraj = otvara ? otvoreno : zatvoreno;
    if (otvara) d.open = true; else d.classList.add('is-closing');
    var razlika = Math.abs(kraj - pocetak);
    var trajanje = Math.max(200, Math.min(420, 160 + razlika * 0.4));
    d.style.overflow = 'hidden';
    var a = d.animate({ height: [pocetak + 'px', kraj + 'px'] }, { duration: trajanje, easing: 'cubic-bezier(.22, .61, .36, 1)' });
    d._anim = a;
    a.onfinish = function () {
      if (!otvara) d.open = false;
      d.classList.remove('is-closing');
      d.style.overflow = '';
      d._anim = null;
    };
    a.oncancel = function () { d.style.overflow = ''; };
  });
})();

/* --- Smooth scroll (Lenis, self-hostovan u static/js/vendor/; CSP dozvoljava samo 'self').
   Uključuje se samo na uređaju sa mišem ili tačpedom (hover + fine pointer) i bez „Smanji pokrete“ (html.mirno,
   koja već prati i sistemsko prefers-reduced-motion i ručni izbor u panelu Prikaz). Na telefonu/tabletu nativni skrol.
   Lenis glatko vodi samo točkić miša; tastatura (Space, PageDown, Home/End, strelice), fokus (Tab), skip link,
   sticky zaglavlje i IntersectionObserver (text/image reveal) rade na pravom skrolu dokumenta kao i ranije.
   Paneli koji se sami skroluju (prozori, meni, rezultati pretrage, kolačići) skroluju se nativno. --- */
(function () {
  var html = document.documentElement;
  var mq = window.matchMedia ? window.matchMedia('(hover: hover) and (pointer: fine)') : null;
  var skripta = document.querySelector('script[src*="static/js/site.js"]');
  if (!mq || !skripta || !window.requestAnimationFrame || !('IntersectionObserver' in window)) return;
  var putanja = skripta.src.replace(/site\.js.*$/, 'vendor/lenis-1.3.30.min.js');
  var lenis = null, ucitava = false;
  /* Ovde Lenis ne preuzima točkić: dijalozi, meni, panel Prikaz, pretraga, kolačići i sve sa data-lenis-prevent */
  var NATIVNO = 'dialog, [data-lenis-prevent], .glavni-meni.otvoren, .pr-telo, .pp-rezultati, .kolacici, [role="dialog"], [role="listbox"]';
  function treba() { return mq.matches && !html.classList.contains('mirno'); }
  function zakljucan() { return html.classList.contains('bez-skrola') || !!document.querySelector('dialog[open]:modal'); }
  function ukljuci() {
    if (lenis || !treba()) return;
    if (!window.Lenis) {
      if (ucitava) return; ucitava = true;
      var s = document.createElement('script'); s.src = putanja; s.async = true;
      s.onload = function () { ucitava = false; ukljuci(); };
      s.onerror = function () { ucitava = false; };
      document.head.appendChild(s); return;
    }
    lenis = new window.Lenis({
      autoRaf: false, /* petlju vodi vozac() ispod, sa ujednačenim korakom vremena */
      lerp: 0.12, wheelMultiplier: 1,
      respectReducedMotion: false, /* odluku donosi html.mirno (uz ručni izbor u panelu Prikaz) */
      allowNestedScroll: true, stopInertiaOnNavigate: true,
      prevent: function (el) { return el.matches && el.matches(NATIVNO); },
      /* Bočni skrol (galerija, klizač, široke tabele, Shift + točkić) ostaje pregledaču */
      virtualScroll: function (d) { var e = d.event; return !(e && (e.shiftKey || (e.type === 'wheel' && Math.abs(e.deltaX) > Math.abs(e.deltaY)))); }
    });
    vozac(lenis);
    if (zakljucan()) lenis.stop();
  }
  /* Petlja animacije. Vremenske oznake requestAnimationFrame-a u Chrome-u na Mac-u (120 Hz) šetaju ±1–2 ms
     (7,4 / 9,4 ms umesto 8,3), a ekran se ipak osvežava u pravilnom ritmu. Sa autoRaf Lenis pomera stranicu
     srazmerno tim nepravilnim razmacima, pa brzina skrola trza iz frejma u frejm (izmereno: 2–21 trzaja po
     potezu). Ovde se korak zaokružuje na ceo broj frejmova (srednji razmak poslednjih 40), pa je pomeraj
     ravnomeran (0–1 trzaj). Kad do cilja ostane manje od pola piksela (jedan fizički piksel na Retina ekranu),
     animacija se završava odmah, umesto da još ~0,3 s „puzi“ korakom koji se ne vidi pa se odjednom vidi. */
  function vozac(l) {
    var period = 1000 / 60, poslednje = null, vreme = 0, id = null, mirnih = 0, uzorci = [];
    function frejm(t) {
      if (l !== lenis) { id = null; return; }
      if (poslednje === null) { poslednje = t; vreme = t; l.time = vreme - period; }
      var razmak = t - poslednje; poslednje = t;
      if (razmak > 0 && razmak < 50) {
        uzorci.push(razmak); if (uzorci.length > 40) uzorci.shift();
        var s = uzorci.slice().sort(function (a, b) { return a - b; }); period = s[s.length >> 1];
      }
      vreme += Math.max(1, Math.round(razmak / period)) * period;
      l.raf(vreme);
      if (l.animate.isRunning && Math.abs(l.animate.to - l.animate.value) < 0.5) { vreme += 1000; l.raf(vreme); }
      mirnih = l.isScrolling === 'smooth' ? 0 : mirnih + 1;
      if (mirnih < 10) id = requestAnimationFrame(frejm); else { id = null; poslednje = null; }
    }
    function kreni() { if (id === null) id = requestAnimationFrame(frejm); }
    l.on('virtual-scroll', kreni);
    var scrollTo = l.scrollTo.bind(l);
    l.scrollTo = function (cilj, opcije) { scrollTo(cilj, opcije); kreni(); };
  }
  function iskljuci() { if (lenis) { lenis.destroy(); lenis = null; } }
  function osvezi() {
    if (!treba()) { iskljuci(); return; }
    ukljuci();
    if (lenis) { if (zakljucan()) lenis.stop(); else lenis.start(); }
  }
  /* Klase na <html>: mirno (Smanji pokrete) i bez-skrola (otvorena pretraga) */
  var poslednje = '';
  new MutationObserver(function () {
    var k = (html.classList.contains('mirno') ? 'm' : '') + (html.classList.contains('bez-skrola') ? 'b' : '');
    if (k !== poslednje) { poslednje = k; osvezi(); }
  }).observe(html, { attributes: true, attributeFilter: ['class'] });
  /* Modalni <dialog> (galerija, prijava greške, Prikaz…): stranica iza ne sme da klizi */
  new MutationObserver(function (m) {
    for (var i = 0; i < m.length; i++) if (m[i].target.tagName === 'DIALOG') { osvezi(); return; }
  }).observe(document.body, { attributes: true, attributeFilter: ['open'], subtree: true });
  if (mq.addEventListener) mq.addEventListener('change', osvezi);

  /* Sidra (#) na istoj stranici: glatko do cilja (poštuje scroll-padding-top zbog zaglavlja), pa pravi hash
     da bi :target, fokus i otvaranje harmonike (hashchange) radili kao i bez Lenisa.
     Skip link i ciljevi u zatvorenim harmonikama idu nativno (odmah). */
  document.addEventListener('click', function (e) {
    if (!lenis || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest('a[href*="#"]');
    if (!a || a.classList.contains('skip') || a.target || a.hasAttribute('download')) return;
    if (a.origin !== location.origin || a.pathname !== location.pathname || a.search !== location.search) return;
    var id = decodeURIComponent(a.hash.slice(1)); if (!id) return;
    var cilj = document.getElementById(id);
    if (!cilj || cilj.closest('details:not([open])') || !cilj.getClientRects().length) return;
    e.preventDefault();
    lenis.scrollTo(cilj, { onComplete: function () {
      /* isti hash dvaput: prvo ga skloni, da bi pregledač opet pomerio početnu tačku za Tab na cilj */
      if (location.hash === a.hash) history.replaceState(history.state, '', location.pathname + location.search);
      location.hash = a.hash;
      if (cilj.matches('a[href], button, input, select, textarea, summary, [tabindex]')) cilj.focus({ preventScroll: true });
    } });
  });

  ukljuci();
})();

/* --- Deljenje vesti i brošura: sistemski meni telefona (Web Share) i kopiranje linka. Bez skripti društvenih mreža. --- */
(function () {
  var odeljak = document.querySelector('.deli');
  if (!odeljak) return;
  var status = odeljak.querySelector('[data-deli-status]'), poruka = odeljak.querySelector('[data-deli-poruka]');
  var adresa = location.href.split('#')[0], naslov = (document.querySelector('h1') || {}).textContent || document.title;
  /* Linkovi nose zvaničnu adresu (ors.rs); na probnoj adresi se zamenjuje adresom ove stranice, da link radi i pre prelaska. */
  var kanon = document.querySelector('link[rel="canonical"]');
  if (kanon && kanon.href !== adresa) {
    var stara = encodeURIComponent(kanon.href), nova = encodeURIComponent(adresa);
    odeljak.querySelectorAll('a.deli-dugme').forEach(function (a) { a.href = a.getAttribute('href').split(stara).join(nova); });
  }
  var tel = odeljak.querySelector('[data-deli-telefon]');
  if (tel && navigator.share) {
    tel.hidden = false;
    tel.addEventListener('click', function () { navigator.share({ title: naslov.trim(), url: adresa }).catch(function () {}); });
  }
  var kop = odeljak.querySelector('[data-deli-kopiraj]');
  if (kop && navigator.clipboard) {
    kop.hidden = false;
    kop.addEventListener('click', function () {
      navigator.clipboard.writeText(adresa).then(function () {
        /* plutajuće obaveštenje (orsBaner); bez njega stari red ispod dugmadi */
        if (poruka && typeof orsBaner === 'function') { orsBaner({ vrsta: 'uspeh', izvor: poruka, povratak: kop }); return; }
        if (!status) return;
        status.textContent = '';
        setTimeout(function () { status.textContent = poruka ? poruka.textContent : '✓'; }, 50);
        setTimeout(function () { status.textContent = ''; }, 4000);
      }, function () {});
    });
  }
})();

/* --- Priče članova: obrazac na price-clanova.html. Ide u CMS (Prijave sa sajta, vrsta „prica“) samo uz izričitu
   saglasnost, zajedno sa tekstom saglasnosti kako ga je osoba videla (dokaz saglasnosti). Ključevi polja su uvek
   na srpskom, nezavisno od jezika stranice. Bez CMS-a ili ako slanje ne uspe, priprema mejl udruženju. --- */
(function () {
  var f = document.querySelector('form[data-prica]');
  if (!f) return;
  var skr = document.querySelector('script[data-obrasci]');
  var OBRASCI = skr ? skr.getAttribute('data-obrasci') : '';
  var ucitano = Date.now();
  var lang = document.documentElement.lang;
  f.addEventListener('focusin', function () { orsTurnstile(f); });
  function $(id) { return document.getElementById(id); }
  function oznaci(polje, greska, los) {
    if (polje) { if (los) polje.setAttribute('aria-invalid', 'true'); else polje.removeAttribute('aria-invalid'); }
    $(greska).hidden = !los;
  }
  var POLJA = [['pc-ime', 'Ime i prezime'], ['pc-mejl', 'E-pošta'], ['pc-tel', 'Telefon'], ['pc-naslov', 'Naslov priče'],
    ['pc-tekst', 'Priča'], ['pc-bolest', 'Bolest'], ['pc-grad', 'Grad'], ['pc-potpis', 'Potpis uz priču']];
  var POTPIS = ['Imenom i prezimenom', 'Samo imenom', 'Inicijalima', 'Bez imena'];
  var st = f.querySelector('.obrazac-status');
  function poruka(kljuc) {
    var izvor = f.querySelector('[data-prica-poruka="' + kljuc + '"]');
    st.innerHTML = izvor ? izvor.innerHTML : ''; st.hidden = false; st.focus();
  }
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var tekst = $('pc-tekst'), ime = $('pc-ime'), mejl = $('pc-mejl'), tel = $('pc-tel'), sag = $('pc-saglasnost');
    var greske = [];
    oznaci(tekst, 'pc-g-tekst', !tekst.value.trim()); if (!tekst.value.trim()) greske.push(tekst);
    oznaci(ime, 'pc-g-ime', !ime.value.trim()); if (!ime.value.trim()) greske.push(ime);
    var losMejl = mejl.value.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mejl.value.trim());
    oznaci(mejl, 'pc-g-mejl', losMejl); if (losMejl) greske.push(mejl);
    var bezKontakta = !tel.value.trim() && !mejl.value.trim();
    oznaci(tel, 'pc-g-kontakt', bezKontakta); if (bezKontakta) { mejl.setAttribute('aria-invalid', 'true'); greske.push(mejl); }
    oznaci(sag, 'pc-g-saglasnost', !sag.checked); if (!sag.checked) greske.push(sag);
    var saz = $('pc-greske');
    if (greske.length) {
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
    var podaci = [];
    POLJA.forEach(function (p) {
      var el = $(p[0]); if (!el) return;
      var v = p[0] === 'pc-potpis' ? (POTPIS[el.selectedIndex] || el.value) : el.value.trim();
      if (v) podaci.push([p[1], v]);
    });
    var tekstSaglasnosti = sag.parentNode.querySelector('label').textContent.replace(/\*/g, '').replace(/\s+/g, ' ').trim();
    podaci.push(['Saglasnost za objavu', 'Da'], ['Tekst saglasnosti', tekstSaglasnosti],
      ['Bilten i društvene mreže', $('pc-deljenje').checked ? 'Da' : 'Ne'], ['Jezik stranice', lang]);
    var posaljiMejlom = function () {
      var t = podaci.map(function (p) { return p[0] + ': ' + p[1]; }).join('\n\n');
      location.href = 'mailto:udruzenje@ors.rs?subject=' + encodeURIComponent('Priča za sajt') + '&body=' + encodeURIComponent(t);
      poruka('mejl');
    };
    if (!OBRASCI || !window.fetch) { posaljiMejlom(); return; }
    var telo = new URLSearchParams();
    telo.append('_vrsta', 'prica'); telo.append('_pocetak', String(ucitano)); telo.append('_web', $('pc-web').value);
    telo.append('_stranica', location.pathname);
    podaci.forEach(function (p) { telo.append(p[0], p[1]); });
    var z = orsTurnstileZeton(f); if (z) telo.append('_turnstile', z);
    var b = f.querySelector('button[type="submit"]'); b.disabled = true;
    fetch(OBRASCI, { method: 'POST', body: telo }).then(function (o) { return o.ok ? o.json() : { ok: false }; }).then(function (o) {
      if (!o.ok) throw new Error();
      var gotovo = document.createElement('div');
      gotovo.className = 'obrazac-status'; gotovo.setAttribute('role', 'status'); gotovo.tabIndex = -1;
      gotovo.innerHTML = f.querySelector('[data-prica-poruka="poslato"]').innerHTML;
      f.replaceWith(gotovo); gotovo.focus();
    }).catch(function () { b.disabled = false; orsTurnstileIznova(f); posaljiMejlom(); });
  });
})();
