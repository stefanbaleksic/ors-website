/* ORS: pregled pre čuvanja za CMS (stranice cms-pregled-clanka.html i cms-pregled-dogadjaja.html, vidi build.py).
   CMS (ors-cms, ors/dodaci/ors-pregled.ts) ovu stranicu otvara u okviru i šalje joj sadržaj forme porukom
   (postMessage) dok urednik kuca. Ovde se sadržaj upisuje u isti raspored kao na pravoj stranici.
   Poruke se primaju samo od adresa CMS-a ispod; ništa se ne čuva i ne šalje dalje. */
(function () {
  'use strict'
  var CMS = ['https://ors-cms.stefanbaleksic.com', 'https://cms.ors.rs']
  var OZNAKA = 'ORSPREGLED'
  var dozvoljeno = function (o) { return CMS.indexOf(o) >= 0 || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o) }

  var podaci = {}
  try { podaci = JSON.parse(document.getElementById('cms-pregled-podaci').textContent) } catch (e) {}
  var teme = podaci.teme || {}
  var autori = podaci.autori || {}
  var alt = podaci.alt || {}
  var MESECI = podaci.meseci || []
  var MESECI_KRATKO = podaci.meseci_kratko || []
  var DANI = ['MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU']

  var esc = function (t) {
    return String(t == null ? '' : t).replace(/[&<>"']/g, function (z) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[z] })
  }
  var tekst = function (v) { return typeof v === 'string' ? v.trim() : '' }

  /** Putanja slike iz CMS-a (/static/ors-slike/x.webp) u adresu na ovom sajtu. */
  function adresaSlike(put) {
    put = tekst(put)
    if (!put) return ''
    if (/^(https?:)?\/\//.test(put) || /^data:/.test(put)) return put
    return put.replace(/^\{\{ROOT\}\}/, '').replace(/^\.?\//, '')
  }

  /** HTML iz CMS-a: bez skripti i događaja (on…), {{ROOT}} i /static/ kao na sajtu, linkovi u novom prozoru. */
  function ocisti(h) {
    var t = document.createElement('template')
    // mesta za upis iz šablona („[upišite …]“) su istaknuta, da se ne previde
    t.innerHTML = String(h || '').replace(/\{\{ROOT\}\}/g, '').replace(/\[upišite[^\]<]*\]/gi, '<mark class="cms-pregled-upisi">$&</mark>')
    t.content.querySelectorAll('script, iframe:not([src*="youtube"]), object, embed, form').forEach(function (el) { el.remove() })
    t.content.querySelectorAll('*').forEach(function (el) {
      Array.prototype.slice.call(el.attributes).forEach(function (a) {
        if (/^on/i.test(a.name) || (/^(href|src|action|formaction)$/i.test(a.name) && /^\s*javascript:/i.test(a.value))) el.removeAttribute(a.name)
      })
      if (el.tagName === 'IMG') {
        el.setAttribute('src', adresaSlike(el.getAttribute('src')))
        if (!el.hasAttribute('alt')) el.setAttribute('alt', alt['/' + adresaSlike(el.getAttribute('src'))] || '')
        el.setAttribute('loading', 'lazy')
      }
    })
    return t.innerHTML
  }

  function lepDatum(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(tekst(iso))
    return m ? Number(m[3]) + '. ' + MESECI[Number(m[2]) - 1] + ' ' + m[1] + '.' : ''
  }

  function inicijali(ime) {
    var osobe = ime.trim().split(/\s+i\s+|,\s*/).filter(Boolean)
    if (osobe.length > 1) return osobe.slice(0, 2).map(function (o) { return inicijali(o)[0] }).join('')
    var reci = ime.trim().replace(/\b(dr|prof|mr|doc)\.?\s+/gi, '').split(/[\s-]+/).filter(function (r) { return /^\p{L}/u.test(r) })
    var izbor = reci.length > 1 ? [reci[0], reci[reci.length - 1]] : reci
    return izbor.map(function (r) { return r[0].toUpperCase() }).join('') || '?'
  }

  // ---------------------------------------------------------------- članak
  var C = null
  function pripremiClanak() {
    var h1 = Array.prototype.find.call(document.querySelectorAll('h1'), function (h) { return h.textContent.indexOf(OZNAKA) >= 0 })
    var clanak = document.querySelector('article.clanak')
    if (!h1 || !clanak) return
    var telo = Array.prototype.find.call(clanak.querySelectorAll('p'), function (p) { return p.textContent.indexOf(OZNAKA + 'TELO') >= 0 })
    var div = document.createElement('div')
    div.className = 'cms-pregled-telo'
    if (telo) telo.replaceWith(div)
    C = {
      h1: h1,
      mrvica: document.querySelector('.mrvice [aria-current="page"]'),
      autor: clanak.querySelector('.autor'),
      autorOrs: clanak.querySelector('.autor') ? clanak.querySelector('.autor').outerHTML : '',
      meta: clanak.querySelector('.clanak-meta'),
      ukratko: clanak.querySelector('.ukratko'),
      telo: div,
    }
    prikaziClanak({})
  }

  function blokAutora(a) {
    var au = a.autor && tekst(a.autor.ime) ? a.autor : null
    if (!au && tekst(a.autor_lista)) au = autori[tekst(a.autor_lista).split('/').pop().replace(/\.json$/, '')] || null
    if (!au || !tekst(au.ime)) return C.autorOrs
    var ime = tekst(au.ime)
    var avatar = tekst(au.slika)
      ? '<img class="autor-avatar" src="' + esc(adresaSlike(au.slika)) + '" alt="" width="44" height="44">'
      : '<span class="autor-avatar autor-inicijali" aria-hidden="true">' + esc(inicijali(ime)) + '</span>'
    var imeH = tekst(au.link) ? '<a class="autor-ime" href="' + esc(au.link) + '">' + esc(ime) + '</a>' : '<span class="autor-ime">' + esc(ime) + '</span>'
    return '<div class="autor">' + avatar + '<div class="autor-tekst">' + imeH + (tekst(au.uloga) ? '<span class="autor-uloga">' + esc(au.uloga) + '</span>' : '') + '</div></div>'
  }

  function prikaziClanak(a) {
    if (!C) return
    var naslov = tekst(a.naslov) || 'Naslov vesti'
    C.h1.textContent = naslov
    C.h1.classList.toggle('cms-pregled-prazno', !tekst(a.naslov))
    if (C.mrvica) C.mrvica.textContent = naslov
    document.title = naslov + ' | ORS (pregled)'
    if (C.autor) {
      var novi = document.createElement('div')
      novi.innerHTML = blokAutora(a)
      var el = novi.firstElementChild
      C.autor.replaceWith(el)
      C.autor = el
    }
    if (C.meta) {
      var datum = tekst(a.datum).slice(0, 10)
      var oznake = (Array.isArray(a.teme) ? a.teme : []).filter(function (t) { return teme[t] }).map(function (t) {
        return '<a class="oznaka' + (teme[t][1] ? ' oznaka-roze' : '') + '" href="tema-' + esc(t) + '.html">' + esc(teme[t][0]) + '</a>'
      }).join('')
      C.meta.innerHTML = (datum ? '<time datetime="' + esc(datum) + '">' + esc(lepDatum(datum)) + '</time>' : '<span class="cms-pregled-prazno">Datum nije upisan</span>') + oznake
    }
    if (C.ukratko) {
      C.ukratko.hidden = !tekst(a.ukratko)
      var p = C.ukratko.querySelector('p')
      if (p) p.textContent = tekst(a.ukratko)
    }
    var h = typeof a.html === 'string' ? a.html : ''
    var sl = tekst(a.slika)
    var glavna = ''
    if (sl && h.indexOf(sl.replace(/^\//, '')) < 0) {
      var opis = tekst(a.slika_opis) || alt[sl] || alt['/' + sl.replace(/^\//, '')] || ''
      glavna = '<img class="clanak-slika" src="' + esc(adresaSlike(sl)) + '" alt="' + esc(opis) + '">'
    }
    var dok = (Array.isArray(a.dokumenti) ? a.dokumenti : []).filter(function (d) { return d && tekst(d.fajl) }).map(function (d) {
      var f = tekst(d.fajl)
      var tip = ((/\.([a-z0-9]+)$/i.exec(f) || [])[1] || 'PDF').toUpperCase()
      return '<li><a href="' + esc(adresaSlike(f)) + '"><span class="tip">' + esc(tip) + '</span>' + esc(tekst(d.naziv) || f.split('/').pop()) + '</a></li>'
    }).join('')
    C.telo.innerHTML = glavna + (h.replace(/<[^>]*>/g, '').trim() || /<img/i.test(h) ? ocisti(h) : '<p class="cms-pregled-prazno">Ovde će biti tekst vesti.</p>') + (dok ? '<ul class="fajlovi">' + dok + '</ul>' : '')
    C.telo.querySelectorAll('img').forEach(function (img) {
      img.addEventListener('error', function () { img.classList.add('cms-pregled-slika-ceka'); img.alt = 'Fotografija se još objavljuje i biće vidljiva posle čuvanja.' }, { once: true })
    })
  }

  // ---------------------------------------------------------------- događaji (isto kao lista_dogadjaja u build.py)
  var D = null
  function pripremiDogadjaje() {
    var okvir = document.querySelector('[data-cms-dogadjaji]')
    if (!okvir) return
    var ikona = okvir.querySelector('.dodaj-kal svg')
    D = { lista: okvir.querySelector('ul.dogadjaji'), ikona: ikona ? ikona.outerHTML : '' }
  }

  function datumDogadjaja(d, danas) {
    if (tekst(d.dani)) {
      var dani = d.dani.split(',').map(function (x) { return DANI.indexOf(x.trim()) }).filter(function (x) { return x >= 0 })
      for (var i = 0; i < 7; i++) {
        var t = new Date(danas.getFullYear(), danas.getMonth(), danas.getDate() + i)
        if (dani.indexOf((t.getDay() + 6) % 7) >= 0) return [t.getDate(), MESECI_KRATKO[t.getMonth()], t.getFullYear()]
      }
    }
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(tekst(d.datum))
    if (m) {
      var g = Number(m[1]), mes = Number(m[2]), dn = Number(m[3])
      if (d.svake_godine) g = danas.getFullYear() + ((mes < danas.getMonth() + 1 || (mes === danas.getMonth() + 1 && dn < danas.getDate())) ? 1 : 0)
      return [dn, MESECI_KRATKO[mes - 1], g]
    }
    return [null, null, tekst(String(d.godina == null ? '' : d.godina))]
  }

  function prikaziDogadjaje(lista, istaknuto) {
    if (!D || !D.lista) return
    var danas = new Date()
    var stavke = (Array.isArray(lista) ? lista : []).map(function (d, i) { return { d: d || {}, i: i, k: datumDogadjaja(d || {}, danas) } })
    var red = function (x) { return [tekst(x.d.dani) ? 0 : 1, Number(x.k[2]) || 9999, x.k[1] ? MESECI_KRATKO.indexOf(x.k[1]) : 12, x.k[0] || 32] }
    stavke.sort(function (a, b) {
      var ra = red(a), rb = red(b)
      for (var j = 0; j < ra.length; j++) if (ra[j] !== rb[j]) return ra[j] - rb[j]
      return a.i - b.i
    })
    D.lista.innerHTML = stavke.map(function (x, n) {
      var d = x.d
      var ics = d.ics && tekst(d.ics.ime) ? '<p class="dodaj-kal"><a href="static/kalendar/' + esc(d.ics.ime) + '.ics" download>' + D.ikona + 'Dodaj u kalendar</a></p>' : ''
      var kocka = '<div class="kal"' + (tekst(d.dani) ? ' data-dani="' + esc(d.dani) + '"' : '') + ' aria-hidden="true"><span class="d">' + (x.k[0] || '–') +
        '</span><span class="m">' + esc(x.k[1] || 'uskoro') + '</span><span class="g">' + esc(x.k[2]) + '</span></div>'
      return '<li class="dogadjaj' + (n % 2 ? ' rezeda' : '') + (x.i === istaknuto ? ' cms-pregled-istaknuto' : '') + '" data-cms-indeks="' + x.i + '">' + kocka +
        '<div><h3>' + (tekst(d.naslov) ? ocisti(d.naslov) : '<span class="cms-pregled-prazno">Naslov događaja</span>') + '</h3>' +
        (tekst(d.kada) ? '<p class="kada">' + ocisti(d.kada) + '</p>' : '') + '<p>' + ocisti(d.opis || '') + '</p>' + ics + '</div></li>'
    }).join('')
    var el = D.lista.querySelector('.cms-pregled-istaknuto')
    if (el) el.scrollIntoView({ block: 'center', behavior: 'instant' in document.documentElement.style ? 'instant' : 'auto' })
  }

  // ---------------------------------------------------------------- poruke iz CMS-a
  window.addEventListener('message', function (e) {
    if (!dozvoljeno(e.origin) || !e.data || e.data.ors !== 'pregled') return
    if (e.data.vrsta === 'clanak') prikaziClanak(e.data.sadrzaj || {})
    else if (e.data.vrsta === 'dogadjaji') prikaziDogadjaje(e.data.sadrzaj, e.data.istaknuto)
  })

  // Linkovi iz pregleda se otvaraju u novom prozoru, da okvir u CMS-u ostane na pregledu.
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]')
    if (!a || a.getAttribute('href').charAt(0) === '#') return
    e.preventDefault()
    window.open(a.href, '_blank', 'noopener')
  })

  function kreni() {
    document.documentElement.classList.add('cms-pregled')
    if (/cms-pregled-clanka/.test(location.pathname)) pripremiClanak()
    else pripremiDogadjaje()
    // CMS čeka ovu poruku pa šalje sadržaj (adresa nije poznata unapred: ors-cms ili cms.ors.rs)
    if (window.parent !== window) window.parent.postMessage({ ors: 'pregled-spreman' }, '*')
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', kreni)
  else kreni()
})()
