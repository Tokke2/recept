/* ============================================================
   🧬 varianter.js – SPEC 293 + 295–299 (ägarorder 2026-11-29)
   Varianter av recept i stället för dubblettrecept.

   · 1189: varianter kan ha EXTRAINGREDIENSER – när besökaren
     trycker 🧪 Testa varianten läggs de in som 🧬-rader i
     ingredienstabellen → följer automatiskt med i inköpslistan
     och "Ställ fram allt".
   · 1192: 🧪-läget lägger dessutom ett eget 🧬-steg i kockläget
     (recept.js läser sessionStorage mk-variant-test).
   · ADMIN-VERIFIERING (ägarorder): 🧪-knappen visas för BESÖKARE
     endast när ägaren ✅-verifierat varianten. Overifierade
     varianter visas med "ej verifierad ännu". Ägaren kan alltid
     testa, och ✅-verifierar via knapp i upplåst läge.
   · 1194: valfri bild per variant (URL, t.ex. ur galleriet).
   · 1188: i adminens receptskapare bevakas receptnamnet – liknar det
     ett befintligt recept föreslås en VARIANT i stället.

   Data: json/varianter.json { varianter: { "recept/kat/fil.html":
     [ { namn, beskrivning, datum, ingredienser[], bild, verifierad } ] } }
   ============================================================ */
(function () {
  'use strict';

  var MASKINORD = /\s*[–—-]?\s*\b(bakmaskin(en)?|airfryer(n)?|glassmaskin(en)?|matberedare(n)?|blender(n)?|mixer(n)?|riskokare(n)?|maskin(en)?)\b\s*/gi;
  var JSONFIL = 'json/varianter.json';
  var ROOT = window.__MK_ROOT || './';
  var TESTKEY = 'mk-variant-test';

  function esc(t) {
    return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function tvattaNamn(n) {
    return String(n || '').replace(MASKINORD, ' ').replace(/\s{2,}/g, ' ').replace(/\s*[–—-]\s*$/, '').trim();
  }
  function arUpplast() {
    try {
      var v = sessionStorage.getItem('mk-edit-unlocked');
      return !!v && Date.now() - parseInt(v, 10) < 30 * 60 * 1000;
    } catch (e) { return false; }
  }

  /* ════════════════ 1188: NYTT RECEPT-VAKTEN ════════════════ */
  if (/nytt-recept\.html$/i.test(location.pathname)) {
    var index = null;
    function tokens(s) {
      return String(s || '').toLowerCase().replace(MASKINORD, ' ')
        .replace(/[åä]/g, 'a').replace(/ö/g, 'o').replace(/[^a-z0-9]+/g, ' ')
        .split(' ').filter(function (t) { return t.length >= 4; });
    }
    function lik(namn, fil) {
      var a = tokens(namn), b = tokens(fil.replace(/^.*\//, '').replace(/\.html$/, '').replace(/-/g, ' '));
      if (!a.length || !b.length) return false;
      var traff = a.filter(function (t) { return b.indexOf(t) !== -1; });
      return traff.length >= 2 || traff.some(function (t) { return t.length >= 6; });
    }
    function kolla() {
      var falt = document.getElementById('fNamn');
      var gammalt = document.getElementById('mk-var-tips');
      if (!falt || !index) return;
      var hit = null;
      if (falt.value.trim().length >= 4) {
        for (var i = 0; i < index.length; i++) {
          if (lik(falt.value, index[i].fil)) { hit = index[i]; break; }
        }
      }
      if (!hit) { if (gammalt) gammalt.remove(); return; }
      var visat = tvattaNamn(hit.fil.replace(/^.*\//, '').replace(/\.html$/, '').replace(/-/g, ' '));
      var html = '🧬 <b>Liknar ett recept som redan finns:</b> <a href="' + esc(ROOT + 'recept/' + hit.fil) + '" target="_blank" rel="noopener" style="color:#8e44ad;font-weight:700;">' + esc(visat) + '</a>.' +
        '<br>Gör hellre en <b>variant</b>: öppna receptet → lås upp ✏️ → <b>➕ Ny variant</b> – så slipper du dubbletter.';
      if (gammalt) { gammalt.innerHTML = html; return; }
      var tips = document.createElement('div');
      tips.id = 'mk-var-tips';
      tips.style.cssText = 'margin:8px 0;background:rgba(142,68,173,.08);border:1.5px solid #8e44ad;border-radius:12px;' +
        'padding:11px 14px;font-size:.85rem;line-height:1.55;font-family:Segoe UI,system-ui,sans-serif;color:#2c3e50;';
      tips.innerHTML = html;
      var rad = falt.closest('div') || falt.parentElement;
      rad.insertAdjacentElement('afterend', tips);
    }
    function startaNy() {
      var falt = document.getElementById('fNamn');
      if (!falt) { setTimeout(startaNy, 500); return; }
      fetch(ROOT + 'json/recept-index.json?x=' + Date.now(), { cache: 'no-store' })
        .then(function (r) { return r.json(); })
        .then(function (d) { index = (d && d.recept) || []; falt.addEventListener('input', kolla); kolla(); })
        .catch(function () {});
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', startaNy);
    else startaNy();
    return;   /* nytt-recept-sidan: inget mer att göra */
  }

  /* ════════════════ RECEPTSIDOR ════════════════ */
  if (!document.querySelector('meta[name="recept:namn"]')) return;
  var m = location.pathname.match(/(recept\/[^\/]+\/[^\/]+\.html)$/);
  if (!m) return;
  var NYCKEL = m[1];
  var ROT = '../../';
  var dataCache = null;

  async function lasData() {
    try {
      var r = await fetch(ROT + JSONFIL + '?x=' + Date.now(), { cache: 'no-store' });
      if (r.ok) { var d = await r.json(); if (d && typeof d === 'object') return d; }
    } catch (e) {}
    return { varianter: {} };
  }

  /* --- 1189: extraingredienser in/ut ur ingredienstabellen --- */
  function ingTabell() {
    var t = document.querySelector('.mk-ing2');
    if (t) return t;
    var cards = document.querySelectorAll('.card');
    for (var i = 0; i < cards.length; i++) {
      var h = cards[i].querySelector('h2');
      if (h && /ingrediens/i.test(h.textContent)) return cards[i].querySelector('table');
    }
    return null;
  }
  function delaRad(rad) {
    var hit = String(rad).trim().match(/^((?:[\d.,\/½¼¾]+)\s*(?:g|kg|hg|dl|cl|ml|l|msk|tsk|krm|st|port|påse|burk)?\.?)\s+(.+)$/i);
    return hit ? { mangd: hit[1].trim(), namn: hit[2].trim() } : { mangd: '', namn: String(rad).trim() };
  }
  function taBortIngRader() {
    document.querySelectorAll('tr.mk-var-ing').forEach(function (tr) { tr.remove(); });
  }
  function laggIngRader(v) {
    var tbl = ingTabell();
    if (!tbl || !v.ingredienser || !v.ingredienser.length) return;
    var kropp = tbl.querySelector('tbody') || tbl;
    var mall = kropp.querySelector('tr td') ? kropp.querySelector('td').parentElement : null;
    var kolumner = mall ? mall.querySelectorAll('td').length : 2;
    v.ingredienser.forEach(function (rad) {
      var d = delaRad(rad);
      var tr = document.createElement('tr');
      tr.className = 'mk-var-ing';
      tr.style.cssText = 'background:rgba(142,68,173,.07);';
      var h = '<td>🧬 ' + esc(d.namn) + '</td><td>' + esc(d.mangd) + '</td>';
      for (var i = 2; i < kolumner; i++) h += '<td></td>';
      tr.innerHTML = h;
      kropp.appendChild(tr);
    });
  }

  function aktivTest() {
    try { return JSON.parse(sessionStorage.getItem(TESTKEY) || 'null'); } catch (e) { return null; }
  }
  function sattTest(v) {
    try {
      if (v) sessionStorage.setItem(TESTKEY, JSON.stringify({ nyckel: NYCKEL, namn: v.namn, beskrivning: v.beskrivning, ingredienser: v.ingredienser || [] }));
      else sessionStorage.removeItem(TESTKEY);
    } catch (e) {}
  }

  function ruta() {
    var el = document.getElementById('mk-varianter');
    if (el) return el;
    var ankare = document.getElementById('mk-verif-ruta') ||
      (window.__MK_INSTR_SEKTION && window.__MK_INSTR_SEKTION());
    if (!ankare) return null;
    el = document.createElement('div');
    el.id = 'mk-varianter';
    el.style.cssText = 'margin:14px 0;background:var(--card,#fff);border:1.5px solid var(--line,#e0d9cd);' +
      'border-radius:14px;padding:14px 16px;font-family:Segoe UI,system-ui,sans-serif;color:var(--dark,#2c3e50);';
    ankare.insertAdjacentElement('afterend', el);
    return el;
  }

  function bildUrl(u) {
    u = String(u || '').trim();
    if (!u) return '';
    return /^https?:\/\//i.test(u) ? u : ROT + u.replace(/^\/+/, '');
  }

  /* 🔥 KCAL FÖR VARIANTEN (användarens order: "i variant ska man
     kunna göra pizzatoppning, så man kan se total kcal för deg +
     toppning"): varje variants extraingredienser räknas mot
     ingrediensdatabasen + grundreceptets kcal ur sidans egen
     ingredienslängd. ÄRLIGHET: bara ingredienser som matchar
     databasen räknas – alltid märkt ungefärligt. */
  var KDB = null;
  function laddaKdb() {
    if (KDB) return Promise.resolve(KDB);
    return fetch(ROOT + 'json/ingredienser.json', { cache: 'no-store' })
      .then(function (r) { return r.json(); })
      .then(function (d) { KDB = d.ingredienser || []; return KDB; })
      .catch(function () { KDB = []; return KDB; });
  }
  function matchaIng(namn) {
    var n = String(namn || '').toLowerCase().replace(/[\u{1F300}-\u{1FAFF}🧬]/gu, '').trim();
    if (!n) return null;
    var STOP = ['med', 'och', 'finmalt', 'riven', 'rivna', 'färsk', 'färska', 'fryst', 'frysta', 'klass'];
    var ord = n.split(/[^a-zåäö0-9%]+/).filter(function (w) { return w.length > 3 && STOP.indexOf(w) === -1; });
    var bast = null, bastP = 0;
    KDB.forEach(function (d) {
      var dn = String(d.namn || '').toLowerCase();
      var alias = [dn].concat((d.alias || []).map(function (a) { return String(a).toLowerCase(); }));
      alias.forEach(function (pn) {
        var p = 0;
        if (pn === n) p = 100;
        else if (pn.indexOf(n) === 0 || n.indexOf(pn) === 0) p = 70;
        else if (pn.indexOf(n) !== -1 || n.indexOf(pn) !== -1) p = 60;
        else if (ord.length) {
          var pOrd = pn.split(/[^a-zåäö0-9%]+/);
          var tr = ord.filter(function (w) { return pOrd.some(function (x) { return x === w || x.indexOf(w) === 0 || w.indexOf(x) === 0; }); }).length;
          if (tr) p = 20 + tr * 15;
        }
        if (p > bastP) { bastP = p; bast = d; }
      });
    });
    return bastP >= 35 ? bast : null;
  }
  function gramAvText(text) {
    var m = String(text || '').match(/([\d.,]+)\s*g\b/i);
    return m ? parseFloat(m[1].replace(',', '.')) : 0;
  }
  /* grundreceptets kcal (hela satsen) ur ingredienskartan + databasen */
  var DEG_KCAL = null;
  function raknaDeg() {
    if (DEG_KCAL !== null) return Promise.resolve(DEG_KCAL);
    return laddaKdb().then(function () {
      var tbl = ingTabell();
      if (!tbl) { DEG_KCAL = 0; return 0; }
      var kcal = 0, gTot = 0;
      tbl.querySelectorAll('tr').forEach(function (tr) {
        if (tr.classList.contains('tot') || tr.classList.contains('total')) return;
        var tds = tr.querySelectorAll('td');
        if (tds.length < 2) return;
        var namn = (tr.getAttribute('data-namn') || tds[0].textContent || '').trim();
        var g = gramAvText(tr.getAttribute('data-mangd') || tds[1].textContent || '');
        if (!namn || !g) return;
        var d = matchaIng(namn);
        gTot += g;
        if (d) kcal += (+d.kcal || 0) * g / 100;
      });
      DEG_KCAL = (gTot >= 50) ? kcal : 0;
      return DEG_KCAL;
    });
  }
  function variantKcal(v) {
    return raknaDeg().then(function (deg) {
      var tk = 0;
      (v.ingredienser || []).forEach(function (rad) {
        var d = delaRad(rad);
        var g = gramAvText(d.mangd);
        if (!g) return;
        var ing = matchaIng(d.namn);
        if (ing) tk += (+ing.kcal || 0) * g / 100;
      });
      var tot = (deg || 0) + tk;
      var pm = ((document.querySelector('meta[name="recept:portioner"]') || {}).content || '').match(/(\d+)/);
      var st = (pm && +pm[1] >= 2) ? tot / +pm[1] : 0;
      return { deg: deg || 0, topp: tk, tot: tot, st: st };
    });
  }

  function rita(lista) {
    var agare = arUpplast();
    var test = aktivTest();
    if (test && test.nyckel !== NYCKEL) test = null;
    if (!lista.length && !agare) {
      var fanns = document.getElementById('mk-varianter');
      if (fanns) fanns.remove();
      return;
    }
    var el = ruta();
    if (!el) return;
    var h = '<b style="font-size:1.02rem;">🧬 Varianter av receptet</b>';
    if (lista.length) {
      h += '<div style="margin-top:9px;display:flex;flex-direction:column;gap:11px;">' + lista.map(function (v, i) {
        var kor = test && test.namn === v.namn;
        var rad = '<div style="border-left:3px solid #8e44ad;padding:2px 0 2px 11px;" data-var-i="' + i + '">' +
          '<b>' + esc(v.namn) + '</b> ' +
          (v.verifierad
            ? '<span style="font-size:.72rem;background:rgba(39,174,96,.12);color:#27ae60;border:1px solid #27ae60;border-radius:999px;padding:2px 9px;font-weight:700;">✅ Verifierad ' + esc(v.verifierad) + '</span>'
            : '<span style="font-size:.72rem;color:var(--muted,#5f6e70);border:1px solid var(--line,#e0d9cd);border-radius:999px;padding:2px 9px;">🧪 ej verifierad ännu</span>') +
          (v.datum ? ' <span style="font-size:.72rem;color:var(--muted,#5f6e70);">(' + esc(v.datum) + ')</span>' : '') +
          '<div style="font-size:.88rem;line-height:1.5;color:var(--muted,#5f6e70);margin-top:3px;">' + esc(v.beskrivning) + '</div>';
        if (v.bild) {
          rad += '<a href="' + esc(bildUrl(v.bild)) + '" target="_blank" rel="noopener"><img src="' + esc(bildUrl(v.bild)) + '" alt="' + esc(v.namn) + '" loading="lazy" style="max-height:110px;max-width:100%;border-radius:10px;margin-top:7px;display:block;"></a>';
        }
        if (v.ingredienser && v.ingredienser.length) {
          rad += '<div style="font-size:.8rem;margin-top:5px;color:var(--dark,#2c3e50);">🥕 <b>Extra:</b> ' + v.ingredienser.map(esc).join(' · ') + '</div>';
          rad += '<div class="mk-var-kcal" style="font-size:.8rem;margin-top:3px;color:var(--muted,#5f6e70);">🔥 räknar kcal …</div>';
        }
        if (v.verifierad || agare) {
          rad += '<button class="mk-var-testa no-print" data-i="' + i + '" style="margin-top:8px;background:' + (kor ? '#27ae60' : '#8e44ad') + ';color:#fff;border:none;border-radius:9px;padding:8px 14px;font-weight:700;font-size:.8rem;cursor:pointer;font-family:inherit;">' +
            (kor ? '✅ Varianten är PÅ – tryck för att stänga av' : '🧪 Testa varianten' + (v.ingredienser && v.ingredienser.length ? ' (läggs i ingredienserna)' : '')) + '</button>';
        }
        if (agare && !v.verifierad) {
          rad += ' <button class="mk-var-verif no-print" data-i="' + i + '" style="margin-top:8px;background:#27ae60;color:#fff;border:none;border-radius:9px;padding:8px 14px;font-weight:700;font-size:.8rem;cursor:pointer;font-family:inherit;">✅ Verifiera (ägare)</button>';
        }
        return rad + '</div>';
      }).join('') + '</div>';
      if (test) h += '<div style="font-size:.76rem;color:#27ae60;margin-top:9px;">🧬 Varianten följer med i ingredienstabellen, inköpslistan och kockläget tills du stänger av den.</div>';
    } else {
      h += '<div style="font-size:.85rem;color:var(--muted,#5f6e70);margin-top:6px;">Inga varianter ännu.</div>';
    }
    if (agare) {
      h += '<button id="mk-var-ny" class="no-print" style="margin-top:11px;background:#8e44ad;color:#fff;border:none;' +
        'border-radius:10px;padding:9px 16px;font-weight:700;font-size:.85rem;cursor:pointer;font-family:inherit;">➕ Ny variant (ägare)</button>';
    }
    el.innerHTML = h;
    var b = document.getElementById('mk-var-ny');
    if (b) b.onclick = dialog;
    el.querySelectorAll('.mk-var-testa').forEach(function (kn) {
      kn.onclick = function () { vaxlaTest(lista, parseInt(kn.getAttribute('data-i'), 10)); };
    });
    el.querySelectorAll('.mk-var-verif').forEach(function (kn) {
      kn.onclick = function () { verifiera(parseInt(kn.getAttribute('data-i'), 10)); };
    });
    /* återställ testläget efter sidladdning */
    taBortIngRader();
    if (test) {
      var vald = lista.filter(function (v) { return v.namn === test.namn; })[0];
      if (vald) laggIngRader(vald);
    }
    /* 🔥 fyll i kcal-raderna i bakgrunden (deg + toppning = total) */
    lista.forEach(function (v, i) {
      if (!v.ingredienser || !v.ingredienser.length) return;
      variantKcal(v).then(function (k) {
        var cell = el.querySelector('[data-var-i="' + i + '"] .mk-var-kcal');
        if (!cell) return;
        var delar = [];
        if (k.deg) delar.push('deg ≈ ' + Math.round(k.deg) + ' kcal');
        if (k.topp) delar.push('toppning ≈ ' + Math.round(k.topp) + ' kcal');
        if (k.deg || k.topp) {
          delar.push('<b>totalt ≈ ' + Math.round(k.tot) + ' kcal</b>');
          if (k.st) delar.push('≈ ' + Math.round(k.st) + ' kcal/portion');
          cell.innerHTML = '🔥 ' + delar.join(' · ') + ' <span style="opacity:.75;">(ungefärligt – bara ingredienser som finns i databasen räknas)</span>';
        } else {
          cell.textContent = '🔥 kcal kan inte beräknas – ingredienserna matchar inte databasen';
        }
      });
    });
  }

  function vaxlaTest(lista, i) {
    var v = lista[i];
    if (!v) return;
    var test = aktivTest();
    if (test && test.namn === v.namn) { sattTest(null); }
    else { sattTest(v); }
    rita(lista);
  }

  async function verifiera(i) {
    if (!window.__MK_SPARA || !window.__MK_SPARA.save) return;
    var d = await lasData();
    var lista = (d.varianter && d.varianter[NYCKEL]) || [];
    if (!lista[i]) return;
    lista[i].verifierad = new Date().toISOString().slice(0, 10);
    var res = await window.__MK_SPARA.save(JSONFIL, JSON.stringify(d, null, 2),
      '✅ Variant verifierad: ' + lista[i].namn + ' (' + NYCKEL + ')');
    if (res && res.ok) { dataCache = d; rita(lista); }
  }

  function dialog() {
    var gammal = document.getElementById('mk-var-bg');
    if (gammal) gammal.remove();
    var bg = document.createElement('div');
    bg.id = 'mk-var-bg';
    bg.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:320;display:flex;' +
      'align-items:center;justify-content:center;padding:16px;overflow:auto;';
    bg.innerHTML = '<div style="background:#fff;border-radius:18px;padding:22px;max-width:460px;width:100%;' +
      'font-family:Segoe UI,system-ui,sans-serif;color:#2c3e50;max-height:92vh;overflow:auto;">' +
      '<b style="font-size:1.05rem;">🧬 Ny variant</b>' +
      '<p style="font-size:.8rem;color:#5f6e70;margin:7px 0 12px;line-height:1.5;">Samma recept, liten ändring. Maskinord tvättas bort ur namnet automatiskt. Varianten visas som "ej verifierad" tills du ✅-verifierar den.</p>' +
      '<label style="font-size:.78rem;font-weight:700;">Variantens namn</label>' +
      '<input id="mk-var-namn" type="text" placeholder="T.ex. Grönsaksfrallor" style="width:100%;box-sizing:border-box;border:1.5px solid #e0d9cd;border-radius:10px;padding:10px;font-size:16px;margin:4px 0 12px;font-family:inherit;">' +
      '<label style="font-size:.78rem;font-weight:700;">Vad ändras?</label>' +
      '<textarea id="mk-var-besk" rows="3" placeholder="T.ex. Knåda in morot och lök i degen efter degprogrammet, precis före gräddningen." style="width:100%;box-sizing:border-box;border:1.5px solid #e0d9cd;border-radius:10px;padding:10px;font-size:16px;margin:4px 0 12px;font-family:inherit;resize:vertical;"></textarea>' +
      '<label style="font-size:.78rem;font-weight:700;">Extraingredienser (en per rad, valfritt)</label>' +
      '<textarea id="mk-var-ing" rows="3" placeholder="1 dl riven morot&#10;1 st liten gul lök, finhackad" style="width:100%;box-sizing:border-box;border:1.5px solid #e0d9cd;border-radius:10px;padding:10px;font-size:16px;margin:4px 0 12px;font-family:inherit;resize:vertical;"></textarea>' +
      '<label style="font-size:.78rem;font-weight:700;">Bild (URL, valfritt – t.ex. ur galleriet)</label>' +
      '<input id="mk-var-bild" type="url" placeholder="https://… eller images/galleri/…" style="width:100%;box-sizing:border-box;border:1.5px solid #e0d9cd;border-radius:10px;padding:10px;font-size:16px;margin:4px 0 14px;font-family:inherit;">' +
      '<div id="mk-var-status" style="font-size:.8rem;min-height:18px;margin-bottom:8px;"></div>' +
      '<div style="display:flex;gap:8px;justify-content:flex-end;">' +
      '<button id="mk-var-avbryt" style="background:#eee;border:none;border-radius:10px;padding:10px 16px;font-weight:700;cursor:pointer;font-family:inherit;">Avbryt</button>' +
      '<button id="mk-var-spara" style="background:#8e44ad;color:#fff;border:none;border-radius:10px;padding:10px 16px;font-weight:700;cursor:pointer;font-family:inherit;">💾 Spara varianten</button></div></div>';
    document.body.appendChild(bg);
    bg.querySelector('#mk-var-avbryt').onclick = function () { bg.remove(); };
    bg.addEventListener('mousedown', function (e) { if (e.target === bg) bg.remove(); });
    bg.querySelector('#mk-var-spara').onclick = async function () {
      var st = bg.querySelector('#mk-var-status');
      var namn = tvattaNamn(bg.querySelector('#mk-var-namn').value);
      var besk = bg.querySelector('#mk-var-besk').value.trim();
      var ing = bg.querySelector('#mk-var-ing').value.split('\n').map(function (r) { return r.trim(); }).filter(Boolean);
      var bild = bg.querySelector('#mk-var-bild').value.trim();
      if (!namn || !besk) { st.innerHTML = '<span style="color:#c0392b;">Både namn och ändring behövs.</span>'; return; }
      if (!window.__MK_SPARA || !window.__MK_SPARA.save) { st.innerHTML = '<span style="color:#c0392b;">Sparfunktionen laddas fortfarande – prova igen.</span>'; return; }
      st.textContent = '⏳ Sparar…';
      var d = await lasData();
      if (!d.varianter) d.varianter = {};
      if (!d.varianter[NYCKEL]) d.varianter[NYCKEL] = [];
      d.varianter[NYCKEL].push({ namn: namn, beskrivning: besk, ingredienser: ing, bild: bild, verifierad: false, datum: new Date().toISOString().slice(0, 10) });
      var res = await window.__MK_SPARA.save(JSONFIL, JSON.stringify(d, null, 2),
        '🧬 Ny variant: ' + namn + ' (' + NYCKEL + ')');
      if (res && res.ok) {
        st.innerHTML = '<span style="color:#27ae60;">✅ Sparad! Syns live inom ~2 min.</span>';
        dataCache = d;
        rita(d.varianter[NYCKEL]);
        setTimeout(function () { bg.remove(); }, 1400);
      } else {
        st.innerHTML = '<span style="color:#c0392b;">⚠️ ' + esc((res && res.error) || 'Kunde inte spara') + '</span>';
      }
    };
  }

  async function start() {
    dataCache = await lasData();
    rita((dataCache.varianter && dataCache.varianter[NYCKEL]) || []);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(start, 250); });
  else setTimeout(start, 250);
})();
