/* PLATS: /assets/hydrering.js  (laddas av site.js på RECEPTSIDOR)
   ============================================================
   💧 HYDRERINGSVÄLJARE (användarens beställning): på DEGRECEPT
   ska besökaren kunna VÄLJA hydreringen – vattnet räknas om.

   · Visas ENDAST på degrecept: tabellen har mjöl + vatten OCH
     titel/taggar/text nämner deg/bröd/pizza/bulle/limpa/pita
     (eller en 💧 Hydrering-text finns i receptet).
   · Torrbas = rader vars namn matchar mjöl/stärkelse/gryn/whey/
     proteinpulver (samma definition som receptens hydreringstext).
   · Vätska = vatten (100%) + mjölk (87%) + yoghurt/fil (80%) +
     kvarg (78%) + ägg (76%) – viktat vatteninnehåll.
   · Väljaren ändrar ENDAST Vatten-raden (den fria variabeln):
     nytt vatten = torrbas × mål% − övrig vätska.
   · Ingenting sparas i filen – ändringen är per besökare
     (localStorage mk-hydr:<fil>) och återställs med ett klick.
     Live-kalkylen räknas om via __MK_KALKYL_REFRESH.
   · Panelen städas ur sparad HTML (#mk-hydr i redigera.js-listan).
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_HYDR_LOADED) return;
  window.__MK_HYDR_LOADED = true;

  var isRecipePage = (window.__MK_IS_RECIPE !== undefined ? window.__MK_IS_RECIPE : !!document.querySelector('meta[name="recept:namn"]'));
  if (!isRecipePage) return;

  /* torrbas-ord och vätske-ord (andel vatten per gram) */
  var TORR_RE = /mjöl|mjol|semolina|durum|rågsikt|graham|stärkelse|starkelse|whey|proteinpulver|mannagryn|havregryn/i;
  var VATSKA = [
    { re: /^vatten$|^vatten\s|ljummet vatten|kallt vatten/i, andel: 1.0, vatten: true },
    { re: /mjölk|mjolk/i, andel: 0.87 },
    { re: /yoghurt|fil(mjölk)?$|a-fil/i, andel: 0.80 },
    { re: /kvarg|kesella/i, andel: 0.78 },
    { re: /ägg|agg/i, andel: 0.76 }
  ];
  var NYCKEL = 'mk-hydr:' + decodeURIComponent(location.pathname.split('/').pop());
  /* Ändrad grundmängd: tidigare reglageval får inte ersätta receptets vattenmängd. */
  if (document.body.hasAttribute('data-mk-pizza-hydr')) NYCKEL += ':v3';

  function ingTable() {
    var t = document.querySelector('.mk-ing2');
    if (t) return t;
    var cards = document.querySelectorAll('.card');
    for (var i = 0; i < cards.length; i++) {
      var h = cards[i].querySelector('h2');
      if (h && /ingrediens/i.test(h.textContent)) return cards[i].querySelector('table');
    }
    return null;
  }
  function rowName(tr) {
    var td = tr.querySelector('td');
    if (!td) return '';
    var c = td.cloneNode(true);
    c.querySelectorAll('.mg, .mk-rowbtn, .mk-saknas, .mk-prodlank, .drop, .no-print').forEach(function (x) { x.remove(); });
    return c.textContent.replace(/[✕✖]/g, '').trim();
  }
  function qtyCell(tr) { return tr.querySelector('.mg') || tr.querySelectorAll('td')[1] || null; }
  function gram(tr) {
    var c = qtyCell(tr);
    var m = c && c.textContent.match(/([\d.,]+)\s*(g|kg)\b/i);
    if (!m) return 0;
    var n = parseFloat(m[1].replace(',', '.'));
    return /kg/i.test(m[2]) ? n * 1000 : n;
  }

  /* Analysera tabellen → { torrbas, vatska(exkl vatten), vattenTr, rader } */
  function analysera() {
    var tbl = ingTable();
    if (!tbl) return null;
    var torr = 0, ovrigVatska = 0, vattenTr = null, vattenG = 0;
    tbl.querySelectorAll('tr').forEach(function (tr) {
      var n = rowName(tr);
      if (!n || /^(total|summa|ingrediens)/i.test(n)) return;
      var g = gram(tr);
      if (!g) return;
      if (TORR_RE.test(n)) { torr += g; return; }
      for (var i = 0; i < VATSKA.length; i++) {
        if (VATSKA[i].re.test(n)) {
          if (VATSKA[i].vatten && !vattenTr) { vattenTr = tr; vattenG = g; }
          else ovrigVatska += g * VATSKA[i].andel;
          return;
        }
      }
    });
    if (!torr || !vattenTr) return null;
    return { torr: torr, ovrig: ovrigVatska, vattenTr: vattenTr, vattenG: vattenG };
  }

  /* Är det här ett DEGRECEPT? titel/taggar/beskrivning eller 💧-text */
  function arDeg() {
    var meta = function (n) {
      var m = document.querySelector('meta[name="recept:' + n + '"]');
      return m ? (m.content || '') : '';
    };
    var txt = (document.title + ' ' + meta('namn') + ' ' + meta('taggar') + ' ' + meta('beskrivning')).toLowerCase();
    if (/\bdeg\b|pizzadeg|bröddeg|bröd|limpa|bulle|pita|toast|baguette|pizza/.test(txt)) return true;
    return !!Array.prototype.find.call(document.querySelectorAll('p, .card p'), function (p) {
      return /hydrering/i.test(p.textContent);
    });
  }

  function fmt(n) { return String(Math.round(n)); }

  /* Pizzadegen har en uttrycklig definition och en angiven grundmängd.
     Håll ändringen lokal till detta recept och låt satsväljaren skala den. */
  function pizzaValjare(a, card, tbl) {
    var vatten = a.vattenTr;
    var total = Array.prototype.find.call(tbl.querySelectorAll('tr'), function (tr) {
      return /^total/i.test(rowName(tr));
    });
    var faktorVidStart = window.__MK_SKALA_F || 1;
    function ursprung(tr) {
      var cell = qtyCell(tr);
      var span = cell && cell.querySelector('.mk-skala');
      return span ? span.getAttribute('data-orig') : (cell ? cell.textContent : '');
    }
    var vattenOrig = parseFloat(String(ursprung(vatten)).replace(',', '.'));
    var totalOrig = total ? parseFloat(String(ursprung(total)).replace(',', '.')) : 0;
    var torrOrig = a.torr / faktorVidStart;
    var ovrigOrig = a.ovrig / faktorVidStart;
    if (!isFinite(vattenOrig) || !torrOrig) return;
    var origProcent = Math.round((vattenOrig + ovrigOrig) / torrOrig * 100);
    var box = document.createElement('div');
    box.id = 'mk-hydr';
    box.className = 'no-print';
    box.style.cssText = 'margin-top:14px;padding:14px 16px;background:#eef7fb;border:1.5px solid #cfe5ef;border-radius:12px;font-size:.9rem;';
    box.innerHTML = '<label for="mk-hydr-sl"><b>💧 Välj hydrering</b></label> ' +
      '<span style="color:#5f6e70;font-size:.85em;">(original cirka ' + origProcent + ' %)</span>' +
      '<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:8px;">' +
      '<input type="range" id="mk-hydr-sl" min="' + origProcent + '" max="80" step="1" value="' + origProcent + '" style="flex:1;min-width:140px;accent-color:#2980b9;">' +
      '<output for="mk-hydr-sl" id="mk-hydr-val" style="font-weight:800;color:#2980b9;min-width:48px;"></output>' +
      '<button type="button" id="mk-hydr-reset" style="border:0;border-radius:9px;padding:8px 14px;font-weight:700;cursor:pointer;">Återställ</button></div>' +
      '<div id="mk-hydr-info" aria-live="polite" style="margin-top:8px;line-height:1.5;"></div>' +
      '<p style="margin-top:8px;color:#5f6e70;font-size:.85em;">Beräknat som vatten plus cirka 80 % av yoghurten, delat med mjöl och proteinpulver. Endast vattnet ändras; degens totalvikt ökar. Högre hydrering är inte verifierad och kan kräva annan hantering. Välj före kockläget.</p>';
    card.appendChild(box);
    var sl = box.querySelector('#mk-hydr-sl');
    var info = box.querySelector('#mk-hydr-info');
    function skriv(tr, bas, faktor) {
      if (!tr) return;
      var cell = qtyCell(tr);
      if (!cell) return;
      if (!tr.hasAttribute('data-mk-hydr-orig')) {
        tr.setAttribute('data-mk-hydr-orig', JSON.stringify({mangd: ursprung(tr), data: tr.getAttribute('data-mangd')}));
      }
      var visat = Math.round(bas * faktor) + ' g';
      if (Math.abs(faktor - 1) > 0.001) {
        var span = document.createElement('span');
        span.className = 'mk-skala';
        span.setAttribute('data-orig', Math.round(bas) + ' g');
        span.textContent = visat;
        cell.replaceChildren(span);
      } else cell.textContent = visat;
      if (tr.hasAttribute('data-mangd')) tr.setAttribute('data-mangd', visat);
    }
    function satt(procent, spara) {
      var f = window.__MK_SKALA_F || 1;
      var bas = procent === origProcent ? vattenOrig : Math.max(0, (torrOrig * procent) / 100 - ovrigOrig);
      skriv(vatten, bas, f);
      if (total && totalOrig) skriv(total, totalOrig + bas - vattenOrig, f);
      box.querySelector('#mk-hydr-val').textContent = procent + ' %';
      var differens = Math.round(bas * f) - Math.round(vattenOrig * f);
      info.textContent = 'Vatten: ' + Math.round(bas * f) + ' g' +
        (differens ? ' (' + (differens > 0 ? '+' : '') + differens + ' g jämfört med originalet för vald sats)' : ' (originalet för vald sats)') +
        (totalOrig ? ' · Total deg: cirka ' + Math.round((totalOrig + bas - vattenOrig) * f) + ' g.' : '.');
      if (spara) {
        try {
          if (procent === origProcent) localStorage.removeItem(NYCKEL);
          else localStorage.setItem(NYCKEL, String(procent));
        } catch (e) {}
      }
      if (window.__MK_KALKYL_REFRESH) window.__MK_KALKYL_REFRESH();
      try { document.dispatchEvent(new CustomEvent('mk-hydr-andrad')); } catch (e) {}
    }
    sl.addEventListener('input', function () { satt(+sl.value, true); });
    box.querySelector('#mk-hydr-reset').addEventListener('click', function () {
      sl.value = origProcent;
      satt(origProcent, true);
    });
    document.addEventListener('mk-skala', function () { if (box.isConnected) satt(+sl.value, false); });
    /* Vid redigering ska ägaren se och kunna ändra receptets original,
       inte en besökares val. Väljaren återkommer vid nästa sidladdning. */
    window.__MK_PIZZA_HYDR_EDIT = function () {
      if (window.__MK_SKALA_APPLY && (window.__MK_SKALA_F || 1) !== 1) window.__MK_SKALA_APPLY(1);
      sl.value = origProcent;
      satt(origProcent, false);
      [vatten, total].forEach(function (tr) {
        if (!tr || !tr.hasAttribute('data-mk-hydr-orig')) return;
        var original = JSON.parse(tr.getAttribute('data-mk-hydr-orig'));
        var cell = qtyCell(tr);
        if (cell) cell.textContent = original.mangd;
        if (original.data === null) tr.removeAttribute('data-mangd');
        else tr.setAttribute('data-mangd', original.data);
        tr.removeAttribute('data-mk-hydr-orig');
      });
      box.remove();
      delete window.__MK_PIZZA_HYDR_EDIT;
    };
    var sparad;
    try { sparad = parseInt(localStorage.getItem(NYCKEL), 10); } catch (e) {}
    if (sparad >= origProcent && sparad <= 80) sl.value = sparad;
    satt(+sl.value, false);
  }

  function bygg() {
    if (document.getElementById('mk-hydr')) return;
    if (!arDeg()) return;
    var a = analysera();
    if (!a) return;
    var tbl = ingTable();
    var card = tbl.closest('.card') || tbl.parentNode;
    if (document.body.hasAttribute('data-mk-pizza-hydr')) {
      pizzaValjare(a, card, tbl);
      return;
    }

    var origVatten = a.vattenG;                     /* filens originalvärde */
    var origHydr = (a.vattenG + a.ovrig) / a.torr;  /* receptets hydrering */

    var box = document.createElement('div');
    box.id = 'mk-hydr';
    box.className = 'no-print';
    box.style.cssText = 'margin-top:10px;padding:12px 16px;background:linear-gradient(135deg,#eef7fb,#f4fbf6);' +
      'border:1.5px solid #cfe5ef;border-radius:12px;font-size:.88rem;';
    box.innerHTML =
      '<b>💧 Välj hydrering</b> <span style="color:#5f6e70;font-size:.8rem;">(receptets: ' + Math.round(origHydr * 100) + '% – vattnet räknas om, inget annat ändras)</span>' +
      '<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:8px;">' +
        '<input type="range" id="mk-hydr-sl" min="45" max="80" step="1" value="' + Math.round(origHydr * 100) + '"' +
          ' style="flex:1;min-width:140px;accent-color:#2980b9;">' +
        '<span id="mk-hydr-val" style="font-weight:800;color:#2980b9;font-size:1.05rem;min-width:46px;text-align:center;">' + Math.round(origHydr * 100) + '%</span>' +
        '<button type="button" id="mk-hydr-reset" style="background:#ecf0f1;color:#2c3e50;border:none;border-radius:9px;' +
          'padding:7px 14px;font-weight:700;cursor:pointer;font-family:inherit;font-size:.8rem;">↩️ Recept</button>' +
      '</div>' +
      '<div id="mk-hydr-info" style="margin-top:6px;font-size:.8rem;color:#5f6e70;"></div>';
    card.appendChild(box);

    var sl = box.querySelector('#mk-hydr-sl');
    var val = box.querySelector('#mk-hydr-val');
    var info = box.querySelector('#mk-hydr-info');

    function satt(procent, spara) {
      var mal = procent / 100;
      var nyVatten = Math.max(0, a.torr * mal - a.ovrig);
      var cell = qtyCell(a.vattenTr);
      if (!cell) return;
      cell.textContent = fmt(nyVatten) + ' g';
      if (a.vattenTr.hasAttribute('data-mangd')) a.vattenTr.setAttribute('data-mangd', fmt(nyVatten) + ' g');
      val.textContent = procent + '%';
      var diff = Math.round(nyVatten - origVatten);
      info.textContent = diff === 0
        ? 'Vatten: ' + fmt(nyVatten) + ' g (receptets original)'
        : 'Vatten: ' + fmt(nyVatten) + ' g (' + (diff > 0 ? '+' : '') + diff + ' g mot receptet) · '
          + (procent >= 70 ? 'Lös deg – degskrapa & våta händer! 🖐️'
             : procent >= 62 ? 'Mjuk, lätthanterad deg 👍'
             : procent >= 55 ? 'Fast, lättkavlad deg 🥖'
             : 'Mycket fast deg – kräver ordentlig knådning 💪');
      if (spara) {
        try {
          if (diff === 0) localStorage.removeItem(NYCKEL);
          else localStorage.setItem(NYCKEL, String(procent));
        } catch (e) {}
      }
      if (window.__MK_KALKYL_REFRESH) window.__MK_KALKYL_REFRESH();
    }

    sl.addEventListener('input', function () { satt(+sl.value, true); });
    box.querySelector('#mk-hydr-reset').addEventListener('click', function () {
      sl.value = Math.round(origHydr * 100);
      satt(+sl.value, true);
      if (window.__MK_TOAST) window.__MK_TOAST('↩️ Vattnet återställt till receptets ' + Math.round(origHydr * 100) + '%');
    });

    /* återställ besökarens tidigare val */
    try {
      var sparad = parseInt(localStorage.getItem(NYCKEL));
      if (sparad >= 45 && sparad <= 80 && sparad !== Math.round(origHydr * 100)) {
        sl.value = sparad;
        satt(sparad, false);
      } else {
        satt(Math.round(origHydr * 100), false);
      }
    } catch (e) { satt(Math.round(origHydr * 100), false); }
  }

  /* vänta in ev. tabell-ombyggnad (ingrediens.js bygger mk-ing2) */
  function start() { setTimeout(bygg, 900); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
