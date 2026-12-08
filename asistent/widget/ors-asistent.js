/* ORS asistent: widget za sajt (bez biblioteka, ~10 KB).
   Ugrađuje ga asistent/pripremi.py:  <script src="asistent/ors-asistent.js" defer data-server="https://..."></script>
   Razgovor se čuva samo u ovoj kartici pregledača (sessionStorage) i briše se kad se kartica zatvori. */
(function () {
  "use strict";
  var skripta = document.currentScript;
  if (!skripta || window.__orsAsistent) return;
  window.__orsAsistent = true;

  var SERVER = (skripta.getAttribute("data-server") || "").replace(/\/+$/, "");
  // data-server="demo": simulacija u pregledaču, bez servera i bez AI (vidi ors-asistent-demo.js)
  var DEMO = SERVER === "demo";
  // Koren sajta = folder iznad asistent/ (radi i na /lat/ i /en/ stranicama).
  var KOREN = new URL("..", skripta.src).href;
  var lang = (document.documentElement.lang || "sr-Latn").toLowerCase();
  var PISMO = lang.indexOf("cyrl") > -1 ? "cir" : lang.indexOf("en") === 0 ? "en" : "lat";
  var PREFIKS = PISMO === "lat" ? "lat/" : PISMO === "en" ? "en/" : "";   // ćirilica je u korenu sajta
  var KLJUC = "ors-asistent-razgovor";

  var T = {
    lat: {
      dugme: "Pitajte asistenta", naslov: "ORS asistent", zatvori: "Zatvori asistenta",
      demo: "Demo", napomenaDemo: "Ovo je simulacija: umesto odgovora prikazujem izvode iz tekstova sa sajta, bez veštačke inteligencije. Pravi asistent će odgovarati kratko i svojim rečima.",
      uvod: "Zdravo! Odgovaram na pitanja o reumatskim bolestima i radu udruženja, na osnovu tekstova sa ovog sajta.",
      napomena: "Informativni alat, ne zamenjuje lekara. Odgovori mogu imati greške. Pitanja se čuvaju anonimno radi poboljšanja; ne upisujte ime, telefon ni druge lične podatke.",
      polje: "Vaše pitanje", posalji: "Pošalji", salje: "Asistent piše…", obrisi: "Novi razgovor",
      izvori: "Izvori na sajtu:", korisno: "Odgovor je koristan", nekorisno: "Odgovor nije koristan", hvala: "Hvala na oceni.",
      nedostupan: "Asistent trenutno nije dostupan. Pozovite helpera: 060 33 44 692.",
      greska: "Veza je prekinuta. Pokušajte ponovo.",
      predlozi: ["Kako da postanem član?", "Šta je reumatoidni artritis?", "Kako da dobijem pomoć helpera?", "Koji događaji su uskoro?"],
    },
    cir: {
      dugme: "Питајте асистента", naslov: "ОРС асистент", zatvori: "Затвори асистента",
      demo: "Демо", napomenaDemo: "Ово је симулација: уместо одговора приказујем изводе из текстова са сајта, без вештачке интелигенције. Прави асистент ће одговарати кратко и својим речима.",
      uvod: "Здраво! Одговарам на питања о реуматским болестима и раду удружења, на основу текстова са овог сајта.",
      napomena: "Информативни алат, не замењује лекара. Одговори могу имати грешке. Питања се чувају анонимно ради побољшања; не уписујте име, телефон ни друге личне податке.",
      polje: "Ваше питање", posalji: "Пошаљи", salje: "Асистент пише…", obrisi: "Нови разговор",
      izvori: "Извори на сајту:", korisno: "Одговор је користан", nekorisno: "Одговор није користан", hvala: "Хвала на оцени.",
      nedostupan: "Асистент тренутно није доступан. Позовите хелпера: 060 33 44 692.",
      greska: "Веза је прекинута. Покушајте поново.",
      predlozi: ["Како да постанем члан?", "Шта је реуматоидни артритис?", "Како да добијем помоћ хелпера?", "Који догађаји су ускоро?"],
    },
    en: {
      dugme: "Ask the assistant", naslov: "ORS assistant", zatvori: "Close the assistant",
      demo: "Demo", napomenaDemo: "This is a simulation: instead of answers it shows excerpts from the site, without artificial intelligence. The real assistant will answer briefly in its own words.",
      uvod: "Hello! I answer questions about rheumatic diseases and the association, based on the texts on this website.",
      napomena: "For information only, not a substitute for a doctor. Answers may contain mistakes. Questions are stored anonymously to improve the service; please don't type your name, phone or other personal details.",
      polje: "Your question", posalji: "Send", salje: "The assistant is typing…", obrisi: "New conversation",
      izvori: "Sources on this site:", korisno: "Helpful answer", nekorisno: "Not helpful", hvala: "Thank you for the feedback.",
      nedostupan: "The assistant is not available right now. Call the helper: +381 60 33 44 692.",
      greska: "The connection was interrupted. Please try again.",
      predlozi: ["How do I become a member?", "What is rheumatoid arthritis?", "How can the helper help me?", "What events are coming up?"],
    },
  }[PISMO];

  // ---------- pomoćne ----------
  function el(tag, attrs, deca) {
    var e = document.createElement(tag);
    for (var k in attrs || {}) {
      if (k === "text") e.textContent = attrs[k];
      else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), attrs[k]);
      else e.setAttribute(k, attrs[k]);
    }
    (deca || []).forEach(function (d) { if (d) e.appendChild(d); });
    return e;
  }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function adresa(url) { return KOREN + PREFIKS + url; }

  // Mali, bezbedan prikaz teksta: pasusi, liste sa "- ", **podebljano**, [n] kao link na izvor.
  function prikazi(tekst, izvori) {
    var mapa = {};
    (izvori || []).forEach(function (i) { mapa[i.n] = i; });
    function linija(s) {
      s = esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
      return s.replace(/\[(\d{1,2})\]/g, function (m, n) {
        var i = mapa[n];
        if (!i) return izvori ? "" : '<span class="orsa-ref">[' + n + "]</span>";
        return '<a class="orsa-ref" href="' + esc(adresa(i.url)) + '" title="' + esc(i.naslov) + '">[' + n + "]</a>";
      });
    }
    var html = "", lista = false;
    tekst.split(/\n/).forEach(function (red) {
      var r = red.trim();
      var stavka = /^[-*•]\s+/.test(r) || /^\d+[.)]\s+/.test(r);
      if (stavka) {
        if (!lista) { html += "<ul>"; lista = true; }
        html += "<li>" + linija(r.replace(/^([-*•]|\d+[.)])\s+/, "")) + "</li>";
        return;
      }
      if (lista) { html += "</ul>"; lista = false; }
      if (r) html += "<p>" + linija(r.replace(/^#+\s*/, "")) + "</p>";
    });
    if (lista) html += "</ul>";
    return html;
  }

  // ---------- stanje ----------
  var istorija = [];
  try { istorija = JSON.parse(sessionStorage.getItem(KLJUC) || "[]"); } catch (e) { istorija = []; }
  function sacuvaj() { try { sessionStorage.setItem(KLJUC, JSON.stringify(istorija.slice(-20))); } catch (e) {} }

  // ---------- izgled ----------
  var otvori = el("button", { type: "button", class: "orsa-otvori", "aria-expanded": "false", "aria-controls": "orsa-panel" }, [
    el("span", { class: "orsa-ikona", "aria-hidden": "true" }),
    el("span", { text: T.dugme }),
  ]);
  var poruke = el("div", { class: "orsa-poruke", role: "log", "aria-live": "polite", "aria-relevant": "additions" });
  var polje = el("textarea", { id: "orsa-polje", rows: "2", maxlength: "800", placeholder: T.polje, "aria-label": T.polje, autocomplete: "off" });
  var posalji = el("button", { type: "submit", class: "orsa-posalji" }, [el("span", { text: T.posalji })]);
  var forma = el("form", { class: "orsa-forma" }, [polje, posalji]);
  var status = el("p", { class: "orsa-status vidljivo-samo-citacu", role: "status" });
  var naslovId = "orsa-naslov";
  var panel = el("section", { id: "orsa-panel", class: "orsa-panel", role: "dialog", "aria-labelledby": naslovId, hidden: "" }, [
    el("header", { class: "orsa-glava" }, [
      el("h2", { id: naslovId }, [document.createTextNode(T.naslov + " "), DEMO ? el("span", { class: "orsa-demo", text: T.demo }) : null]),
      el("button", { type: "button", class: "orsa-novi", text: T.obrisi, onclick: noviRazgovor }),
      el("button", { type: "button", class: "orsa-zatvori", "aria-label": T.zatvori, onclick: zatvori }, [
        el("span", { "aria-hidden": "true", text: "×" }),
      ]),
    ]),
    el("p", { class: "orsa-napomena", text: DEMO ? T.napomenaDemo : T.napomena }),
    poruke,
    status,
    forma,
  ]);
  var koren = el("div", { class: "orsa", lang: document.documentElement.lang || "sr-Latn" }, [otvori, panel]);
  document.body.appendChild(koren);

  function pocetak() {
    poruke.innerHTML = "";
    poruke.appendChild(el("div", { class: "orsa-msg orsa-asistent" }, [el("p", { text: T.uvod })]));
    if (!istorija.length) {
      var p = el("div", { class: "orsa-predlozi" });
      T.predlozi.forEach(function (q) {
        p.appendChild(el("button", { type: "button", text: q, onclick: function () { pitaj(q); } }));
      });
      poruke.appendChild(p);
    }
    istorija.forEach(function (m) {
      if (m.uloga === "korisnik") dodajPitanje(m.tekst);
      else dodajOdgovor().postavi(m.tekst, m.izvori || [], null);
    });
  }

  function otvoriPanel() {
    panel.hidden = false;
    otvori.setAttribute("aria-expanded", "true");
    koren.classList.add("orsa-otvoren");
    if (!poruke.childNodes.length) pocetak();
    poruke.scrollTop = poruke.scrollHeight;
    polje.focus();
  }
  function zatvori() {
    panel.hidden = true;
    otvori.setAttribute("aria-expanded", "false");
    koren.classList.remove("orsa-otvoren");
    otvori.focus();
  }
  function noviRazgovor() {
    istorija = [];
    sacuvaj();
    pocetak();
    polje.focus();
  }
  otvori.addEventListener("click", function () { panel.hidden ? otvoriPanel() : zatvori(); });
  panel.addEventListener("keydown", function (e) { if (e.key === "Escape") { e.preventDefault(); zatvori(); } });

  function dodajPitanje(t) {
    poruke.appendChild(el("div", { class: "orsa-msg orsa-korisnik" }, [el("p", { text: t })]));
  }

  function dodajOdgovor() {
    var hitno = el("div", { class: "orsa-hitno", role: "alert", hidden: "" });
    var telo = el("div", { class: "orsa-telo" });
    var dno = el("div", { class: "orsa-dno" });
    var kutija = el("div", { class: "orsa-msg orsa-asistent" }, [hitno, telo, dno]);
    poruke.appendChild(kutija);
    return {
      hitno: function (t) { hitno.innerHTML = prikazi(t); hitno.hidden = false; },
      pisi: function (t) { telo.innerHTML = prikazi(t) + '<span class="orsa-kursor" aria-hidden="true"></span>'; },
      postavi: function (t, izvori, id) {
        telo.innerHTML = prikazi(t, izvori);
        dno.innerHTML = "";
        if (izvori && izvori.length) {
          var ul = el("ul");
          izvori.forEach(function (i) {
            ul.appendChild(el("li", {}, [
              el("span", { class: "orsa-br", text: "[" + i.n + "] " }),
              el("a", { href: adresa(i.url), text: i.naslov + (i.odeljak ? ": " + i.odeljak : "") }),
            ]));
          });
          dno.appendChild(el("div", { class: "orsa-izvori" }, [el("p", { text: T.izvori }), ul]));
        }
        if (id) dno.appendChild(ocene(id));
      },
      greska: function (t) { telo.innerHTML = '<p class="orsa-greska">' + esc(t) + "</p>"; },
    };
  }

  function ocene(id) {
    var w = el("div", { class: "orsa-ocena" });
    function oceni(o) {
      fetch(SERVER + "/ocena", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id: id, ocena: o }) }).catch(function () {});
      w.innerHTML = "";
      w.appendChild(el("p", { text: T.hvala }));
    }
    w.appendChild(el("button", { type: "button", "aria-label": T.korisno, title: T.korisno, onclick: function () { oceni(1); } }, [el("span", { "aria-hidden": "true", text: "👍" })]));
    w.appendChild(el("button", { type: "button", "aria-label": T.nekorisno, title: T.nekorisno, onclick: function () { oceni(-1); } }, [el("span", { "aria-hidden": "true", text: "👎" })]));
    return w;
  }

  // ---------- slanje ----------
  var radi = false;
  forma.addEventListener("submit", function (e) { e.preventDefault(); pitaj(polje.value); });
  polje.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); pitaj(polje.value); }
  });

  var demoSkripta = null;
  function demoOdgovor(tekst, prethodna, obradi) {
    if (!demoSkripta) {
      demoSkripta = new Promise(function (ok, ne) {
        var sc = document.createElement("script");
        sc.src = new URL("ors-asistent-demo.js", skripta.src).href;
        sc.onload = ok; sc.onerror = ne;
        document.head.appendChild(sc);
      });
    }
    return demoSkripta.then(function () {
      return window.ORSAsistentDemo.odgovori(tekst, PISMO, prethodna, obradi, new URL("demo-indeks.json", skripta.src).href);
    });
  }

  function pitaj(tekst) {
    tekst = (tekst || "").trim();
    if (!tekst || radi) return;
    var pred = poruke.querySelector(".orsa-predlozi");
    if (pred) pred.remove();
    polje.value = "";
    dodajPitanje(tekst);
    var odg = dodajOdgovor();
    poruke.scrollTop = poruke.scrollHeight;
    if (!SERVER) { odg.greska(T.nedostupan); return; }

    radi = true;
    posalji.disabled = true;
    poruke.setAttribute("aria-busy", "true");
    status.textContent = T.salje;
    var prethodna = istorija.slice(-6).map(function (m) { return { uloga: m.uloga, tekst: m.tekst }; });
    var odgovor = "", izvori = [], id = null, zavrseno = false, greska = null;

    function obradi(dogadjaj, podaci) {
      if (dogadjaj === "tekst") { odgovor += podaci.tekst; odg.pisi(odgovor); }
      else if (dogadjaj === "zameni") { odgovor = podaci.tekst; odg.pisi(odgovor); }
      else if (dogadjaj === "hitno") odg.hitno(podaci.tekst);
      else if (dogadjaj === "kraj") { izvori = podaci.izvori || []; id = podaci.id || null; zavrseno = true; }
      else if (dogadjaj === "greska") { greska = podaci.tekst; }
      var blizu = poruke.scrollHeight - poruke.scrollTop - poruke.clientHeight < 120;
      if (blizu) poruke.scrollTop = poruke.scrollHeight;
    }

    var zahtev = DEMO ? demoOdgovor(tekst, prethodna, obradi) : (fetch(SERVER + "/pitaj", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pitanje: tekst, istorija: prethodna, pismo: PISMO }),
    }).then(function (r) {
      if (!r.ok || !r.body) throw new Error("HTTP " + r.status);
      var citac = r.body.getReader(), dek = new TextDecoder(), buf = "";
      function korak() {
        return citac.read().then(function (x) {
          if (x.done) return;
          buf += dek.decode(x.value, { stream: true });
          var delovi = buf.split("\n\n");
          buf = delovi.pop();
          delovi.forEach(function (d) {
            var ev = "message", data = "";
            d.split("\n").forEach(function (l) {
              if (l.indexOf("event:") === 0) ev = l.slice(6).trim();
              else if (l.indexOf("data:") === 0) data += l.slice(5).trim();
            });
            try { obradi(ev, JSON.parse(data)); } catch (e) {}
          });
          return korak();
        });
      }
      return korak();
    }));
    zahtev.catch(function () {
      greska = greska || T.greska;
    }).then(function () {
      var blizu = poruke.scrollHeight - poruke.scrollTop - poruke.clientHeight < 160;
      if (greska && !odgovor) odg.greska(greska);
      else {
        odg.postavi(odgovor, izvori, zavrseno ? id : null);
        if (greska) poruke.lastChild.querySelector(".orsa-telo").insertAdjacentHTML("beforeend", '<p class="orsa-greska">' + esc(greska) + "</p>");
        istorija.push({ uloga: "korisnik", tekst: tekst });
        istorija.push({ uloga: "asistent", tekst: odgovor, izvori: izvori });
        sacuvaj();
      }
      if (blizu) poruke.scrollTop = poruke.scrollHeight;
      radi = false;
      posalji.disabled = false;
      poruke.setAttribute("aria-busy", "false");
      status.textContent = "";
      polje.focus();
    });
  }
})();
