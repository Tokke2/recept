/* ============================================================
   PLATS: /assets/recept.js  (assets-mappen i repo-roten)
   ============================================================
   CENTRAL RECEPTMODUL v2 – Mitt Maskinkök
   ============================================================
   Laddas automatiskt av assets/site.js på alla receptsidor.
   (Energikostnad hanteras av assets/energi.js – INTE här.)

   👨‍🍳 KOCKLÄGE v2 – byggs automatiskt av receptets <ol>-steg:
   ✔ Progressbar + stegräknare
   ✔ AUTOMATISKA TIMERS: "50 min" / "30 sek" i stegtexten blir
     klickbara knappar → nedräkning med pip + blinkning
   ✔ 🔊 Uppläsning av steget (svensk röst, perfekt med mjöliga händer)
   ✔ 🧾 Ingredienspanel – kika på ingredienserna utan att lämna steget
   ✔ Svepgester på mobil (vänster/höger)
   ✔ A+/A− textstorlek (sparas)
   ✔ Nytt kockpass börjar om vid stängning och öppning
   ✔ Skärmen hålls tänd (Wake Lock, återtas när fliken fokuseras)
   ✔ Piltangenter, mellanslag, Escape
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_RECEPT_LOADED) return;
  window.__MK_RECEPT_LOADED = true;

  /* ================== SAMLA STEGEN ================== */
  var steps = [];
  document.querySelectorAll('.card ol li, .machine-step ol li').forEach(function (li) {
    var section = li.closest('.card');
    var heading = section ? ((section.querySelector('h2') || {}).textContent || '') : '';
    steps.push({ text: li.innerHTML, plain: li.textContent, section: heading.trim(), done: false });
  });
  /* 🐛 FIX "kockläge funkar inte": recept skapade via nytt-recept.html
     kan ha TOM <ol> – stegen bor då i .machine-step-rutorna. Bygg stegen
     av maskinstegen istället så kockläget alltid finns. */
  if (!steps.length) {
    document.querySelectorAll('.machine-step').forEach(function (ms) {
      var h = (ms.querySelector('h3') || {}).textContent || '';
      var why = (ms.querySelector('.why') || {}).textContent || '';
      if (!h.trim() && !why.trim()) return;
      var card = ms.closest('.card');
      var heading = card ? ((card.querySelector('h2') || {}).textContent || '') : '';
      steps.push({
        text: '<b>' + h.trim() + '</b>' + (why ? '<div style="font-size:.7em;opacity:.85;margin-top:12px;">' + why.trim() + '</div>' : ''),
        plain: h.trim() + '. ' + why.trim(),
        section: heading.trim() || '⚙️ Maskinsteg', done: false, maskin: h.trim(), receptSteg: steps.length + 1
      });
    });
  }
  if (!steps.length) return;

  /* ================== 🔧 MASKINVAL I KOCKLÄGET ==================
     Flera maskiner kan väljas samtidigt och kopplas till varje receptsteg.
     Entydiga stegnummer och ägarens uttryckliga alternativ ger ändringsbara
     förslag. Program byts bara när kopplingen och uppgifterna är entydiga;
     övriga tider och testade recepttider hålls separata.
     Alla val och kopplingar nollställs när kockpasset stängs/öppnas. */
  var escM = function (t) { return String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
  var MK_META = (function () {
    var m = (document.querySelector('meta[name="recept:maskiner"]') || {}).content || '';
    var prim = [], alt = [], kopplingar = [], allaPrimNumrerade = true, senastePrim = '';
    m.split(' | ').forEach(function (seg) {
      seg = seg.trim();
      var arAlt = /^Alternativ:\s*/i.test(seg);
      if (arAlt) seg = seg.replace(/^Alternativ:\s*/i, '');
      var i = seg.indexOf('·');
      if (i < 0) return;
      var namn = seg.slice(0, i).trim().replace(/^(?:Steg \d+|[^·:]+):\s*/, '');
      var info = seg.slice(i + 1).trim();
      if (!namn) return;
      if (arAlt) alt.push({ namn: namn, info: info, ersatter: senastePrim });
      else {
        senastePrim = namn;
        var match = seg.match(/^Steg\s+(\d+)\s*:/i);
        if (match) kopplingar.push({ steg: Number(match[1]), namn: namn });
        else allaPrimNumrerade = false;
        if (!prim.some(function (p) { return p.namn === namn; })) prim.push({ namn: namn, info: info });
      }
    });
    /* 🤝 Maskinkopplaren (ägarens order 2026-12-27: "robot som granskar
       alla program på alla maskiner och lägger in dom på passande
       recept, fast man ska ändå i kockläget välja vilken maskin man
       har"): robotägda programförslag ur recept:maskinalt läggs som
       ALTERNATIV i STEG 1 – efter ägarens egna. Valet görs alltid här
       i kockläget; receptets egna steg RÖRS aldrig av roboten. */
    var mAlt = (document.querySelector('meta[name="recept:maskinalt"]') || {}).content || '';
    mAlt.split(' | ').forEach(function (seg) {
      seg = seg.trim();
      if (!seg) return;
      var i = seg.indexOf('·');
      if (i < 0) return;
      var namn = seg.slice(0, i).trim();
      var info = seg.slice(i + 1).trim();
      if (!namn) return;
      if (prim.some(function (p) { return p.namn === namn; }) ||
          alt.some(function (a) { return a.namn === namn; })) return;
      /* Maskindatabasen anger uttryckligen PF240E40 som modellnamn
         för PF240E. Kopiera relationen bara när även programnumret stämmer. */
      var modell = ['tefal pf240e40', 'tefal pain & delices pf240e'];
      var lik = alt.find(function (a) {
        var aProg = a.info.match(/^\s*(\d+)\./), bProg = info.match(/^\s*(\d+)\./);
        return modell.indexOf(a.namn.toLowerCase()) >= 0 && modell.indexOf(namn.toLowerCase()) >= 0 &&
          aProg && bProg && aProg[1] === bProg[1] && a.ersatter;
      });
      alt.push({ namn: namn, info: info, ersatter: lik ? lik.ersatter : '' });
    });
    /* Koppla bara när samtliga primärmaskiner har entydiga stegnummer.
       Alternativförslag har ingen säker stegkoppling och kopplas manuellt. */
    kopplingar.sort(function (a, b) { return a.steg - b.steg; });
    if (!allaPrimNumrerade || kopplingar.some(function (k, i) {
      return k.steg < 1 || k.steg > steps.length || (i && k.steg === kopplingar[i - 1].steg);
    })) kopplingar = [];
    return { prim: prim, alt: alt, kopplingar: kopplingar };
  })();
  /* maskin-nyckelord för matchning ("Clatronic BBA 3774" → "clatronic") */
  function maskinNyckel(namn) {
    var w = String(namn || '').split(/\s+/).filter(Boolean);
    if (w[0] && w[0].length >= 4) return w[0].toLowerCase();
    /* 🐛 härdad: tom/undefined in → tom nyckel (kastar ALDRIG – ett kast
       här dödade hela kockläget och lämnade en tom mörk ruta) */
    return (w.slice(0, 2).join(' ') || String(namn || '')).toLowerCase();
  }
  /* varje steg får .maskin = närmast föregående ⚙️ machine-step-rubrik */
  (function () {
    var senaste = '', i = 0;
    document.querySelectorAll('.machine-step, .card ol li, .machine-step ol li').forEach(function (el) {
      if (el.matches('.machine-step')) {
        var h = el.querySelector('h3');
        senaste = h ? h.textContent.trim() : '';
        return;
      }
      if (i < steps.length) { steps[i].maskin = senaste; steps[i].receptSteg = i + 1; }
      i++;
    });
  })();
  var VALJ_LS = 'mk-maskin-valj';
  /* Bara under pågående pass. Varje steg har egna maskinkopplingar. */
  var valdaMaskiner = [];
  function maskinObj(namn) {
    var m = MK_META.prim.concat(MK_META.alt).find(function (x) { return x.namn === namn; });
    if (m) return m;
    if (!MK_META.prim.length && !MK_META.alt.length && reservMaskiner().indexOf(namn) !== -1) return { namn: namn, info: '' };
    return null;
  }
  function forvalForSteg(st) {
    if (!st.receptSteg) return '';
    var k = MK_META.kopplingar.filter(function (x) { return x.steg <= st.receptSteg; }).pop();
    return k ? k.namn : '';
  }
  /* Modellnamnet måste stämma helt, inte bara fabrikatet. */
  function primarForSteg(st) {
    var n = forvalForSteg(st);
    if (n) return MK_META.prim.find(function (p) { return p.namn === n; }) || null;
    var rubrik = stegRubrikMaskin(st.maskin).toLowerCase();
    if (!rubrik) return null;
    var träffar = MK_META.prim.filter(function (p) { return stegRubrikMaskin(p.namn).toLowerCase() === rubrik; });
    return träffar.length === 1 ? träffar[0] : null;
  }
  function koppladeMaskiner(st) {
    var original = primarForSteg(st);
    return valdaMaskiner.filter(function (namn) {
      if (st.maskinKoppling && Object.prototype.hasOwnProperty.call(st.maskinKoppling, namn)) return st.maskinKoppling[namn];
      if (original && original.namn === namn) return true;
      var m = maskinObj(namn);
      /* Ägarens uttalade alternativ till just denna maskin – aldrig
         varumärkesgissning eller ett orelaterat robotförslag. */
      return !!(m && m.ersatter && original && m.ersatter === original.namn && valdaMaskiner.indexOf(original.namn) < 0);
    });
  }
  function programUppgift(info) {
    info = String(info || '');
    var m = info.match(/^\s*(\d{1,2})\.\s*/);
    if (!m) return null;
    var tider = findTimes(info);
    if (tider.length > 1 || /(?:\d\s*[–-]\s*\d|\d\s+till\s+\d)/i.test(info)) return null;
    var t = tider.length === 1 ? tider[0] : null;
    var slut = t ? info.indexOf(t.label) : info.length;
    var namn = info.slice(m[0].length, slut).replace(/\s*\(programförslag[^)]*\)/ig, '').replace(/[\s·,–-]+$/, '').trim();
    if (!namn || namn.length > 80) return null;
    return { nr: m[1], namn: namn, tid: t };
  }
  /* Verifiering gäller endast det uttryckligen testade programmet.
     Robotens generella ”ej provlagat”-text får inte motsäga den. */
  function verifieratProgram(namn, info) {
    var maskin = null;
    try { if (window.__MK_MASKIN_ID) maskin = window.__MK_MASKIN_ID(namn); } catch (e) {}
    var id = maskin && maskin.id;
    if (!id && ['tefal pf240e40', 'tefal pain & delices pf240e'].indexOf(String(namn).toLowerCase()) >= 0) id = 'tefal-pain-delices-pf240e';
    var el = document.querySelector('meta[name="recept:testad"]'), prog = programUppgift(info);
    if (!id || !el || !prog) return '';
    var delar = String(el.content || '').split('|');
    for (var i = 0; i < delar.length; i++) {
      var pos = delar[i].indexOf(':');
      if (pos < 0 || delar[i].slice(0, pos).trim() !== id) continue;
      var txt = delar[i].slice(pos + 1).trim();
      var nummer = txt.match(/^(?:program\s*)?(\d{1,2})(?:\.|\b)/i);
      if (nummer && nummer[1] === prog.nr) return txt;
    }
    return '';
  }
  function regexOrd(s) { return String(s).replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  /* Ändra enbart uttryckligt angivet ursprungsprogram och dess exakta
     totaltid. Andra fas-/temperaturtider räknas aldrig om på gissning. */
  function stegVisning(st) {
    var original = { text: st.text, plain: st.plain, kontroll: false, bytt: false, programtid: null };
    if (!st.receptSteg) return original;
    var prim = primarForSteg(st), länkade = koppladeMaskiner(st);
    if (!länkade.length) return original;
    if (!prim) {
      var rubrik = stegRubrikMaskin(st.maskin).toLowerCase();
      var samma = länkade.length === 1 && rubrik && stegRubrikMaskin(länkade[0]).toLowerCase() === rubrik;
      if (!samma && (/\bprogram(?:met)?\b/i.test(st.plain) || findTimes(st.plain).length || /\d\s*°/.test(st.plain))) original.kontroll = true;
      return original;
    }
    if (länkade.length === 1 && länkade[0] === prim.namn) {
      var pp = programUppgift(prim.info);
      var pm = pp && new RegExp('\\bprogram(?:met)?\\s*' + regexOrd(pp.nr) + '(?!\\d)', 'i');
      if (pm && pm.test(st.plain) && pp.tid && !/ej timer/i.test(prim.info)) {
        original.programtid = pp.tid; original.maskin = prim.namn;
      }
      return original;
    }
    if (länkade.length !== 1) {
      if (/\bprogram(?:met)?\b/i.test(st.plain) || findTimes(st.plain).length) original.kontroll = true;
      return original;
    }
    var vald = maskinObj(länkade[0]);
    var före = programUppgift(prim.info), efter = vald && programUppgift(vald.info);
    var förstaOrd = före && före.namn.match(/^[a-zåäö0-9-]+/i);
    var heltNamn = före && före.namn.split(/\s+/).map(regexOrd).join('\\s+');
    var matcha = före && new RegExp('\\bprogram(?:met)?\\s*' + regexOrd(före.nr) + '(?!\\d)' +
      (förstaOrd ? '(?:\\s*\\.?\\s*(?:' + heltNamn + '|' + regexOrd(förstaOrd[0]) + ')(?:\\s*\\([^)]*\\))?)?' : ''), 'gi');
    var p = String(st.plain || '');
    var negation = /(?:inte|ej|aldrig|undvik)\b[^.!?]{0,80}\bprogram(?:met)?\b/i.test(p);
    if (vald && vald.ersatter === prim.namn && före && efter && matcha && !negation && matcha.test(p)) {
      matcha.lastIndex = 0;
      p = p.replace(matcha, 'Program ' + efter.nr + ' ' + efter.namn);
      if (före.tid && efter.tid) {
        var total = new RegExp('(\\bProgram\\s*' + regexOrd(efter.nr) + '(?!\\d)[^.!?]{0,80}?)' + regexOrd(före.tid.label), 'i');
        p = p.replace(total, function (_, början) { return början + efter.tid.label; });
      }
      return { text: escM(p), plain: p, kontroll: true, bytt: true, programtid: /ej timer/i.test(vald.info) ? null : efter.tid, maskin: vald.namn };
    }
    /* Inget säkert programbyte: behåll originalet tydligt märkt och gör
       inte dess tider till klickbara för den andra maskinen. */
    if (/\bprogram(?:met)?\b/i.test(p) || findTimes(p).length || /\d\s*°/.test(p)) original.kontroll = true;
    return original;
  }

  /* ⏱️ EGEN TID PER MASKIN (ägarens order 2026-12-26: "kunna ange tid
     per maskin" – när man bakar/lagar): maskinstegen har programmets
     standardtid, men man kör ofta en annan (42 min i stället för 50).
     Tiden skrivs in i 🔧 STEG 1-raden i kockläget, sparas per recept +
     maskin och ger en grön "Din tid"-rad med ▶ Starta-timer i maskinstegen. */
  /* 🧪 TESTADE TIDER (ägarorder 2026-12-27: "Ej kunna ange tid på steg 1,
     endast admin ska kunna göra det, ska endast visas om det finns –
     annars stå att det ej är testat än"): tiden per recept+maskin sätts
     ENDAST i adminpanelen (json/kocktider.json, committas av ⏱️-fliken).
     Kockläget visar tiden bara NÄR den finns – annars "🧪 Ej testad än".
     gamla mk-kocktid-värden i localStorage läses endast som reserv så
     ägarens egna tider från innan admin-fliken överlever (skrivs aldrig
     härifrån längre). */
  var KOCKTIDER = {};   /* maskinnyckel → minuter (ur adminpanelens databas) */
  (function lasaKocktider() {
    var fil = 'recept';
    try { fil = decodeURIComponent(location.pathname.split('/').pop() || 'recept'); } catch (e0) {}
    function app(d) {
      try {
        var t = (d && d.tider) || {};
        KOCKTIDER = t[fil] || {};
        if (overlay && steps[0] && steps[0].isMaskinval) { try { render(); } catch (e2) {} }
      } catch (e1) {}
    }
    try {
      fetch((window.__MK_ROT || '../') + 'json/kocktider.json?_=' + Date.now())
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(app).catch(function () {});
    } catch (eF) {}
  })();
  /* ⚙️-stegrubrik → rent maskinnamn ("⚙️ Clatronic … · Program 8 · 1:30 h"
     → "Clatronic BBA 3774"): ·-svansen FÖRE kolon-prefixet ("1:30 h"
     klyvs aldrig på kolonet), inledande emoji + parenteser bort */
  function stegRubrikMaskin(rubrik) {
    return String(rubrik || '').replace(/\s*·[\s\S]*$/, '').replace(/^[^:]+:\s*/, '')
      .replace(/\([^)]*\)/g, ' ').replace(/^[^a-zA-ZåäöÅÄÖ0-9]+/, '').replace(/\s+/g, ' ').trim();
  }
  function kockTidNyckel(mnamn) {
    var fil = 'recept';
    try { fil = decodeURIComponent(location.pathname.split('/').pop() || 'recept'); } catch (e) {}
    return 'mk-kocktid:' + fil + ':' + String(mnamn || '').toLowerCase().replace(/\s+/g, ' ').trim();
  }
  function hamtaKockTid(mnamn) {
    var k = String(mnamn || '').toLowerCase().replace(/\s+/g, ' ').trim();
    if (k && KOCKTIDER[k] > 0 && KOCKTIDER[k] <= 1440) return KOCKTIDER[k];   /* adminpanelen vinner */
    try { var v = parseInt(localStorage.getItem(kockTidNyckel(mnamn)), 10); return (v > 0 && v <= 1440) ? v : 0; } catch (e) { return 0; }
  }
  /* receptets maskiner (ur ⚙️-rubrikerna + meta-maskinerna) */
  /* 🐛 FIX 2026-12-27 (ägarens skärmdump: "🔧 30 h" + KLAIF dubbelt i
     tid-listan): stegrubriken städas via stegRubrikMaskin (·-svansen
     FÖRE kolon-prefixet, emoji bort) och dubletter räknas per
     maskinNyckel – meta-namnen (de renaste) får företräde. */
  function receptMaskiner() {
    var ut = [], nycklar = {};
    function laggTill(namn) {
      var k = maskinNyckel(namn);
      if (!namn || !k || nycklar[k]) return;
      nycklar[k] = true;
      ut.push(namn);
    }
    MK_META.prim.concat(MK_META.alt).forEach(function (p) {
      laggTill(p.namn);
    });
    steps.forEach(function (st) {
      var m = stegRubrikMaskin(st.maskin);
      if (m && m.length < 60) laggTill(m);
    });
    return ut;
  }
  /* Utan metadata behålls olika modeller av samma fabrikat som separata val. */
  function reservMaskiner() {
    var namn = [];
    steps.forEach(function (st) {
      var m = stegRubrikMaskin(st.maskin);
      if (m && m.length < 60 && namn.indexOf(m) === -1) namn.push(m);
    });
    return namn;
  }
  /* matchar steg-maskinen till en maskin från receptMaskiner (första ordet: "tefal", "cosori") */
  function kockTidForSteg(maskinStr) {
    if (!maskinStr) return 0;   /* 🐛 steg utan ⚙️-rubrik har ingen .maskin */
    var nk = maskinNyckel(stegRubrikMaskin(maskinStr));   /* 🐛 rubriken städas först ("⚙️ KLAIF …" ≠ "klaif") */
    if (!nk) return 0;
    var m = receptMaskiner().filter(function (mn) { return maskinNyckel(mn) === nk; })
      .filter(function (mn) { return hamtaKockTid(mn) > 0; })[0];
    return m ? hamtaKockTid(m) : 0;
  }

  /* ================== INGREDIENSER (panel + per-steg-mängder) ================== */
  var ingHTML = '';
  var ingTabellEl = null;   /* 🦠 elementet sparas → panelen läses FÄRSKT vid kockläges-öppning (jästtips m.m. kommer med) */
  var ingList = [];   // [{namn, mangd}] för matchning mot stegtext
  /* 🔄 FÄRSKLÄSNING (punkt 132): mängderna läses ur tabellen både vid
     laddning OCH varje gång kockläget öppnas – satsväljarens ×½/×2
     (skala.js) ska synas i "Ställ fram allt"-steget och stegchipsen.
     OBS: textContent läses så mk-skala-spannens SKALADE värden följer med. */
  /* 🧹 REN CELLTEXT (SPEC 226, användarens felrapport: kockläget visade
     "✖ saknas 🔽 Matcha mot..." + HELA rullistan för omatchade
     ingredienser): matchnings-UI:t och övriga radverktyg är no-print/
     select-element – de städas ur en KLON innan texten läses. Endast
     ingrediensens namn/mängd blir kvar (skalade mk-skala-spann och
     jäst/bakpulver-tipsen behålls – de är äkta innehåll). */
  var UI_SKRAP = 'select, button, .mk-saknas, .mk-prodlank, .drop, .mk-rowbtn, .mk-bytsmak, .mk-smakval, .mk-kallval, .mk-gruppval, .mk-ingsub, .no-print';
  function cellText(td) {
    var c = td.cloneNode(true);
    c.querySelectorAll(UI_SKRAP).forEach(function (x) { x.remove(); });
    return c.textContent.replace(/[✕✖]/g, ' ').replace(/\s+/g, ' ').trim();
  }
  /* ✅ AVBOCKNINGSLAGRET (SPEC 197): per recept & webbläsarsession –
     ny session = tom lista (sessionStorage, precis som punkttexten). */
  var AVB_NYCKEL = 'mk-avbock:' + decodeURIComponent(location.pathname.split('/').pop());
  function avbSet() {
    try { return new Set(JSON.parse(sessionStorage.getItem(AVB_NYCKEL) || '[]')); } catch (e) { return new Set(); }
  }
  function avbockad(k) { return avbSet().has(k); }
  function mattNamn(n) { return String(n || '').toLowerCase().replace(/\s+/g, ' ').trim(); }
  function mattNyckel(n) { return 'matt:' + mattNamn(n); }
  function sattAvbock(k, pa) {
    var st = avbSet();
    if (pa) st.add(k); else st.delete(k);
    try { sessionStorage.setItem(AVB_NYCKEL, JSON.stringify([...st])); } catch (e) {}
  }

  function renTabellHtml() {
    var kalla = ingTabellEl;
    if (!kalla) return ingHTML;
    var c = kalla.cloneNode(true);
    c.querySelectorAll(UI_SKRAP).forEach(function (x) { x.remove(); });
    return c.outerHTML;
  }

  function lasIngredienser() {
    ingList = [];
    if (!ingTabellEl) return;
    var rows = ingTabellEl.querySelectorAll('tr');
    for (var ri = 0; ri < rows.length; ri++) {
      var tds = rows[ri].querySelectorAll('td');
      if (tds.length >= 2) {
        var namn = cellText(tds[0]);
        var mangd = cellText(tds[1]);
        if (namn && mangd && !/^total/i.test(namn)) ingList.push({ namn: namn, mangd: mangd });
        continue;
      }
      /* v2-tabell (ingrediens.js): data-namn/data-mangd (reserv om kolumnerna saknas) */
      var dn = rows[ri].getAttribute('data-namn');
      if (dn && !/^total/i.test(dn)) ingList.push({ namn: dn, mangd: rows[ri].getAttribute('data-mangd') || '' });
    }
  }
  var tables = document.querySelectorAll('.card table');
  for (var ti = 0; ti < tables.length; ti++) {
    var card = tables[ti].closest('.card');
    var h = card && card.querySelector('h2');
    if (h && /ingrediens/i.test(h.textContent)) {
      ingHTML = tables[ti].outerHTML;
      ingTabellEl = tables[ti];
      lasIngredienser();
      break;
    }
  }

  /* Matcha ingredienser som nämns i en stegtext (ordstams-jämförelse) */
  function ingredientsInStep(stepText) {
    var st = stepText.toLowerCase();
    return ingList.filter(function (ing) {
      // Rensa namn: ta bort emoji/parenteser, jämför betydande ord (>3 tecken)
      var clean = ing.namn.toLowerCase()
        .replace(/[\u{1F300}-\u{1FAFF}]/gu, '')
        .replace(/\([^)]*\)/g, '');
      var words = clean.split(/[^a-zåäö0-9%-]+/i).filter(function (w) { return w.length > 3; });
      return words.some(function (w) {
        var stem = w.slice(0, Math.max(4, w.length - 2)); // tål böjningar
        return st.indexOf(stem) !== -1;
      });
    });
  }

  /* ================== NYCKLAR & LÄGEN ================== */
  var KEY = 'kock-' + location.pathname.split('/').pop();
  var saved = {};
  try { saved = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) {}
  var idx = 0;
  var fontScale = saved.font || 1;
  var overlay = null, wakeLock = null, timerInt = null;
  window.addEventListener('mk-maskinpark-klar', function () { if (overlay && idx === 0) render(); });
  /* Vald hydrering kan läsas in efter att QR-kockläget redan öppnats. */
  document.addEventListener('mk-hydr-andrad', function () {
    if (overlay) { uppdateraIngSteg(); render(); }
  });

  /* ================== KNAPP ================== */
  /* Exponera kockläget för receptnav-verktygsraden */
  window.__MK_COOK = open;

  /* 🔗 QR-läge (?kock=1, egarens val 2026-12-24 förslag 4): QR-koden
     på receptsidan länkar hit – kockläget öppnas DIREKT vid maskinen. */
  try {
    if (new URLSearchParams(location.search).get('kock') === '1') {
      setTimeout(function () { try { open(); } catch (e1) { if (window.console) console.warn('MK kockläge:', e1); } }, 350);
    }
  } catch (eKock) {}

  /* Kocklägesknappen: 1) verktygsraden om den finns, 2) FAB-menyn (via API,
     inga egna flytande knappar = inga överlapp), 3) sista utväg: egen knapp
     placerad OVANFÖR där FAB/print-knappen bor. */
  var toolbar = document.querySelector('.toolbar');
  if (window.__MK_RECEPTNAV_LOADED || document.getElementById('mk-rnav')) {
    /* 📱 ÄGARORDERN 2026-12-27 ("osynliga chip vid plustecknet i mobilappen
       ska ej finnas"): receptnavet äger kockläget (stor mittknapp i
       #mk-rnav) → INGA extra kockläges-chip i FAB-menyn. */
  } else if (toolbar) {
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'tool-btn';
    btn.innerHTML = '👨‍🍳 Kockläge';
    btn.addEventListener('click', open);
    toolbar.appendChild(btn);
  } else {
    // Vänta in FAB-menyn (app.js laddas parallellt)
    var tries = 0;
    (function hookFab() {
      if (window.__MK_FAB_ADD) {
        window.__MK_FAB_ADD('cook', '👨‍🍳', 'Kockläge', '#e67e22', open);
      } else if (++tries < 25) {
        setTimeout(hookFab, 200);
      } else {
        // FAB finns inte alls → receptnavet kan ha hunnit bygga sin rad
        // (den äger kockläget) – i annat fall: egen knapp som sista utväg
        if (document.getElementById('mk-rnav')) return;
        var b = document.createElement('button');
        b.type = 'button';
        b.className = 'no-print';
        b.innerHTML = '👨‍🍳 Kockläge';
        b.style.cssText = 'position:fixed;bottom:82px;right:22px;z-index:99;background:#e67e22;color:#fff;border:none;border-radius:999px;padding:13px 20px;font-size:.95rem;font-weight:700;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.25);';
        b.addEventListener('click', open);
        document.body.appendChild(b);
      }
    })();
  }

  /* Matcha endast exakta kända modeller mot explicit maskinverifiering.
     Listans ordning påverkar aldrig val, programbyte eller stegkopplingar. */
  function maskinVerifiering(namn) {
    var id = typeof window.__MK_MASKIN_EXAKT === 'function' ? window.__MK_MASKIN_EXAKT(namn) : '';
    if (!id) return [];
    var meta = document.querySelector('meta[name="recept:testad"]');
    return String(meta ? meta.content : '').split('|').map(function (del) {
      var i=del.indexOf(':'); return i>0 ? {key:del.slice(0,i).trim(), info:del.slice(i+1).trim()} : null;
    }).filter(function (v) { return v && v.info && (v.key===id || v.key.indexOf(id+'#')===0); });
  }
  function verifieradeForst(a,b) { return Number(maskinVerifiering(b.namn).length>0)-Number(maskinVerifiering(a.namn).length>0); }

  /* 🔧 Maskinvalet är steg 1: flera valbara maskiner och read-only
     status per vald maskin. Stegkopplingar kan ändras längre ner. */
  function maskinValHtml() {
    function mskB(on) {
      return 'background:' + (on ? '#2980b9' : 'rgba(255,255,255,.15)') + ';color:#fff;border:none;border-radius:9px;padding:7px 12px;font-weight:700;font-size:.8rem;cursor:pointer;font-family:inherit;max-width:100%;overflow-wrap:anywhere;white-space:normal;';
    }
    /* ⏱️ Testad tid – READ-ONLY (ägarorder 2026-12-27: "Ej kunna ange tid
       på steg 1, endast admin ska kunna göra det, ska endast visas om det
       finns – annars stå att det ej är testat än"): inget fält här; tiden
       sätts i adminpanelen (⏱️-fliken → json/kocktider.json). */
    function kockTidStatusRad() {
      return valdaMaskiner.map(function (m) {
        var gt = hamtaKockTid(m), obj = maskinObj(m), provat = obj && verifieratProgram(m, obj.info);
        return '<div style="margin-top:8px;font-size:.8rem;">' + (provat ? '✅ ' + escM(m) + ': program ' + escM(programUppgift(obj.info).nr) + ' verifierat · ' : '') + (gt
          ? '⏱️ Testad tid för <b>' + escM(m) + '</b>: ' + gt + ' min'
          : '🧪 <b>' + escM(m) + '</b>: Tid ej testad än') + '</div>';
      }).join('');
    }
    if (!MK_META.prim.length && !MK_META.alt.length) {
      var rm = reservMaskiner().map(function(namn){return {namn:namn,kind:'prim'};}).sort(verifieradeForst);
      return '<div style="font-size:.85rem;opacity:.85;"><b>🔧 STEG 1:</b> Vilken maskin eller vilka maskiner använder du? Välj flera och koppla dem till stegen.</div>' +
        '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px;">' + rm.map(maskinKnapp).join('') + '</div>' + kockTidStatusRad();
    }
    function maskinKnapp(p) {
      var on=valdaMaskiner.indexOf(p.namn)!==-1, prov=maskinVerifiering(p.namn);
      var label=prov.map(function(v){var variant=v.key.indexOf('#')>=0 ? v.key.split('#')[1] : ''; return (variant ? ({limpa:'Limpa',fralla:'Bitar'}[variant] || variant)+': ' : '')+v.info;}).join(' · ');
      var pn=p.info && programUppgift(p.info), verified=prov.length && prov[0].info.match(/^(?:program\s*)?(\d{1,2})(?:\.|\b)/i);
      if(prov.length && !/\b\d+(?:[:.,]\d+)?\s*(?:min(?:uter)?|h|tim(?:mar)?|s(?:ek(?:under)?)?)\b/i.test(prov[0].info)) {
        label += pn && verified && pn.nr===verified[1] && pn.tid ? ' · standardtid '+pn.tid.label+' (inte uppmätt)' : ' · ingen tid registrerad';
      }
      return '<button class="cmMsk" data-kind="'+escM(p.kind)+'" data-m="'+escM(p.namn)+'" aria-pressed="'+on+'" style="'+mskB(on)+'">'+(prov.length?'✅ ':'')+escM(p.namn)+(on?' ✓':'')+(prov.length?'<span style="display:block;font-weight:400;">'+escM(label)+'</span>':'')+'</button>';
    }
    var ordnade=MK_META.prim.map(function(p){return {namn:p.namn,info:p.info,kind:'prim'};})
      .concat(MK_META.alt.map(function(a){return {namn:a.namn,info:a.info,kind:'alt'};}))
      .filter(function(p) {
        if(p.kind!=='alt' || typeof window.__MK_MASKIN_EXAKT!=='function') return true;
        var id=window.__MK_MASKIN_EXAKT(p.namn);
        return !id || !MK_META.prim.some(function(prim){return window.__MK_MASKIN_EXAKT(prim.namn)===id;});
      }).sort(verifieradeForst);
    return '<div style="font-size:.85rem;opacity:.85;margin-bottom:2px;"><b>🔧 STEG 1:</b> Vilken maskin eller vilka maskiner använder du? Välj flera vid behov. Kontrollera maskin och program vid varje steg; endast tydliga programuppgifter ändras automatiskt.</div>' +
      '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px;">' + ordnade.map(maskinKnapp).join('') + '</div>' + kockTidStatusRad();
  }

  /* ================== ÖPPNA/STÄNG ================== */
  var ingStepAdded = false;
  /* 🔧 STEG 1 = "Välj maskin" (ägarorder 2026-12-27: "Kockläget ska ha
     steg: Välj maskin - ingredienser med kryssfunktion -"): maskinvalet
     är ett RIKTIGT steg i listan (steg 1) och ingredienserna steg 2
     (med kryssrutorna). Panelen ovanför listan visar bara timers/röst/
     radio – ingen vägg av tid-fält längre. */
  var mkValStegAdded = false;
  function uppdateraMaskinValSteg() {
    if (mkValStegAdded) return;
    if (!receptMaskiner().length) return;   /* recept helt utan maskiner → ingen maskinsteg */
    mkValStegAdded = true;
    steps.unshift({
      text: maskinValHtml(),
      plain: 'Välj maskin: ' + receptMaskiner().join(', '),
      section: '🔧 Maskin', done: false, isMaskinval: true
    });
  }
  /* 🔄 Läser tabellen färskt och bygger/uppdaterar "Ställ fram allt"-steget
     (punkt 132/133) – anropas vid öppning OCH när ⚖️-satsen byts i kockläget */
  function uppdateraIngSteg() {
    lasIngredienser();
    if (!ingList.length) return;
    /* ✅ CHECKLISTA (ägarens order 2026-12-26: "Checklista för
       ingredienser man mätt upp") – kryssruta per råvara; bocken bor i
       samma lager som röstbockningen (mk-cock-avb) och följer receptet. */
    var listHtml = '<div style="font-size:.75em;opacity:.85;margin-bottom:10px;display:flex;align-items:center;gap:10px;flex-wrap:wrap;">' +
      '<span style="flex:1;min-width:180px;">Ställ fram allt innan du börjar – ☑️ bockar av det du mätt upp:</span>' +
      /* 🛒 Inköpslista ur kockläget (förslag 22, ägarorder 2026-12-27):
         skalade mängder (×½/×2) går rakt till inköpslistan */
      '<button type="button" class="cmInkop" style="background:#27ae60;color:#fff;border:none;border-radius:9px;padding:7px 12px;font-weight:700;font-size:.9em;cursor:pointer;font-family:inherit;white-space:nowrap;">🛒 Lägg i inköpslistan</button></div>' +
      '<ul class="cmIngLista" style="list-style:none;padding:0;font-size:.85em;line-height:1.8;">' +
      ingList.map(function (ing, ordning) {
        var kk = mattNyckel(ing.namn);
        var pa = avbockad(kk);
        /* 📏 ner/upp endast: namnet BRYTS om istället för att trycka ut
           listan vågrätt (min-width:0 + break-word), mängden får aldrig
           kasseras (flex:0 0 auto) */
        return '<li data-cm-ord="' + ordning + '" style="border-bottom:1px dashed rgba(255,255,255,.25);">' +
          '<label style="display:flex;align-items:center;gap:9px;min-width:0;width:100%;min-height:48px;padding:8px 2px;cursor:pointer;' + (pa ? 'text-decoration:line-through;' : '') + '">' +
          '<input type="checkbox" class="cmMatt" data-namn="' + escM(mattNamn(ing.namn)) + '"' + (pa ? ' checked' : '') +
          ' style="cursor:pointer;flex:0 0 auto;">' +
          '<span style="flex:1;min-width:0;overflow-wrap:break-word;">' + escM(ing.namn) + '</span>' +
          '<b style="min-width:0;max-width:50%;white-space:normal;overflow-wrap:anywhere;text-align:right;">' + escM(ing.mangd) + '</b></label></li>';
      }).join('') + '</ul>';
    /* Endast uttryckligen angivna tips; hitta aktuell skalad mängd i tabellen. */
    var guideMeta = document.querySelector('meta[name="recept:vatskeguide"]');
    var tipsMeta = document.querySelector('meta[name="recept:vatsketips"]');
    var guideIng = guideMeta && ingList.find(function (ig) { return ig.namn === guideMeta.content; });
    if (guideIng && tipsMeta && tipsMeta.content) {
      listHtml += '<div class="cmVatskeguide" style="margin-top:12px;padding:10px 12px;border-left:4px solid #64b5f6;background:rgba(255,255,255,.12);border-radius:8px;font-size:.82em;">💧 <b>Vätskeguide:</b> Börja med ' + escM(guideIng.mangd) + ' ' + escM(guideIng.namn.replace(/\s*\([^)]*\)/g, '')) + '. ' + escM(tipsMeta.content) + '</div>';
    }
    listHtml += RostAPI
      ? '<p style="font-size:.78em;margin-top:10px;">🎙️ Tryck på mikrofonen och säg till exempel ”check ägg” eller ”tillagt ägg”.</p>'
      : '<p style="font-size:.78em;margin-top:10px;">🎙️ Röststyrning stöds inte i denna webbläsare – kryssa i manuellt.</p>';
    var listPlain = 'Ingredienser: ' + ingList.map(function(i){return i.namn + ' ' + i.mangd;}).join(', ');
    if (!ingStepAdded) {
      steps.unshift({ text: listHtml, plain: listPlain,
                      section: '🧾 Ingredienser', done: false, isIngredients: true });
      ingStepAdded = true;
    } else {
      var ingSteg = steps.find(function (st) { return st.isIngredients; });
      if (ingSteg) { ingSteg.text = listHtml; ingSteg.plain = listPlain; }
    }
  }
  /* Ett nytt pass börjar tomt; lagat-historik, textstorlek och aktiva
     timrar är separata och får inte rensas. */
  function nollstallKockpass() {
    idx = 0; saved.idx = 0;
    steps.forEach(function (st) { st.done = false; });
    valdaMaskiner = [];
    steps.forEach(function (st) { delete st.maskinKoppling; });
    try { sessionStorage.removeItem(AVB_NYCKEL); } catch (e) {}
    try { localStorage.removeItem(VALJ_LS); } catch (e2) {}
    save();
  }
  function open() {
    if (overlay) return;
    nollstallKockpass();
    /* 🔄 FÄRSKLÄSNING (punkt 132): mängderna läses om ur tabellen vid
       VARJE öppning – satsväljarens ×½/×2 syns i "Ställ fram allt"
       och stegchipsen (förr lästes de bara en gång vid sidladdning). */
    uppdateraIngSteg();
    /* 🔧 STEG 1 = maskinvalet (ägarorder 2026-12-27) – läggs FÖRE
       ingredienssteget: [1] Välj maskin, [2] Ingredienser (kryss), [3+] steg */
    uppdateraMaskinValSteg();
    /* 🧬 SPEC 298 (förslag 1192): aktiv variant → eget steg i kockläget.
       varianter.js lägger valet i sessionStorage mk-variant-test. */
    steps = steps.filter(function (st) { return !st.isVariant; });
    try {
      var vt = JSON.parse(sessionStorage.getItem('mk-variant-test') || 'null');
      if (vt && vt.namn && location.pathname.indexOf(String(vt.nyckel || '').replace(/^recept\//, '')) !== -1) {
        var ve = function (t) { return String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
        var pos = (steps[0] && steps[0].isMaskinval) ? 1 : 0;
        if (steps[pos] && steps[pos].isIngredients) pos++;   /* efter maskin + ingredienser */
        steps.splice(pos, 0, {
          text: '<b>🧬 Variant: ' + ve(vt.namn) + '</b><div style="font-size:.7em;opacity:.9;margin-top:12px;">' + ve(vt.beskrivning) +
            (vt.ingredienser && vt.ingredienser.length ? '<br>🥕 Extra: ' + ve(vt.ingredienser.join(' · ')) : '') + '</div>',
          plain: 'Variant: ' + vt.namn + '. ' + vt.beskrivning,
          section: '🧬 Variant', done: false, isVariant: true
        });
      }
    } catch (e) {}
    overlay = document.createElement('div');
    overlay.className = 'no-print';
    /* 📱 padding skalar med skärmen + safe-area (iPhone-hak/hemlinje) */
    overlay.style.cssText = 'position:fixed;inset:0;background:#2c3e50;color:#fff;z-index:1000;display:flex;flex-direction:column;box-sizing:border-box;overflow-x:hidden;' +
      'padding:max(clamp(10px,2.5vw,20px),env(safe-area-inset-top)) max(clamp(10px,2.5vw,20px),env(safe-area-inset-right)) ' +
      'max(clamp(10px,2.5vw,20px),env(safe-area-inset-bottom)) max(clamp(10px,2.5vw,20px),env(safe-area-inset-left));font-family:inherit;';
    document.body.appendChild(overlay);
    document.body.style.overflow = 'hidden';
    /* 📏 NER/UPP ENDAST (ägarorder 2026-12-29: "Ej sida fast ner/upp
       endast"): listan ALDRIG vågrät – inget innehåll får vara bredare
       än skärmen (långa ingrediensrader bryts om istället). Ingen vågrät
       pan/scroll, ingen horisontell scrollbar, allt syns. */
    if (!document.getElementById('mk-cm-css')) {
      var st = document.createElement('style');
      st.id = 'mk-cm-css';
      st.textContent = '#cmLista{overflow-x:hidden!important;min-width:0;width:100%;}' +
        '#cmLista .cmKort{max-width:100%;box-sizing:border-box;overflow-wrap:anywhere;}' +
        '#cmLista table{max-width:100%;}' +
        '#cmLista td,#cmLista th{white-space:normal!important;word-break:break-word;}' +
        '#cmLista .cmTid{white-space:normal;max-width:100%;}' +
        '#cmIngPanel table{max-width:100%;table-layout:fixed;}' +
        '#cmIngPanel td,#cmIngPanel th{white-space:normal!important;word-break:break-word;}' +
        /* Egen tydlig checkbox med vit kant runt den mörka ramen – syns
           mot såväl ljus som mörk bakgrund, oberoende av color-scheme. */
        '#cmLista input.cmMatt,#cmIngPanel input.cmIngBox{-webkit-appearance:none;appearance:none;display:inline-grid;place-content:center;width:26px;height:26px;box-sizing:border-box;border:3px solid #172c3c!important;border-radius:5px;background:#fff!important;box-shadow:0 0 0 2px #fff;color:#fff;vertical-align:middle;cursor:pointer;}' +
        '#cmLista input.cmMatt:checked,#cmIngPanel input.cmIngBox:checked{background:#006b32!important;border-color:#006b32!important;}' +
        '#cmLista input.cmMatt:checked::after,#cmIngPanel input.cmIngBox:checked::after{content:"";width:7px;height:13px;border:solid #fff;border-width:0 3px 3px 0;transform:rotate(45deg) translate(-1px,-2px);}' +
        '#cmLista input.cmMatt:focus-visible,#cmIngPanel input.cmIngBox:focus-visible{outline:3px solid #ffbf47;outline-offset:4px;}' +
        '@media (forced-colors:active){#cmLista input.cmMatt,#cmIngPanel input.cmIngBox{-webkit-appearance:auto;appearance:auto;forced-color-adjust:auto;box-shadow:none;}#cmLista input.cmMatt:checked::after,#cmIngPanel input.cmIngBox:checked::after{content:none;}}';
      document.head.appendChild(st);
    }
    getLock();
    document.addEventListener('keydown', keys);
    document.addEventListener('visibilitychange', relock);
    /* 🔄 Svepgesterna bort – lodrät scroll äger botten,
       vågrät svep störde listan (ägarens order: "endast scroll ner upp") */
    /* 🛟 SÄKERHETSNÄT: kraschar render (t.ex. ett oväntat datavärde)
       visar vi en enkel läslig steglista i stället – aldrig en tom
       mörk ruta (v311-läran: ett kast i render var osynligt för
       mönster-testerna men dödade hela kockläget). */
    try {
      render();
    } catch (eR) {
      try {
        overlay.innerHTML = '<div style="padding:22px;font-size:1.05rem;line-height:1.55;overflow-y:auto;height:100%;">' +
          '<b>👨‍🍳 Kockläget – enklare vy</b><div style="opacity:.7;font-size:.85rem;margin:6px 0 12px;">Fullvyn kunde inte byggas (felet loggas) – stegen funkar ändå:</div>' +
          steps.map(function (st, i) {
            return '<div style="margin:10px 0;padding-bottom:10px;border-bottom:1px dashed rgba(255,255,255,.25);"><b>' + (i + 1) + '.</b> ' + String(st.plain || '').replace(/&/g, '&amp;').replace(/</g, '&lt;') + '</div>';
          }).join('') +
          '<button onclick="location.reload()" style="margin-top:14px;padding:11px 18px;border:none;border-radius:10px;background:#27ae60;color:#fff;font-weight:700;cursor:pointer;">🔄 Ladda om sidan</button></div>';
        if (window.console) console.warn('MK kockläge (fallback-vy):', eR);
      } catch (e2) {}
    }

  }

  function close() {
    /* ⏲️ TIMERS ÖVERLEVER STÄNGNING (ägarens order 2026-12-26: "timern
       fortfarande på om du stänger appen") – kockläget kan stängas utan
       att timrarna dör: de räknar vidare (absoluta sluttider i
       localStorage) och visas i en flytande banner med pip när klart.
       Stoppra: ✕ på chipet, 🎤 "stoppa timern" eller ⏹️ i bannern. */
    stopSpeak();
    rostStopp();   /* 🎤 mikrofonen ALLTID av när kockläget stängs */
    nollstallKockpass();
    if (window.__MK_RADIO) window.__MK_RADIO.stopp();   /* 📻 radion ALLTID av när kockläget stängs */
    if (overlay) overlay.remove();
    overlay = null;
    document.body.style.overflow = '';
    document.removeEventListener('keydown', keys);
    document.removeEventListener('visibilitychange', relock);
    if (wakeLock) { try { wakeLock.release(); } catch (e) {} wakeLock = null; }
  }

  function keys(e) {
    if (e.target && /^(INPUT|SELECT|TEXTAREA|BUTTON)$/.test(e.target.tagName)) {
      if (e.key === 'Escape') close();
      return;
    }
    if (e.key === 'ArrowRight' || e.key === ' ') { e.preventDefault(); next(); }
    else if (e.key === 'ArrowLeft') prev();
    else if (e.key === 'Escape') close();
  }
  function next() { if (idx < steps.length - 1) { idx++; save(); paintAktiv(true); } }
  function prev() { if (idx > 0) { idx--; save(); paintAktiv(true); } }
  /* 🔄 paintAktiv: uppdaterar markerat kort + progress + etikett utan att
     bygga om listan (scroll-läget: inga hopp, bara markering + mjuk scroll) */
  function paintAktiv(scrollHit) {
    if (!overlay) return;
    overlay.querySelectorAll('#cmLista .cmKort').forEach(function (k) {
      var ki = parseInt(k.getAttribute('data-i'), 10);
      var on = ki === idx;
      var arIntro = steps[idx] && (steps[idx].isMaskinval || steps[idx].isIngredients);
      var kortIntro = steps[ki] && (steps[ki].isMaskinval || steps[ki].isIngredients);
      k.hidden = arIntro ? !on : !!kortIntro;
      k.classList.toggle('on', on);
      k.style.background = on ? 'rgba(255,255,255,.10)' : 'transparent';
      k.style.border = '2px solid ' + (on ? '#27ae60' : 'transparent');
      var tv = k.querySelector('div:nth-child(2)');
      if (tv) tv.style.fontWeight = on ? 700 : 500;
    });
    var fore = overlay.querySelector('#cmFore');
    var nasta = overlay.querySelector('#cmNasta');
    if (fore) fore.disabled = idx <= 0;
    if (nasta) nasta.disabled = idx >= steps.length - 1;
    var lbl = overlay.querySelector('#cmStegLbl');
    if (lbl) lbl.textContent = 'Steg ' + (idx + 1) + ' av ' + steps.length;
    var prog = overlay.querySelector('#cmProgIn');
    if (prog) prog.style.width = Math.round(((idx + 1) / steps.length) * 100) + '%';
    if (scrollHit) {
      var akt = overlay.querySelector('#cmLista .cmKort[data-i="' + idx + '"]');
      var listEl = overlay.querySelector('#cmLista');
      if (listEl) listEl.scrollTop = (steps[idx] && (steps[idx].isMaskinval || steps[idx].isIngredients)) ? 0 : (akt ? Math.max(0, akt.offsetTop - listEl.offsetTop) : 0);
    }
  }
  /* Bocka endast av genom ett aktivt val – bläddring betyder inte klart. */
  function paintStegKlara() {
    if (!overlay) return;
    var receptsteg = steps.filter(function (st) { return !!st.receptSteg; });
    var klara = receptsteg.filter(function (st) { return st.done; }).length;
    var raknare = overlay.querySelector('#cmKlaraRak');
    if (raknare) raknare.textContent = klara + ' av ' + receptsteg.length + ' receptsteg klara · ' + (receptsteg.length - klara) + ' kvar';
    overlay.querySelectorAll('.cmStegKlar').forEach(function (b) {
      var st = steps[Number(b.getAttribute('data-i'))];
      if (!st || !st.receptSteg) return;
      b.setAttribute('aria-pressed', st.done ? 'true' : 'false');
      b.setAttribute('aria-label', (st.done ? 'Ångra klart för receptsteg ' : 'Markera receptsteg ') + st.receptSteg + (st.done ? '' : ' som klart'));
      b.textContent = st.done ? '✅ Klart – ångra' : '☐ Markera steget klart';
      b.style.background = st.done ? '#006b32' : 'rgba(255,255,255,.15)';
    });
  }
  /* ☑️ synka "mätt upp"-bockarna + räknaren (från panelen/röstbockningen) */
  function syncMatt() {
    if (!overlay) return;
    overlay.querySelectorAll('.cmMatt, .cmIngBox').forEach(function (b) {
      b.checked = avbockad(mattNyckel(b.getAttribute('data-namn')));
      var lab = b.closest('label');
      if (lab) { lab.style.opacity = ''; lab.style.textDecoration = b.checked ? 'line-through' : ''; }
      var row = b.closest('tr');
      if (row && b.classList.contains('cmIngBox')) row.style.textDecoration = b.checked ? 'line-through' : '';
    });
    var panelCount = overlay.querySelector('#cmIngKlar');
    if (panelCount) {
      var panelBoxes = overlay.querySelectorAll('.cmIngBox');
      var nPanel = overlay.querySelectorAll('.cmIngBox:checked').length;
      panelCount.textContent = nPanel ? '· ' + nPanel + '/' + panelBoxes.length + ' blandat' : '';
    }
    sorteraChecklista();
    overlay.querySelectorAll('.cmMattRak').forEach(function (r) {
      var n = ingList.filter(function (ig) { return avbockad(mattNyckel(ig.namn)); }).length;
      r.textContent = n ? n + '/' + ingList.length : '';
    });
  }
  /* Behåll ursprunglig ordning inom vardera gruppen. Använd samma DOM-
     noder så klick, tal och tangentbordsfokus överlever omsorteringen. */
  function sorteraChecklista() {
    if (!overlay) return;
    var fokus = document.activeElement;
    function sortera(rader, boxSel) {
      if (rader.length < 2) return;
      var on = rader.filter(function (r) { var b = r.querySelector(boxSel); return b && b.checked; });
      var off = rader.filter(function (r) { var b = r.querySelector(boxSel); return b && !b.checked; });
      if (on.length + off.length !== rader.length) return;
      var ord = function (a, b) { return +a.getAttribute('data-cm-ord') - +b.getAttribute('data-cm-ord'); };
      var sorted = off.sort(ord).concat(on.sort(ord));
      /* Endast de befintliga radernas platser byts; rubriker rörs aldrig. */
      var parent = rader[0].parentNode;
      var after = rader[rader.length - 1].nextSibling;
      if (rader.some(function (r, i) { return r !== sorted[i]; })) {
        sorted.forEach(function (r) { parent.insertBefore(r, after); });
      }
    }
    var ul = overlay.querySelector('.cmIngLista');
    if (ul) sortera(Array.prototype.slice.call(ul.children), '.cmMatt');
    overlay.querySelectorAll('#cmIngPanel tbody').forEach(function (body) {
      var grupp = [];
      Array.prototype.slice.call(body.children).forEach(function (tr) {
        if (tr.querySelector('.cmIngBox')) grupp.push(tr);
        else { sortera(grupp, '.cmIngBox'); grupp = []; }
      });
      sortera(grupp, '.cmIngBox');
    });
    if (fokus && fokus !== document.activeElement && overlay.contains(fokus) && fokus.focus) {
      try { fokus.focus({preventScroll:true}); } catch (e) { fokus.focus(); }
    }
  }
  function save() { saved.idx = idx; saved.font = fontScale; try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {} }

  function lasbarStegtext(st) {
    var vy = stegVisning(st);
    return (vy.kontroll && !vy.bytt ? 'Kontrollera program och tider för den valda maskinen. Originalsteg: ' : '') + vy.plain +
      (vy.programtid ? ' Angiven programtid: ' + vy.programtid.label + '. Kontrollera maskinens inställning.' : '');
  }

  async function getLock() {
    try { if ('wakeLock' in navigator) wakeLock = await navigator.wakeLock.request('screen'); } catch (e) {}
  }
  function relock() { if (document.visibilityState === 'visible' && overlay) getLock(); }

  /* ================== TIMERS I STEGTEXT ================== */
  var timerLeft = 0, timerLabel = '';
  function findTimes(plain) {
    var out = [], re = /(\d+):([0-5]\d)\s*(h|tim(?:mar)?)\b|(\d+(?:[.,]\d+)?)\s*(minuter|min|sekunder|sek|timmar|tim|h)\b/gi, m;
    while ((m = re.exec(plain))) {
      /* 1:05 h betyder 65 minuter, aldrig 05 h. Ignorera även ett
         felaktigt klockformat i stället för att läsa bara dess svans. */
      if (m.index > 0 && /[:\d]/.test(plain.charAt(m.index - 1))) continue;
      var sec;
      if (m[1] !== undefined) sec = Number(m[1]) * 3600 + Number(m[2]) * 60;
      else {
        var v = parseFloat(m[4].replace(',', '.'));
        var u = m[5].toLowerCase();
        sec = u.indexOf('s') === 0 ? v : (u.indexOf('t') === 0 || u === 'h') ? v * 3600 : v * 60;
      }
      if (sec >= 10 && sec <= 86400) out.push({ label: m[0], sec: Math.round(sec) });
    }
    return out.slice(0, 3);
  }
  /* ⏱️ KLICKBARA STEGTIDER (ägarens önskan 2026-12-23): tider i steget
     ("20 minuter", "1:05 h", "45 min") blir knappar som startar
     multitimern direkt – samma motor som ⏲️-raden. */
  function klickTider(html, plain) {
    var tider = findTimes(plain);
    if (!tider.length) return html;
    var ut = html;
    tider.forEach(function (t) {
      var i = ut.indexOf(t.label);
      if (i === -1) return;
      var btn = '<button class="cmTid" data-sec="' + t.sec + '" data-label="' +
        t.label.replace(/"/g, '&quot;') + '" title="Starta timer ' + t.label + '" ' +
        'style="background:rgba(39,174,96,.25);border:1px solid rgba(255,255,255,.5);color:inherit;' +
        'border-radius:8px;padding:1px 8px;cursor:pointer;font:inherit;font-weight:700;">⏲️ ' +
        t.label + '</button>';
      ut = ut.slice(0, i) + btn + ut.slice(i + t.label.length);
    });
    return ut;
  }
  /* ============================================================
     ⏲️ MULTITIMER (roadmap 3): FLERA namngivna timers samtidigt
     ("Jäsning 90 min" + "Förvärmning 15 min"). Överlever steg-
     byten (renderas i egen fast rad, inte i steg-innehållet).
     Pip + vibration + rödblink när en timer blir klar. ✕ per timer.
     ============================================================ */
  var timers = [];          /* [{id, label, left, done}] */
  var timerInt2 = null;

  /* Webbläsaren kan pausa sidan: inga lokala JS- eller SW-timers är
     garanterade när appen är låst/stängd. Inget behörighetsfönster visas
     utan ett uttryckligt knapptryck. */
  function aviseringFinns() { return typeof window.Notification !== 'undefined'; }
  function uppdateraAviseringStatus() {
    if (!overlay) return;
    var status = overlay.querySelector('#cmAviseringStatus');
    if (!status) return;
    if (!aviseringFinns()) status.textContent = 'Stöds inte här. På iPhone kan avisering kräva att webbappen lagts till på hemskärmen.';
    else if (window.Notification.permission === 'granted') status.textContent = 'Tillåtna i webbläsaren.';
    else if (window.Notification.permission === 'denied') status.textContent = 'Blockerade – ändra i enhetens/webbläsarens inställningar.';
    else status.textContent = 'Tryck för att tillåta aviseringar.';
  }
  function beOmTimerAvisering() {
    if (!aviseringFinns() || window.Notification.permission !== 'default') { uppdateraAviseringStatus(); return; }
    try {
      Promise.resolve(window.Notification.requestPermission()).then(uppdateraAviseringStatus, uppdateraAviseringStatus);
    } catch (e) { uppdateraAviseringStatus(); }
  }
  function timerAvisera(label) {
    if (!aviseringFinns() || window.Notification.permission !== 'granted') return;
    var title = '⏰ Timern är klar';
    var options = { body: String(label || 'Timer'), tag: 'mk-timer-' + String(label || 'timer') };
    function fallback() { try { new window.Notification(title, options); } catch (e) {} }
    try {
      if (navigator.serviceWorker && navigator.serviceWorker.getRegistration) {
        navigator.serviceWorker.getRegistration().then(function (reg) {
          if (reg && reg.showNotification) return reg.showNotification(title, options).catch(fallback);
          fallback();
        }).catch(fallback);
      } else fallback();
    } catch (e) { fallback(); }
  }

  var tickN = 0;
  function tickTimers() {
    var aktiva = false, klaarde = false;
    tickN++;
    timers.forEach(function (t) {
      if (t.done) return;
      t.left = Math.max(0, Math.ceil((t.end - Date.now()) / 1000));
      if (t.left <= 0) {
        t.done = true; klaarde = true;
        beep();
        if (document.visibilityState !== 'visible') timerAvisera(t.label);
        /* 📳 vibration vid timerklart (bättre kockläge – som köksskärmen) */
        try { if (navigator.vibrate) navigator.vibrate([400, 150, 400]); } catch (e2) {}
        if (overlay) {
          overlay.style.background = '#c0392b';
          setTimeout(function () { if (overlay) overlay.style.background = '#2c3e50'; }, 400);
          setTimeout(function () { if (overlay) overlay.style.background = '#c0392b'; }, 800);
          setTimeout(function () { if (overlay) overlay.style.background = '#2c3e50'; }, 1200);
        }
      } else aktiva = true;
    });
    paintTimers();
    if (klaarde || tickN % 10 === 0) sparaTimers();   /* sluttiden sparad → appstängning överlevs */
  }
  function startTimer(sec, label) {
    /* Visa nästa RECEPTSTEG från timersteget, inte från användarens
       senare scrollposition. Texten är inte ett löfte om parallellarbete. */
    var kommande = overlay && steps[idx] && steps[idx].receptSteg
      ? steps.slice(idx + 1).find(function (st) { return !!st.receptSteg; }) : null;
    var nasta = kommande ? String(stegVisning(kommande).plain || '').replace(/\s+/g, ' ').trim() : '';
    if (nasta.length > 220) nasta = nasta.slice(0, 217).trim() + '…';
    var kontext = { recept: location.pathname, start: steps[idx] && steps[idx].receptSteg || 0, steg: kommande ? kommande.receptSteg : 0, text: nasta };
    /* Samma tid på olika steg ska kunna köras som separata timrar. */
    var bef = timers.find(function (t) {
      return t.label === label && !t.done && t.nasta &&
        t.nasta.recept === kontext.recept && t.nasta.start === kontext.start;
    });
    if (bef) { bef.left = sec; bef.end = Date.now() + sec * 1000; bef.nasta = kontext; sparaTimers(); paintTimers(); return; }
    timers.push({ id: Date.now() + Math.random(), label: label, left: sec, end: Date.now() + sec * 1000, done: false, nasta: kontext });
    /* ⏰ HALVVÄGS-PÅMINNELSER (förslag 4, ägarorder 2026-12-27): stegtexter
       som "rör om EN gång vid ~20 min" / "vänd vid 8 min" ger en EXTRA
       timer som pipar vid den tiden – inget mer bränns fast i bottnen.
       Kräver: huvudtimer ≥ 3 min och påminnelsen tydligt kortare. */
    if (sec >= 180 && overlay && typeof steps === 'object' && steps[idx]) {
      try {
        /* kortets renderade text (injicerat "Du använder <maskin>"-kort med i sökningen) */
        var kortE = overlay.querySelector('#cmLista .cmKort[data-i="' + idx + '"]');
        var pt = kortE ? String(kortE.textContent || '') : String(steps[idx].plain || '');
        /* ⏲️-läran: kocklägets tidshöjdpunkt skjuter in emoji före tiden
           ("vid ~⏲️ 20 min") – tillåt icke-siffror mellan vid/efter och tiden */
        var pm = pt.match(/(rör om|vänd|skaka|blanda ner)[^.]{0,60}?vid\s*(?:~|ca\s*)?\s*[^0-9]{0,5}(\d+)\s*(min|sek)/i) ||
                 pt.match(/efter\s*(?:~|ca\s*)?\s*[^0-9]{0,5}(\d+)\s*(min|sek)\b/i);
        if (pm) {
          var verb = (pm[1] || 'efter').toLowerCase();
          var psec = parseInt(pm[2], 10) * (pm[3] === 'sek' ? 1 : 60);
          var etik = verb.indexOf('rör') !== -1 ? '⏰ Rör om!' :
                     verb.indexOf('vänd') !== -1 ? '⏰ Vänd halvvägs!' :
                     verb.indexOf('skaka') !== -1 ? '⏰ Skaka!' : '⏰ Påminnelse';
          if (psec > 15 && psec < sec - 30 && !timers.some(function (t) { return t.label === etik && !t.done; })) {
            timers.push({ id: Date.now() + Math.random() + 1, label: etik + ' (' + Math.round(psec / 60) + ' min)', left: psec, end: Date.now() + psec * 1000, done: false });
            if (window.__MK_TOAST) window.__MK_TOAST(etik + ' schemalagd om ' + (pm[3] === 'sek' ? psec + ' sek' : Math.round(psec / 60) + ' min'));
          }
        }
      } catch (eP) {}
    }
    if (!timerInt2) timerInt2 = setInterval(tickTimers, 1000);
    sparaTimers();
    paintTimers();
  }
  /* ⏲️ TIMERS ÖVERLEVER APP-STÄNGNING (ägarens order 2026-12-26:
     "timern fortfarande på om du stänger appen"): sluttiden sparas som
     ABSOLUT timestamp (mk-timers) – efter omladdning/appstart räknas
     kvarvarande tid rätt. En förfallen timer visas vid återkomst inom 15
     minuter, men pip/avisering i bakgrunden kan inte garanteras. Utanför kockläget visas en flytande banner. */
  var TIMER_LS = 'mk-timers';
  function sparaTimers() {
    try {
      var ut = timers.filter(function (t) { return !t.done; }).map(function (t) {
        return { label: t.label, end: t.end, nasta: t.nasta || null };
      });
      localStorage.setItem(TIMER_LS, JSON.stringify(ut));
    } catch (e) {}
  }
  function lasaTimers() {
    var arr = [];
    try { arr = JSON.parse(localStorage.getItem(TIMER_LS) || '[]') || []; } catch (e) { arr = []; }
    if (!arr.length) return;
    var nu = Date.now();
    arr.forEach(function (t) {
      var left = Math.round(((t.end || 0) - nu) / 1000);
      if (left > -900 && Number.isFinite(+t.end)) timers.push({ id: Date.now() + Math.random(), label: String(t.label || 'Timer'), left: Math.max(left, 0), end: +t.end, done: false, nasta: t.nasta && typeof t.nasta === 'object' ? t.nasta : null });
    });
    if (timers.length) {
      if (!timerInt2) timerInt2 = setInterval(tickTimers, 1000);
      tickTimers();   /* förfallna timers uppmärksammas när sidan åter öppnas */
    }
  }
  lasaTimers();
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible' && timers.length) tickTimers(); });
  function stopTimer() { /* multitimer: stoppa ALDRIG automatiskt vid stegbyte */ }
  function stopAllaTimers() {
    timers = [];
    if (timerInt2) { clearInterval(timerInt2); timerInt2 = null; }
    sparaTimers();   /* lagringen töms också */
    paintTimers();   /* bannern/raden stängs direkt */
  }

  function paintTimers() {
    if (!document.getElementById('mk-blink-css')) {
      var bc = document.createElement('style');
      bc.id = 'mk-blink-css';
      bc.textContent = '@keyframes mkBlink{0%,100%{opacity:1;}50%{opacity:.5;}}';
      document.head.appendChild(bc);
    }
    if (!overlay) { paintTimerBanner(); return; }   /* ⏲️ banner utanför kockläget */
    var rad = overlay.querySelector('#cmTimers');
    if (!rad) return;
    if (!timers.length) { rad.innerHTML = ''; rad.style.display = 'none'; return; }
    rad.style.display = 'flex';
    rad.innerHTML = timers.map(function (t) {
      var n = t.nasta && t.nasta.recept === location.pathname && t.nasta.text ? t.nasta : null;
      return '<div class="cmTimerBox" style="max-width:100%;min-width:0;">' +
        '<span data-tid="' + t.id + '" style="display:inline-flex;align-items:center;gap:6px;max-width:100%;overflow-wrap:anywhere;' +
        (t.done ? 'background:#c0392b;animation:mkBlink 1s infinite;' : 'background:rgba(243,156,18,.25);border:1px solid rgba(243,156,18,.7);') +
        'border-radius:16px;padding:5px 12px;font-size:.9rem;font-weight:700;">' +
        (t.done ? '⏰ KLART! ' : '⏱️ ' + fmt(t.left) + ' ') + escM(t.label) +
        '<button data-del="' + t.id + '" aria-label="Ta bort timer" style="background:rgba(255,255,255,.25);color:#fff;border:none;border-radius:99px;width:20px;height:20px;line-height:1;cursor:pointer;font-size:.7rem;flex:0 0 auto;">✕</button></span>' +
        (n ? '<div class="cmTimerNasta" style="font-size:.75rem;line-height:1.35;margin:4px 2px 8px;max-width:36rem;overflow-wrap:anywhere;"><b>Nästa receptsteg ' + escM(n.steg) + ':</b> ' + escM(n.text) + ' <span style="opacity:.8;">' + (t.done ? '(timern är klar)' : '(kan behöva vänta tills timern är klar)') + '</span></div>' : '') + '</div>';
    }).join('');
    rad.querySelectorAll('[data-del]').forEach(function (b) {
      b.onclick = function () {
        timers = timers.filter(function (t) { return String(t.id) !== b.getAttribute('data-del'); });
        if (!timers.length && timerInt2) { clearInterval(timerInt2); timerInt2 = null; }
        sparaTimers();
        paintTimers();
      };
    });
  }
  /* ⏲️ flytande timer-banner UTANFÖR kockläget (syns när overlay är
     stängt – t.ex. efter app-omstart): chips + ⏹️ stopp alla + 👨‍🍳 öppna */
  function paintTimerBanner() {
    var ban = document.getElementById('mk-timerBan');
    if (!timers.length) { if (ban) ban.remove(); return; }
    if (!ban) {
      ban = document.createElement('div');
      ban.id = 'mk-timerBan';
      ban.className = 'no-print';
      document.body.appendChild(ban);
    }
    var app = false;
    try { app = (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) || window.navigator.standalone === true; } catch (e) {}
    ban.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);' +
      'bottom:' + (app ? '88' : '14') + 'px;z-index:96;display:flex;align-items:center;gap:8px;max-width:94vw;' +
      'background:#2c3e50;color:#fff;border-radius:16px;padding:9px 12px;box-shadow:0 8px 30px rgba(0,0,0,.45);overflow-x:auto;';
    ban.innerHTML = timers.map(function (t) {
      return '<span data-tid="' + t.id + '" style="display:inline-flex;align-items:center;gap:6px;white-space:nowrap;' +
        (t.done
          ? 'background:#c0392b;animation:mkBlink 1s infinite;'
          : 'background:rgba(243,156,18,.25);border:1px solid rgba(243,156,18,.7);') +
        'border-radius:999px;padding:5px 12px;font-size:.85rem;font-weight:700;">' +
        (t.done ? '⏰ KLART! ' : '⏱️ ' + fmt(t.left) + ' ') + escM(t.label) +
        '<button data-del="' + t.id + '" style="background:rgba(255,255,255,.25);color:#fff;border:none;' +
        'border-radius:99px;width:20px;height:20px;line-height:1;cursor:pointer;font-size:.7rem;">✕</button></span>';
    }).join('') +
      '<button id="tmStop" title="Stoppa alla timers" style="background:#c0392b;color:#fff;border:none;border-radius:99px;padding:5px 11px;font-weight:700;font-size:.85rem;cursor:pointer;flex:0 0 auto;">⏹️</button>' +
      '<button id="tmOppna" title="Öppna kockläget" style="background:rgba(255,255,255,.15);color:#fff;border:none;border-radius:99px;padding:5px 11px;font-weight:700;font-size:.85rem;cursor:pointer;flex:0 0 auto;">👨‍🍳</button>';
    ban.querySelectorAll('[data-del]').forEach(function (b) {
      b.onclick = function () {
        timers = timers.filter(function (t) { return String(t.id) !== b.getAttribute('data-del'); });
        if (!timers.length && timerInt2) { clearInterval(timerInt2); timerInt2 = null; }
        sparaTimers();
        paintTimers();
      };
    });
    ban.querySelector('#tmStop').onclick = stopAllaTimers;
    ban.querySelector('#tmOppna').onclick = function () { open(); };
  }
  function fmt(s) {
    var h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60;
    return (h ? h + ':' : '') + (m < 10 && h ? '0' : '') + m + ':' + (x < 10 ? '0' : '') + x;
  }
  function beep() {
    try {
      var ctx = new (window.AudioContext || window.webkitAudioContext)();
      [0, 0.3, 0.6].forEach(function (t) {
        var o = ctx.createOscillator(), g = ctx.createGain();
        o.connect(g); g.connect(ctx.destination);
        o.frequency.value = 880; g.gain.value = 0.3;
        o.start(ctx.currentTime + t); o.stop(ctx.currentTime + t + 0.2);
      });
    } catch (e) {}
    if (navigator.vibrate) navigator.vibrate([300, 100, 300, 100, 300]);
  }

  /* ================== UPPLÄSNING ================== */
  var speaking = false;
  function speak(text) {
    stopSpeak();
    try {
      var u = new SpeechSynthesisUtterance(text);
      u.lang = document.documentElement.lang === 'sv' || !document.documentElement.lang ? 'sv-SE' : document.documentElement.lang;
      u.rate = 0.95;
      u.onend = function () { speaking = false; paintSpeak(); if (window.__MK_RADIO) window.__MK_RADIO.tystare(false); };
      speechSynthesis.speak(u);
      speaking = true; paintSpeak();
      if (window.__MK_RADIO) window.__MK_RADIO.tystare(true);   /* 📻 dämpa musiken under uppläsning */
    } catch (e) {}
  }
  function stopSpeak() { try { speechSynthesis.cancel(); } catch (e) {} speaking = false; if (window.__MK_RADIO) window.__MK_RADIO.tystare(false); }
  function paintSpeak() {
    var el = overlay && overlay.querySelector('#cmSpeak');
    if (el) el.textContent = speaking ? '🔇 Tyst' : '🔊 Läs upp';
  }

  /* ============================================================
     🗣️ RÖSTSTYRNING (roadmap 12): Web Speech API (sv-SE).
     Kommandon: "nästa" · "tillbaka"/"föregående" · "timer"/
     "starta timern" · "läs upp" · "tyst" · "stäng".
     🎤-knappen slår PÅ/AV – mikrofonen är ALDRIG på utan aktivt
     val och stängs alltid när kockläget stängs. Saknas stödet
     (Brave/Firefox) visas ingen knapp alls.
     ============================================================ */
  var RostAPI = window.SpeechRecognition || window.webkitSpeechRecognition || null;
  var rostAktiv = false, rostIgang = false, rec = null, rostFeedback = '';

  function rostStart() {
    if (!RostAPI || rostIgang) return;
    rec = new RostAPI();
    var session = rec;
    rec.lang = 'sv-SE';
    rec.continuous = true;
    rec.interimResults = false;
    rec.onresult = function (e) {
      if (session !== rec || !rostAktiv || !overlay) return;
      var txt = '';
      for (var i = e.resultIndex; i < e.results.length; i++) {
        if (e.results[i].isFinal) txt += e.results[i][0].transcript + ' ';
      }
      txt = txt.toLowerCase().trim();
      if (txt) rostKommando(txt);
    };
    rec.onend = function () {
      if (session !== rec) return;
      rostIgang = false;
      /* håll igång så länge användaren inte stängt av (webbläsare
         avbryter själva efter tystnad) */
      if (rostAktiv && overlay) { try { rec.start(); rostIgang = true; } catch (e) {} }
      else paintRost();
    };
    rec.onerror = function (e) {
      if (session !== rec) return;
      if (e.error === 'not-allowed' || e.error === 'service-not-allowed') {
        rostAktiv = false; rostIgang = false;
        rostFeedback = '🚫 Mikrofon nekad';
        paintRost();
      }
    };
    try { rec.start(); rostIgang = true; } catch (e) { rec = null; rostAktiv = false; rostIgang = false; rostFeedback = '🚫 Mikrofonen kunde inte startas'; }
    paintRost();
  }
  function rostStopp() {
    rostAktiv = false;
    var gammalRec = rec; rec = null;
    if (gammalRec) { try { gammalRec.stop(); } catch (e) {} }
    rostIgang = false;
    paintRost();
  }
  /* Röstbockning accepterar uttryckliga kommandon och hela ord, även
     korta ingredienser som ägg. Vid tvetydighet bockas inget av. */
  function rostOrd(s) {
    return String(s || '').toLowerCase().replace(/\([^)]*\)/g, ' ')
      .replace(/å/g, 'a').replace(/ä/g, 'a').replace(/ö/g, 'o')
      .replace(/[^a-z0-9]+/g, ' ').trim().split(/\s+/).filter(Boolean);
  }
  function rostBocka(txt) {
    var ord = rostOrd(txt);
    var kommandon = ['check', 'checka', 'bocka', 'bockat', 'kryssa', 'kryssat', 'tillagt', 'tillagd', 'tillsatt', 'klar', 'fardig', 'fardigt'];
    var harKommando = ord.some(function (w) { return kommandon.indexOf(w) !== -1; }) ||
      ord.join(' ').indexOf('lagt till') !== -1;
    if (!harKommando) return false;
    var stoppord = kommandon.concat(['jag', 'har', 'lagt', 'till', 'i', 'av', 'den', 'det', 'en', 'ett', 'och', 'ingrediens', 'ingredienser']);
    var sok = ord.filter(function (w) { return stoppord.indexOf(w) === -1 && w.length >= 2; });
    if (!sok.length) { blink('🎙️ Säg till exempel ”check ägg”'); return true; }
    var basta = 0, traffar = [];
    ingList.forEach(function (ig) {
      var namnOrd = rostOrd(ig.namn);
      var poang = sok.filter(function (w) { return namnOrd.indexOf(w) !== -1; }).length;
      if (poang !== sok.length) return;
      if (poang > basta) { basta = poang; traffar = [ig]; }
      else if (poang === basta) traffar.push(ig);
    });
    if (!traffar.length) { blink('🤔 Ingen ingrediens matchade – försök igen'); return true; }
    if (traffar.length > 1) { blink('🤔 Flera ingredienser matchar – säg hela namnet'); return true; }
    var ig = traffar[0];
    if (avbockad(mattNyckel(ig.namn))) { blink('☑️ ' + ig.namn + ' är redan avbockad'); return true; }
    sattAvbock(mattNyckel(ig.namn), true);
    syncMatt();
    blink('✅ Avbockad: ' + ig.namn);
    return true;
  }
  function rostKommando(txt) {
    if (rostBocka(txt)) return;
    var s = steps[idx];
    if (/\bnästa\b|\bnesta\b|framåt/.test(txt)) { blink('→ Nästa'); next(); }
    else if (/tillbaka|föregående|backa/.test(txt)) { blink('← Tillbaka'); prev(); }
    else if (/starta.*(timer|klocka)|\btimer\b/.test(txt)) {
      var vy = stegVisning(s);
      var t = vy.programtid ? [vy.programtid] : (vy.kontroll ? [] : findTimes(vy.plain));
      if (t.length) { blink('⏱️ ' + t[0].label); startTimer(t[0].sec, t[0].label); }
      else blink('⏱️ Ingen tid i steget');
    }
    else if (/timer|klocka/.test(txt) && /\d+/.test(txt)) {
      /* ⏱️ EGNA MINUTER: "timer 5 minuter" / "sätt timer 12 min" */
      var mm = txt.match(/(\d+)\s*(?:min|minuter|m\b)?/);
      var min = mm ? parseInt(mm[1], 10) : 0;
      if (min > 0 && min <= 600) {
        blink('⏱️ Timer ' + min + ' min');
        startTimer(min * 60, 'Timer ' + min + ' min');
        if (window.__MK_TOAST) window.__MK_TOAST('⏲️ Timer startad: ' + min + ' minuter');
      } else blink('⏱️ Säg t.ex. "timer 5 minuter"');
    }
    else if (/tid kvar|hur (lång|mycket) tid|kvar på timern/.test(txt)) {
      var ak = timers.filter(function (t2) { return !t2.done; })[0];
      if (ak) {
        var kv = Math.round(ak.left / 60), ks = ak.left % 60;
        var medd = ak.left >= 60 ? (kv + ' minut' + (kv === 1 ? '' : 'er') + ' och ' + ks + ' sekunder kvar på ' + ak.label)
                                 : (ak.left + ' sekunder kvar på ' + ak.label);
        blink('⏱️ ' + medd); speak(medd);
      } else blink('⏱️ Ingen timer igång');
    }
    else if (/stoppa timern|stäng timer|stäng av timern|stäng av timer/.test(txt)) {
      stopAllaTimers(); blink('⏹️ Timrarna stoppade');
    }
    else if (/läs\s*upp|läsupp/.test(txt)) { blink('🔊 Läser'); speak(lasbarStegtext(s)); }
    else if (/\btyst\b|sluta läs/.test(txt)) { blink('🔇 Tyst'); stopSpeak(); paintSpeak(); }
    else if (/stäng kockläge|avsluta kockläge/.test(txt)) { close(); }
  }
  function blink(msg) {
    rostFeedback = msg;
    paintRost();
    setTimeout(function () { rostFeedback = ''; paintRost(); }, 2500);
  }
  function paintRost() {
    if (!overlay) return;
    var b = overlay.querySelector('#cmRost');
    if (b) {
      b.textContent = rostAktiv ? '🎤' : '🎙️';
      b.style.background = rostAktiv ? '#27ae60' : 'rgba(255,255,255,.15)';
      b.title = rostAktiv ? 'Röststyrning PÅ – säg ”check ägg”, ”tillagt ägg”, ”nästa” eller ”tillbaka” (klicka för att stänga av)'
                          : 'Röststyrning och röstbockning (klicka för att slå på)';
    }
    var f = overlay.querySelector('#cmRostInfo');
    if (f) {
      f.textContent = rostFeedback || (rostAktiv ? '🎤 Lyssnar: ”check ägg” · ”tillagt ägg” · ”nästa” · ”tillbaka”' : '');
      f.style.display = (rostAktiv || rostFeedback) ? 'block' : 'none';
    }
  }

  /* Återger bara redskap/formuppgifter som faktiskt står i receptets
     steg, som källcitat. Ingen storlek, mängd eller kompatibilitet gissas. */
  function sammanfattningHtml() {
    var maskiner = valdaMaskiner.length ? valdaMaskiner.map(escM).join(' · ') : 'Ingen maskin vald än';
    var redskap = [], re = /(?:^|[^a-zåäö])(?:mandolin(?:en|ens)?|skivskiv(?:a|an|ans)|matarpinn(?:e|en|ens)|fingerskydd(?:et)?|(?:ugnsfast|ugnssäker|värmetålig|smord|grund|rund)\s+form(?:en)?|(?:bak|silikon|paj|bröd|kak|muffins|ugn)s?form(?:en)?|form(?:en)?\s+(?:som|på|med|i|ca|cirka|ø|\d)|bakplåtspapper|bakplåt|plåt(?:en)?|termometer(?:n)?|kastrull(?:en)?|bunke(?:n)?|visp(?:en)?)(?=$|[^a-zåäö])/i;
    steps.forEach(function (st) {
      if (!st.receptSteg) return;
      (String(st.plain || '').match(/[^.!?]+[.!?]?/g) || []).forEach(function (mening) {
        mening = mening.replace(/\s+/g, ' ').trim();
        if (mening && re.test(mening) && redskap.indexOf(mening) < 0) redskap.push(mening);
      });
    });
    /* Visa formuppgifter först så att de inte faller bort om receptet
       nämner många redskap. Allt är fortfarande citat ur originalstegen. */
    redskap = redskap.filter(function (t) { return /form/i.test(t); }).concat(redskap.filter(function (t) { return !/form/i.test(t); }));
    return '<div class="cmStartSammanfattning" style="margin:14px 0 4px;padding:12px;border:1px solid rgba(255,255,255,.45);border-radius:10px;font-size:.78em;line-height:1.45;">' +
      '<b>📋 Före start</b><div style="margin-top:6px;"><b>Valda maskiner:</b> ' + maskiner + '</div>' +
      '<div style="margin-top:6px;"><b>Redskap och form – ur receptstegen:</b></div>' +
      (redskap.length ? '<ul style="padding-left:20px;margin:4px 0;">' + redskap.slice(0, 8).map(function (t) { return '<li>' + escM(t) + '</li>'; }).join('') + '</ul>' + (redskap.length > 8 ? '<div>Fler uppgifter kan finnas i stegen.</div>' : '') : '<div>Inga tydliga uppgifter hittades. Kontrollera receptstegen.</div>') +
      '<div style="opacity:.8;">Uppgifterna kan innehålla alternativ. Kontrollera receptet för övriga redskap och eventuell formstorlek.</div></div>';
  }

  /* ================== RENDERING ================== */
  function render() {
    stopSpeak();   /* multitimern rullar vidare över stegbyten */
    /* 🔧 maskinval-steget (steg 1) byggs FÄRSKT varje render – knappar-
       markering och tid-raden följer valet (ägarorder 2026-12-27) */
    if (steps[0] && steps[0].isMaskinval) steps[0].text = maskinValHtml();
    var scY = 0;
    if (overlay) { var sc0 = overlay.querySelector('#cmLista'); if (sc0) scY = sc0.scrollTop; }
    var s = steps[idx];
    var pct = Math.round(((idx + 1) / steps.length) * 100);
    var times = findTimes(s.plain);
    var visSektion = s.section;

    overlay.innerHTML =
      /* Topprad */
      '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:8px;min-width:0;">' +
        '<span style="opacity:.75;font-size:.95rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:100%;">' + (visSektion || 'Steg') + '</span>' +
        '<div style="display:flex;gap:6px;flex-wrap:wrap;min-width:0;max-width:100%;">' +
          '<button id="cmFontM" title="Mindre text (' + Math.round(fontScale * 100) + '%)" style="' + miniBtn() + '">A−</button>' +
          '<button id="cmFontP" title="Större text (' + Math.round(fontScale * 100) + '%)" style="' + miniBtn() + '">A+</button>' +
          (window.__MK_SKALA_APPLY ? '<button id="cmSats" title="⚖️ Satsstorlek – skalar ingredienserna (×½ → ×1 → ×2)" style="' + miniBtn() + '">⚖️' +
            ((window.__MK_SKALA_F === 0.5) ? '½' : (window.__MK_SKALA_F === 2 ? '×2' : '×1')) + '</button>' : '') +
          (RostAPI ? '<button id="cmRost" style="' + miniBtn() + '">🎙️</button>' : '') +
          (window.__MK_RADIO ? '<button id="cmRadio" title="📻 Köksradio – bakgrundsmusik" style="' + miniBtn() + '">📻</button>' : '') +
          (ingHTML ? '<button id="cmIng" style="' + miniBtn() + '">🧾</button>' : '') +
          '<button id="cmDela" title="📤 Dela receptet" style="' + miniBtn() + '">📤</button>' +
          '<button id="cmClose" title="Stäng kockläget (Esc)" style="' + miniBtn() + 'background:#c0392b;padding:0 13px;">⏻ Avsluta</button>' +
        '</div>' +
      '</div>' +
      /* Progress */
      '<div style="background:rgba(255,255,255,.15);border-radius:99px;height:8px;margin-bottom:10px;">' +
        '<div id="cmProgIn" style="background:#27ae60;height:8px;border-radius:99px;width:' + pct + '%;transition:width .3s;"></div>' +
      '</div>' +
      /* 🔧 väljarraden bor nu I LISTAN som STEG 1 (ägarorder 2026-12-27:
         "Kockläget ska ha steg: Välj maskin - ingredienser med kryssfunktion -")
         – panelen visar bara progress/timers/röst/radio. */
      '<div style="display:flex;justify-content:space-between;align-items:center;font-size:.95rem;margin-bottom:6px;gap:8px;">' +
        '<span id="cmStegLbl" style="opacity:.75;flex-shrink:0;">Steg ' + (idx + 1) + ' av ' + steps.length + '</span>' +
        '<span id="cmKlaraRak" aria-live="polite" style="font-size:.78rem;text-align:right;"></span>' +
        /* 🔘 stegprickarna borta i scroll-läget (17 prickar flöt över
           på mobil – scroll-läget + "Steg X av Y" ersätter dem) */
      '</div>' +
      /* ⏲️ Multitimer-rad: överlever stegbyten (fylls av paintTimers) */
      '<div id="cmTimers" style="display:none;flex-wrap:wrap;gap:7px;margin-bottom:8px;max-height:22vh;overflow-y:auto;min-width:0;"></div>' +
      '<div style="margin-bottom:8px;font-size:.72rem;line-height:1.35;"><button id="cmAvisering" type="button" style="background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.45);border-radius:8px;padding:6px 9px;font:inherit;cursor:pointer;">🔔 Timeraviseringar</button> <span id="cmAviseringStatus"></span><div style="opacity:.75;margin-top:3px;">Avisering kan försenas eller utebli när sidan pausas eller stängs. Använd mobilens timer som reserv.</div></div>' +
      /* 🎤 Röststyrningens statusrad (fylls av paintRost) */
      '<div id="cmRostInfo" style="display:none;background:rgba(39,174,96,.2);border:1px solid rgba(39,174,96,.5);border-radius:9px;padding:6px 12px;font-size:.85rem;margin-bottom:8px;"></div>' +
      /* 📻 Köksradions rad (roadmap 75 – fylls av __MK_RADIO.mala, överlever stegbyten) */
      '<div id="cmRadioRad" style="display:none;margin-bottom:8px;"></div>' +
      /* 🔄 SCROLL-LÄGET (ägarens order 2026-12-26: "Steg ska visas
         mindre. Anpassa text för skärm, ej lös sida, endast scroll ner
         upp, ej sida" + "Checklista för ingredienser man mätt upp"):
         ALLA steg i EN scrollbar lista – kompakt text som anpassas till
         skärmen; ingen sidbläddring, bara scrolla ner/upp. Tryck på ett
         steg = markera det (uppläsning/timer/timersraden följer det). */
      '<div id="cmLista" style="flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;min-height:0;">' +
        steps.map(function (st2, i2) {
          var akt2 = i2 === idx;
          var vy2 = stegVisning(st2);
          var vt2 = vy2.text, vp2 = vy2.plain, vs2 = st2.section;
          /* Flera valda maskiner kan kopplas individuellt till varje
             receptsteg. Endast entydiga stegnummer ger automatisk koppling. */
          var maskinStegHtml = '', tidChip2 = '';
          if (st2.receptSteg && valdaMaskiner.length) {
            var kopplade = koppladeMaskiner(st2);
            maskinStegHtml = '<div class="cmStegMaskiner" style="margin:10px 0;font-size:.75em;line-height:1.4;">' +
              '<b>🔧 Maskiner i detta steg</b> <span style="opacity:.75;">(kontrollera förslagen)</span><div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:5px;">' +
              valdaMaskiner.map(function (namn) {
                var on = kopplade.indexOf(namn) !== -1;
                return '<button type="button" class="cmStegMaskin" data-i="' + i2 + '" data-m="' + escM(namn) + '" aria-pressed="' + on + '" style="background:' + (on ? '#2980b9' : 'rgba(255,255,255,.15)') + ';color:#fff;border:1px solid rgba(255,255,255,.6);border-radius:8px;padding:6px 9px;font:inherit;cursor:pointer;max-width:100%;overflow-wrap:anywhere;">' + escM(namn) + (on ? ' ✓' : '') + '</button>';
              }).join('') + '</div>' +
              (kopplade.length ? '' : '<div style="opacity:.75;margin-top:4px;">Ingen maskin kopplad. Tryck på en maskin om den används här.</div>') + '</div>';
            tidChip2 = kopplade.map(function (namn) {
              var m = maskinObj(namn), egen = hamtaKockTid(namn);
              var provat = m && verifieratProgram(namn, m.info);
              var infoText = m && m.info ? (provat ? m.info.replace(/\s*\(programförslag, ej provlagat\)/ig, '') : m.info) : '';
              var info = infoText ? '<div style=\"opacity:.85;\">Programuppgift (kontrollera mot steget): ' + escM(infoText) + (provat ? ' · ✅ Program verifierat' : '') + '</div>' : '';
              var progTimer = vy2.maskin === namn && vy2.programtid && !/ej timer/i.test(m.info)
                ? '<div>⏱️ Angiven programtid (kontrollera): <button class="cmTid cmProgramTid" data-sec="' + vy2.programtid.sec + '" data-label="Programtid ' + escM(vy2.programtid.label) + ' · ' + escM(namn) + '" style="background:#2980b9;color:#fff;border:0;border-radius:8px;padding:5px 9px;font:inherit;">▶ ' + escM(vy2.programtid.label) + '</button></div>' : '';
              var tid = egen ? '<div class="cmEgenTid">⏱️ Testad recepttid för ' + escM(namn) + ': <b>' + egen + ' min</b> <button class="cmTid" data-sec="' + (egen * 60) + '" data-label="Testad recepttid ' + egen + ' min · ' + escM(namn) + '" style="background:#27ae60;color:#fff;border:0;border-radius:8px;padding:5px 9px;font:inherit;">▶ Starta</button></div>' : '<div class="cmEjTestad">🧪 Tid: Ej testad än för ' + escM(namn) + '</div>';
              return '<div class="cmKoppladInfo" style="background:#eef4fb;color:#24384b;border-left:4px solid #2980b9;border-radius:8px;padding:7px 10px;font-size:.72em;margin:6px 0;line-height:1.4;"><b>⚙️ ' + escM(namn) + '</b>' + info + progTimer + tid + '</div>';
            }).join('');
          }
          /* ✅ CHECKLISTA "mätt upp" i ingrediens-steget (samma lager som
             röstbockningen + 🧾-panelen) */
          var ingBox2 = '';
          if (st2.isIngredients && ingList.length) {
            var nKlar2 = ingList.filter(function (ig) { return avbockad(mattNyckel(ig.namn)); }).length;
            ingBox2 = '<div style="margin-top:10px;display:flex;justify-content:space-between;gap:10px;"><span style="font-size:.72em;opacity:.7;">☑️ Bocka av det du mätt upp:</span>' +
              '<b class="cmMattRak" style="font-size:.8em;color:#7ee2a8;">' + (nKlar2 ? nKlar2 + '/' + ingList.length : '') + '</b></div>';
          }
          return '<div class="cmKort' + (akt2 ? ' on' : '') + '" data-i="' + i2 + '" style="background:' + (akt2 ? 'rgba(255,255,255,.10)' : 'transparent') +
            ';border:2px solid ' + (akt2 ? '#27ae60' : 'transparent') + ';border-radius:14px;padding:12px 14px;margin:0 0 10px;">' +
            '<div style="font-size:.72rem;opacity:.6;margin-bottom:4px;">' + (vs2 || 'Steg') + '</div>' +
            maskinStegHtml + tidChip2 +
            (vy2.kontroll ? '<div class="cmProgramKontroll" style="background:#fff1ce;color:#473400;border-left:4px solid #e67e22;padding:8px;border-radius:8px;font-size:.75em;margin:8px 0;">' + (vy2.bytt ? 'Programmet är anpassat till vald maskin. Kontrollera övriga tider och instruktioner – de räknas inte om automatiskt.' : 'Originalstegets program eller tider är inte säkert anpassade. Kontrollera mot vald maskin innan du fortsätter.') + '</div>' : '') +
            '<div class="cmStegText" style="font-size:calc(clamp(1.02rem,2.9vw,1.4rem)*' + fontScale + ');line-height:1.4;font-weight:' + (akt2 ? 700 : 500) + ';overflow-wrap:break-word;">' + (vy2.kontroll ? vt2 : klickTider(vt2, vp2)) + '</div>' +
            ingBox2 +
            (st2.isMaskinval || (i2 === 0 && !steps.some(function (st) { return st.isMaskinval; })) ? sammanfattningHtml() : '') +
            (st2.receptSteg ? '<button type="button" class="cmStegKlar" data-i="' + i2 + '" aria-pressed="false" style="margin-top:10px;background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.65);border-radius:9px;padding:9px 12px;font:inherit;font-size:.78em;cursor:pointer;">☐ Markera steget klart</button>' : '') +
          '</div>';
        }).join('') +
      '</div>' +
      /* Maskin- och ingrediensval visas var för sig; övriga steg scrollas lodrätt. */
      '<div style="display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 4px;align-items:center;">' +
        '<button id="cmFore" type="button" style="background:rgba(255,255,255,.15);color:#fff;border:none;border-radius:10px;padding:10px 14px;font-size:.9rem;cursor:pointer;">← Föregående</button>' +
        '<button id="cmNasta" type="button" style="background:#2980b9;color:#fff;border:none;border-radius:10px;padding:10px 14px;font-size:.9rem;font-weight:700;cursor:pointer;">Nästa →</button>' +
        '<button id="cmSpeak" style="background:rgba(255,255,255,.15);color:#fff;border:none;border-radius:10px;padding:10px 16px;font-size:.95rem;cursor:pointer;">🔊 Läs upp</button>' +
        '<span style="flex:1;"></span>' +
        '<button id="cmKlar" style="background:#27ae60;color:#fff;border:none;border-radius:10px;padding:10px 16px;font-size:.95rem;font-weight:700;cursor:pointer;">✅ Klart!</button>' +
      '</div>' +
      '<div style="text-align:center;opacity:.5;font-size:clamp(.68rem,1.8vw,.8rem);margin-top:4px;">Nästa / föregående · scrolla ner/upp · skärmen hålls tänd</div>' +
      /* Ingredienspanel (dold) */
      (ingHTML ? '<div id="cmIngPanel" style="display:none;position:absolute;inset:56px 16px 16px;background:#fff;color:#2c3e50;border-radius:14px;padding:18px;overflow:auto;z-index:5;box-shadow:0 10px 40px rgba(0,0,0,.5);">' +
        '<div style="display:flex;justify-content:space-between;margin-bottom:8px;"><b>🧾 Ingredienser <span id="cmIngKlar" style="color:#27ae60;"></span></b>' +
        '<button id="cmIngClose" style="background:#2c3e50;color:#fff;border:none;border-radius:8px;padding:6px 14px;cursor:pointer;">✕</button></div>' + renTabellHtml() + '</div>' : '');

    /* Händelser */
    /* ⏱️ klick på en stegtid → starta timern direkt (önskan 2026-12-23) */
    /* 🔧 maskinval: klicka på en maskin → kockläget anpassas omgående */
    overlay.querySelectorAll('.cmMsk').forEach(function (b) {
      b.onclick = function () {
        var namn = b.getAttribute('data-m'), pos = valdaMaskiner.indexOf(namn);
        if (pos >= 0) {
          valdaMaskiner.splice(pos, 1);
          steps.forEach(function (st) { if (st.maskinKoppling) delete st.maskinKoppling[namn]; });
        } else if (maskinObj(namn)) valdaMaskiner.push(namn);
        render();
        var btn = Array.prototype.find.call(overlay.querySelectorAll('.cmMsk'), function (el) { return el.getAttribute('data-m') === namn; });
        if (btn) btn.focus();
      };
    });
    overlay.querySelectorAll('.cmStegMaskin').forEach(function (b) {
      b.onclick = function () {
        var n = b.getAttribute('data-m'), i = Number(b.getAttribute('data-i'));
        var st = steps[i];
        if (!st || !st.receptSteg || valdaMaskiner.indexOf(n) < 0) return;
        var on = koppladeMaskiner(st).indexOf(n) !== -1;
        if (!st.maskinKoppling) st.maskinKoppling = {};
        st.maskinKoppling[n] = !on;
        render();
        var btn = Array.prototype.find.call(overlay.querySelectorAll('.cmStegMaskin'), function (el) { return Number(el.getAttribute('data-i')) === i && el.getAttribute('data-m') === n; });
        if (btn) btn.focus();
      };
    });
    overlay.querySelectorAll('.cmStegKlar').forEach(function (b) {
      b.onclick = function () {
        var st = steps[Number(b.getAttribute('data-i'))];
        if (!st || !st.receptSteg) return;
        st.done = !st.done;
        paintStegKlara();
      };
    });
    overlay.querySelectorAll('.cmTid').forEach(function (b) {
      b.onclick = function () {
        var timerKort = b.closest('.cmKort');
        if (timerKort) {
          var timerIdx = parseInt(timerKort.getAttribute('data-i'), 10);
          if (!isNaN(timerIdx) && timerIdx !== idx) { idx = timerIdx; save(); paintAktiv(false); }
        }
        var sec = parseInt(b.getAttribute('data-sec'), 10);
        var lbl = b.getAttribute('data-label') || 'Timer';
        startTimer(sec, lbl);
        if (window.__MK_TOAST) window.__MK_TOAST('⏲️ Timer startad: ' + lbl);
      };
    });
    /* 📤 DELA från kockläget (ägarens önskan 2026-12-23): Web Share med
       receptets länk; utan delningsark → kopiera + bekräftelse. */
    var delaBtn = overlay.querySelector('#cmDela');
    if (delaBtn) delaBtn.onclick = function () {
      var t = (document.querySelector('meta[name="recept:namn"]') || {}).content || document.title || 'Mitt Maskinkök';
      if (navigator.share) {
        navigator.share({ title: t, url: location.href }).catch(function () {});
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(location.href).then(function () {
          if (window.__MK_TOAST) window.__MK_TOAST('🔗 Länken kopierad – dela den med vem du vill!');
        }).catch(function () {});
      }
    };
    uppdateraAviseringStatus();
    overlay.querySelector('#cmAvisering').onclick = beOmTimerAvisering;
    overlay.querySelector('#cmClose').onclick = close;
    overlay.querySelector('#cmFore').onclick = prev;
    overlay.querySelector('#cmNasta').onclick = next;
    /* 📻 Köksradio (roadmap 75): knapp + ommålning av panelen efter stegbyte */
    var radioBtn = overlay.querySelector('#cmRadio');
    if (radioBtn && window.__MK_RADIO) radioBtn.onclick = function () { window.__MK_RADIO.vaxla(overlay); };
    if (window.__MK_RADIO) window.__MK_RADIO.mala(overlay);
    /* 🔄 scroll-läget: inga ←/→-knappar, inga svep – kortklick + scroll
       + piltangenter + rösten ("nästa"/"tillbaka") sköter navigeringen */
    var lista = overlay.querySelector('#cmLista');
    if (lista) {
      lista.addEventListener('click', function (e) {
        var kort = e.target.closest ? e.target.closest('.cmKort') : null;
        if (!kort || e.target.closest('button') || e.target.classList.contains('cmMatt')) return;
        var i2 = parseInt(kort.getAttribute('data-i'), 10);
        if (!isNaN(i2) && i2 !== idx) { idx = i2; save(); paintAktiv(false); }
      });
      /* 🛒 "Lägg i inköpslistan" (förslag 22): hela "Ställ fram allt"-
         listan med NUVARANDE skalning → inkopslista.js (mk-inkop) */
      lista.addEventListener('click', function (e) {
        var ib = e.target.closest ? e.target.closest('.cmInkop') : null;
        if (!ib) return;
        e.stopPropagation();
        if (window.__MK_INKOP && window.__MK_INKOP.laggTill) {
          var n = 0;
          ingList.forEach(function (ig) { if (window.__MK_INKOP.laggTill(ig.namn, ig.mangd)) n++; });
          if (window.__MK_TOAST) window.__MK_TOAST(n ? ('🛒 ' + n + ' varor i inköpslistan') : '🛒 Allt ligger redan i inköpslistan');
        }
      });
      lista.addEventListener('change', function (e) {
        if (!e.target.classList || !e.target.classList.contains('cmMatt')) return;
        sattAvbock(mattNyckel(e.target.getAttribute('data-namn')), e.target.checked);
        var lab = e.target.closest('label');
        if (lab) { lab.style.opacity = ''; lab.style.textDecoration = e.target.checked ? 'line-through' : ''; }
        syncMatt();
        if (navigator.vibrate) { try { navigator.vibrate(12); } catch (e3) {} }
      });
    }
    /* ⚖️ Satsväxling INNE i kockläget (punkt 133): ×1 → ×2 → ×½ → ×1,
       samma motor + samma sparade val som satsväljaren på sidan */
    var satsBtn = overlay.querySelector('#cmSats');
    if (satsBtn) satsBtn.onclick = function () {
      var f = window.__MK_SKALA_F || 1;
      var nf = (f === 1) ? 2 : (f === 2 ? 0.5 : 1);
      window.__MK_SKALA_APPLY(nf);
      try {
        var k = 'mk-sats:' + decodeURIComponent(location.pathname.split('/').pop());
        if (nf === 1) localStorage.removeItem(k); else localStorage.setItem(k, String(nf));
      } catch (e2) {}
      uppdateraIngSteg();
      render();
    };
    /* ✅ KLART-knappen (samma logik som gamla sista-steg-Nästa) */
    var klarBtn = overlay.querySelector('#cmKlar');
    if (klarBtn) klarBtn.onclick = function () {
      if (klarBtn.disabled) return;   /* 🛡️ aldrig dubbel-räkning */
      klarBtn.disabled = true;
      /* 🎉 KLART! (förslag 1+3, ägarorder 2026-12-27): räknar lagningen
         (lokal + GLOBAL anonym Abacus-räknare, en per webbläsare & dag)
         och frågar sedan "Hur gick det?" → ✅ Verifiera i den maskin du
         körde (samma dialog + PIN-lås som maskinchipen). */
      saved.idx = 0;
      saved.cooked = (saved.cooked || 0) + 1;
      saved.lastCooked = new Date().toISOString().slice(0, 10);
      save();
      try {
        var filnamnK = location.pathname.split('/').pop() || '';
        var dagK = new Date().toISOString().slice(0, 10);
        if (window.__MK_BETYG && window.__MK_BETYG.lagatHit &&
            !localStorage.getItem('mk-lagat-hit:' + filnamnK + ':' + dagK)) {
          localStorage.setItem('mk-lagat-hit:' + filnamnK + ':' + dagK, '1');
          window.__MK_BETYG.lagatHit(filnamnK);
        }
      } catch (eL) {}
      if (window.__MK_VERIF && window.__MK_MASKIN_ID && receptMaskiner().length) {
        fragaHurDetGick();
        return;   /* overlayen stängs när frågan besvarats */
      }
      close();
      var pv = document.getElementById('mk-provenance');
      if (pv) renderProvenance(pv);
    };
    paintAktiv(false);
    paintStegKlara();
    syncMatt();
    var scN = overlay.querySelector('#cmLista');
    if (scN && scY) scN.scrollTop = scY;
    overlay.querySelector('#cmFontP').onclick = function () { fontScale = Math.min(3.0, fontScale + 0.25); save(); render(); };
    overlay.querySelector('#cmFontM').onclick = function () { fontScale = Math.max(0.7, fontScale - 0.25); save(); render(); };
    overlay.querySelector('#cmSpeak').onclick = function () { speaking ? (stopSpeak(), paintSpeak()) : speak(lasbarStegtext(steps[idx])); };
    /* 🎤 Röststyrning på/av (knappen finns bara när webbläsaren stödjer det) */
    var rostBtn = overlay.querySelector('#cmRost');
    if (rostBtn) {
      rostBtn.onclick = function () {
        if (rostAktiv) { rostStopp(); }
        else { rostAktiv = true; rostFeedback = ''; rostStart(); }
      };
      paintRost();   /* återställ knappens läge efter stegbyte */
    }
    /* ✅ avbockningschipsen (SPEC 197) */
    overlay.querySelectorAll('.cmIngChip').forEach(function (c) {
      c.onclick = function () {
        var k = c.getAttribute('data-avb');
        var nu = !avbockad(k);
        sattAvbock(k, nu);
        c.style.opacity = nu ? '.4' : '';
        c.style.textDecoration = nu ? 'line-through' : '';
        if (navigator.vibrate) try { navigator.vibrate(15); } catch (e) {}
      };
    });
    overlay.querySelectorAll('.cmT').forEach(function (b) {
      b.onclick = function () { startTimer(+b.dataset.s, b.dataset.l); };
    });
    /* ⏱️ Testade tider sätts ENDAST i adminpanelen (⏱️-fliken →
       json/kocktider.json) – inget fält här (ägarorder 2026-12-27). */
    if (ingHTML) {
      overlay.querySelector('#cmIng').onclick = function () { overlay.querySelector('#cmIngPanel').style.display = 'block'; };
      overlay.querySelector('#cmIngClose').onclick = function () { overlay.querySelector('#cmIngPanel').style.display = 'none'; };
      /* Samma lager för sidopanelen, ingredienssteget och röststyrning. */
      var panel = overlay.querySelector('#cmIngPanel');
      panel.querySelectorAll('table tr').forEach(function (tr) {
        tr.setAttribute('data-cm-ord', Array.prototype.indexOf.call(tr.parentNode.children, tr));
        var cells = tr.querySelectorAll('td');
        if (cells.length < 2) return;
        var namn = cellText(cells[0]);
        var ing = ingList.find(function (item) { return mattNamn(item.namn) === mattNamn(namn); });
        if (!ing) return;
        var box = document.createElement('input');
        box.type = 'checkbox'; box.className = 'cmIngBox';
        box.setAttribute('data-namn', mattNamn(ing.namn));
        box.setAttribute('aria-label', ing.namn);
        box.style.cssText = 'margin-right:7px;';
        cells[0].insertBefore(box, cells[0].firstChild);
        box.addEventListener('click', function (e) { e.stopPropagation(); });
        box.addEventListener('change', function () {
          sattAvbock(mattNyckel(ing.namn), box.checked); syncMatt();
        });
        tr.style.cursor = 'pointer';
        tr.addEventListener('click', function (e) {
          if (e.target.closest('a,button,input,select')) return;
          box.checked = !box.checked;
          sattAvbock(mattNyckel(ing.namn), box.checked); syncMatt();
        });
      });
      syncMatt();
    }
    paintTimers();   /* ⏲️ multitimer-raden återfylls efter varje stegbyte */
  }

  /* 🎉 "HUR GICK DET?" (förslag 1, ägarorder 2026-12-27: verifiera från
     Klart-flödet) – visar receptets maskiner som knappar i overlayen;
     valet öppnar EXAKT samma verifieringsdialog som maskinchipen
     (maskinmatch.js, PIN-låset + recept:testad-metan gäller). */
  function fragaHurDetGick() {
    if (!overlay) { return; }
    var lista = overlay.querySelector('#cmLista');
    if (!lista) { close(); return; }
    var val = receptMaskiner().map(function (namn) {
      var m = window.__MK_MASKIN_ID ? window.__MK_MASKIN_ID(namn) : null;
      var meta = MK_META.prim.concat(MK_META.alt).filter(function (p) { return p.namn === namn; })[0];
      return { namn: namn, id: m ? m.id : '', dbNamn: m ? m.namn : namn, info: meta ? meta.info : '' };
    }).filter(function (m) { return m.id; });
    lista.innerHTML = '<div style="text-align:center;padding:26px 10px;">' +
      '<div style="font-size:2.6rem;">🎉</div>' +
      '<div style="font-size:1.15rem;font-weight:800;margin:8px 0 4px;">Klart – bra jobbat!</div>' +
      '<div style="opacity:.8;font-size:.9rem;margin-bottom:18px;">Lagningen är räknad. Hur gick det?</div>' +
      (val.length
        ? '<div style="font-size:.8rem;opacity:.75;margin-bottom:8px;">✅ Verifiera receptet i den maskin du körde (öppnar dialogen med program/tid förifyllda – PIN krävs som vanligt):</div>' +
          '<div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center;">' +
          val.map(function (m) {
            return '<button type="button" class="cmHurDet" data-id="' + escM(m.id) + '" data-namn="' + escM(m.dbNamn) + '" data-forslag="' + escM(m.info) + '" style="background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.4);border-radius:10px;padding:10px 14px;font-weight:700;cursor:pointer;font-family:inherit;font-size:.85rem;">✅ ' + escM(m.namn) + '</button>';
          }).join('') +
          '</div>' +
          '<div style="opacity:.55;font-size:.78rem;margin-top:14px;">Du kan även verifiera senare: håll inne maskinchipet på receptsidan i 3 sek.</div>'
        : '<div style="opacity:.75;font-size:.85rem;">Receptets maskiner hittades inte i maskindatabasen – verifiera via maskinchipet på receptsidan.</div>') +
      '<button type="button" id="cmHurStang" style="margin-top:20px;background:#27ae60;color:#fff;border:none;border-radius:10px;padding:11px 22px;font-weight:700;cursor:pointer;font-family:inherit;font-size:.95rem;">Stäng</button>' +
      '</div>';
    overlay.querySelectorAll('.cmHurDet').forEach(function (b) {
      b.onclick = function () {
        var o = { id: b.getAttribute('data-id'), namn: b.getAttribute('data-namn'), forslag: b.getAttribute('data-forslag') };
        close();
        try { window.__MK_VERIF(o); } catch (eV) {}
        var pv = document.getElementById('mk-provenance');
        if (pv) renderProvenance(pv);
      };
    });
    var stang = overlay.querySelector('#cmHurStang');
    if (stang) stang.onclick = function () {
      close();
      var pv = document.getElementById('mk-provenance');
      if (pv) renderProvenance(pv);
    };
  }

  function miniBtn() {
    return 'background:rgba(255,255,255,.15);color:#fff;border:none;border-radius:10px;padding:9px 13px;font-size:.95rem;font-weight:700;cursor:pointer;';
  }

  /* ============================================================
     #3 PROVENIENSHUVUD – faktarad som i seriösa kokböcker
     "★★★★ · Tillagad 3 ggr · Senast: 2026-07-09 · Verifierad med Midea..."
     Data: localStorage (betyg/tillagningar) + recept:maskiner-metadatan.
     ============================================================ */
  var ratingData = {};
  try { ratingData = JSON.parse(localStorage.getItem('recept-' + location.pathname.split('/').pop()) || '{}'); } catch (e) {}

  function renderProvenance(el) {
    if (!el) return;
    const filnamn = location.pathname.split('/').pop() || '';
    var r = {};
    try { r = JSON.parse(localStorage.getItem('recept-' + location.pathname.split('/').pop()) || '{}'); } catch (e) {}
    var k = {};
    try { k = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) {}
    var parts = [];
    /* Globalt betyg (alla besökare, via betyg.js) före lokalt */
    var g = window.__MK_PROV_GLOBAL;
    if (g && g.count) {
      parts.push('<span style="color:#f1c40f;letter-spacing:2px;">' + '★'.repeat(Math.round(g.avg)) + '</span> ' +
        g.avg.toFixed(1).replace('.', ',') + ' (' + g.count + ' ' + (g.count === 1 ? 'röst' : 'röster') + ')');
    } else {
      parts.push(r.rating ? '<span style="color:#f1c40f;letter-spacing:2px;">' + '★'.repeat(r.rating) + '</span>' : '<span style="opacity:.55;">Ej betygsatt</span>');
    }
    parts.push(k.cooked ? 'Tillagad <b>' + k.cooked + '</b> ' + (k.cooked === 1 ? 'gång' : 'ggr') : 'Ännu inte provlagad');
    if (k.lastCooked) parts.push('Senast: ' + k.lastCooked);
    /* 🌍 GLOBAL lagat-räknare (förslag 3, ägarorder 2026-12-27): anonym
       Abacus-räknare som ALLA besökare räknas i (betyg.js, en notering
       per webbläsare & dag). Fylls async efter texten. */
    parts.push('<span id="mk-lagat-global" style="opacity:.55;">🌍 …</span>');
    /* 🛡️ "Verifierad med <maskiner>" BORTTAGEN (användarens regel
       2026-11-01: det var ett osant påstående – metan listar bara
       vilka maskiner som ANVÄNDS). Maskinerna visas istället som
       🔧-thumbs med länkar ÖVER receptet (maskinmatch.js) och
       verifieringsstatus ägs av bock-/⏳-systemet (punkt 100–108). */

    el.innerHTML = '<span style="font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:#a5967e;display:block;margin-bottom:4px;">Ur Maskinkökets samling</span>' +
      parts.join('<span style="opacity:.35;margin:0 8px;">·</span>');
    /* 🌍 global räknare async (förslag 3) – hit endast i Klart-flödet, GET ökar aldrig */
    try {
      if (window.__MK_BETYG && window.__MK_BETYG.lagat && el.querySelector('#mk-lagat-global')) {
        window.__MK_BETYG.lagat(filnamn).then(function (n) {
          var sp = el.querySelector('#mk-lagat-global');
          if (sp && n > 0) sp.innerHTML = '🌍 Lagat ' + n + (n === 1 ? ' gång' : ' ggr') + ' i Maskinköket';
          else if (sp) sp.remove();
        }).catch(function () { var sp = el.querySelector('#mk-lagat-global'); if (sp) sp.remove(); });
      }
    } catch (eG) {}
  }

  (function initProvenance() {
    var header = document.querySelector('header');
    if (!header) return;
    var bar = document.createElement('div');
    bar.id = 'mk-provenance';
    bar.className = 'card';
    bar.style.cssText = 'font-size:.88rem;padding:14px 20px;border-top:3px double #c9b99a;border-bottom:3px double #c9b99a;border-radius:10px;';
    header.parentNode.insertBefore(bar, header.nextSibling);
    renderProvenance(bar);

    /* Betyg.js anropar denna när globalt betyg hämtats/röstats */
    window.__MK_PROV_REFRESH = function () {
      if (window.__MK_BETYG) {
        __MK_BETYG.get(location.pathname.split('/').pop()).then(function (g) {
          window.__MK_PROV_GLOBAL = g;
          renderProvenance(bar);
        });
      } else renderProvenance(bar);
    };
  })();

  /* ============================================================
     #9 RELATERADE RECEPT – "samma maskin" + "liknande taggar"
     Byggs automatiskt av övriga recepts metadata. Cachas per session.
     ============================================================ */
  (async function related() {
    var myFile = decodeURIComponent(location.pathname.split('/').pop());
    var all = null;
    try { all = JSON.parse(sessionStorage.getItem('mk-related')); } catch (e) {}

    if (!all) {
      var files = [];
      try {
        var dIx = await (await fetch((window.__MK_ROT || '../') + 'json/recept-index.json', { cache: 'no-store' })).json();
        if (dIx && dIx.recept && dIx.recept.length) files = dIx.recept.map(function (r) { return r.fil; })
          .filter(function (f) { return /\.html?$/i.test(f); });
      } catch (e) {}
      if (!files.length) try {
        var parts = location.pathname.split('/').filter(Boolean);
        var user = location.hostname.split('.')[0];
        var repo = parts.length > 1 ? parts[0] : user + '.github.io';
        var res = await fetch('https://api.github.com/repos/' + user + '/' + repo + '/contents/recept?ref=main');
        if (res.ok) files = (await res.json())
          .filter(function (i) { return i.type === 'file' && /\.html?$/i.test(i.name); })
          .map(function (i) { return i.name; });
      } catch (e) {}
      all = [];
      for (var i = 0; i < files.length; i++) {
        try {
          var html = await (await fetch((window.__MK_ROT || '../') + 'recept/' + files[i].split('/').map(encodeURIComponent).join('/'))).text();
          var doc = new DOMParser().parseFromString(html, 'text/html');
          var g = function (n) { var el = doc.querySelector('meta[name="recept:' + n + '"]'); return el ? el.content : ''; };
          all.push({
            file: files[i],
            namn: g('namn') || files[i].replace(/\.html$/i, ''),
            emoji: g('emoji') || '🍽️',
            maskiner: g('maskiner'),
            taggar: g('taggar').toLowerCase().split(',').map(function (t) { return t.trim(); }).filter(Boolean)
          });
        } catch (e) {}
      }
      try { sessionStorage.setItem('mk-related', JSON.stringify(all)); } catch (e) {}
    }

    var meMeta = document.querySelector('meta[name="recept:maskiner"]');
    var meTagsEl = document.querySelector('meta[name="recept:taggar"]');
    var meMask = (meMeta ? meMeta.content : '').toLowerCase();
    var meTags = meTagsEl ? meTagsEl.content.toLowerCase().split(',').map(function (t) { return t.trim(); }) : [];
    var others = all.filter(function (r) { return r.file !== myFile; });
    if (!others.length) return;

    // Samma maskin: dela på maskinnamn (grov matchning per ord >3 tecken)
    function sharesMachine(r) {
      var words = meMask.split(/[^a-zåäö0-9-]+/i).filter(function (w) { return w.length > 3; });
      return words.some(function (w) { return r.maskiner.toLowerCase().indexOf(w) !== -1; });
    }
    function sharedTags(r) {
      return r.taggar.filter(function (t) { return meTags.indexOf(t) !== -1; }).length;
    }

    var same = others.filter(sharesMachine).slice(0, 4);
    var similar = others.filter(function (r) { return sharedTags(r) > 0 && same.indexOf(r) === -1; })
      .sort(function (a, b) { return sharedTags(b) - sharedTags(a); }).slice(0, 4);
    if (!same.length && !similar.length) return;

    function chip(r) {
      return '<a href="' + (window.__MK_ROT || '../') + 'recept/' + r.file.split('/').map(encodeURIComponent).join('/') + '" style="display:inline-flex;align-items:center;gap:6px;background:#f0ebe3;border-radius:999px;padding:8px 16px;margin:3px 4px 3px 0;text-decoration:none;color:#2c3e50;font-size:.87rem;font-weight:600;">' + r.emoji + ' ' + r.namn + '</a>';
    }

    var box = document.createElement('div');
    box.className = 'card no-print';
    box.innerHTML = '<h2 style="font-size:1.05rem;margin-bottom:8px;">📚 Se även</h2>' +
      (same.length ? '<div style="font-size:.8rem;color:#5f6e70;margin:6px 0 2px;">Fler recept för samma maskin:</div>' + same.map(chip).join('') : '') +
      (similar.length ? '<div style="font-size:.8rem;color:#5f6e70;margin:10px 0 2px;">Liknande recept:</div>' + similar.map(chip).join('') : '');
    var footer = document.querySelector('footer');
    if (footer) footer.parentNode.insertBefore(box, footer);
    else document.body.appendChild(box);
  })();

})();

/* ============================================================
   🧩 SPEC 336 (ägarorder): INGREDIENSDELAR – "Bak · Fyllning ·
   Pensling". Rader med VERSAL-prefix ("🥯 FYLLNING: Strösocker")
   grupperas under rubrikrader; raderna utan prefix blir "🥖 Bak".
   Körs SENT (1,2 s) så kalkyl/skala/avbockning redan läst tabellen.
   Rubrikraden har 1 td (colspan) → kocklägets lasIngredienser,
   v2-reserven m.fl. ignorerar den naturligt.
   ============================================================ */
(function ingrediensDelar() {
  'use strict';
  var NAMN = {
    FYLLNING: '🥯 Fyllning', DEKORATION: '🎨 Dekoration & pensling', PENSLING: '🎨 Pensling',
    TOPPING: '🍒 Topping', GLASYR: '🧁 Glasyr', FROSTING: '🧁 Frosting', SAS: '🥣 Sås', SÅS: '🥣 Sås',
    MARINAD: '🫙 Marinad', GARNERING: '🌿 Garnering', FYLLNING2: '🥯 Fyllning', KRYDDSMET: '🧂 Kryddsmet'
  };
  function korDelar() {
    var tbl = document.querySelector('.mk-ing2');
    if (!tbl) {
      var cards = document.querySelectorAll('.card');
      for (var i = 0; i < cards.length; i++) {
        var h = cards[i].querySelector('h2');
        if (h && /ingrediens/i.test(h.textContent)) { tbl = cards[i].querySelector('table'); break; }
      }
    }
    if (!tbl || tbl.getAttribute('data-mk-delar')) return;
    var rader = [];
    tbl.querySelectorAll('tr').forEach(function (tr) {
      if (tr.querySelector('th') || tr.classList.contains('tot') || tr.classList.contains('mk-del-rubrik')) return;
      var td = tr.querySelector('td');
      if (!td || tr.querySelectorAll('td').length < 2) return;
      var txt = (td.textContent || '').replace(/\s+/g, ' ').trim();
      if (/^total/i.test(txt)) return;
      var m = txt.match(/^[^A-Za-zÅÄÖåäö0-9]*([A-ZÅÄÖ]{3,20})\s*:/);
      rader.push({ tr: tr, grupp: m ? m[1] : '' });
    });
    if (!rader.length || !rader.some(function (r) { return r.grupp; })) return;   /* inga delar → rör inget */
    tbl.setAttribute('data-mk-delar', '1');
    var antalKol = Math.max(2, (tbl.querySelector('tr') || { children: [] }).children.length);
    function rubrikRad(text) {
      var tr = document.createElement('tr');
      tr.className = 'mk-del-rubrik';
      var td = document.createElement('td');
      td.setAttribute('colspan', String(antalKol));
      td.textContent = text;
      tr.appendChild(td);
      return tr;
    }
    var senaste = null, basRubrikSatt = false;
    rader.forEach(function (r) {
      var g = r.grupp || 'BAS';
      if (g === senaste) return;
      senaste = g;
      var text;
      if (g === 'BAS') {
        if (basRubrikSatt) return;
        basRubrikSatt = true;
        text = '🥖 Bak';
      } else {
        text = NAMN[g] || ('🧩 ' + g.charAt(0) + g.slice(1).toLowerCase());
      }
      r.tr.parentNode.insertBefore(rubrikRad(text), r.tr);
    });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { setTimeout(korDelar, 1200); });
  } else setTimeout(korDelar, 1200);
})();
