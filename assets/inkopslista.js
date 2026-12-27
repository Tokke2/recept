/* PLATS: /assets/inkopslista.js  (laddas av site.js på RECEPTSIDOR)
   ============================================================
   🛒 INKÖPSLISTAN (SPEC-punkt 191, förslag 955 – användarens
   beställning): utskrift med ENDAST ingredienstabellen + kryss-
   rutor i A5-format – att ta med till butiken.
   · Knappen läggs i #mk-rnav med appendChild (174-regeln:
     ALDRIG positionera mot syskon – Mer-trayen äger ordningen).
   · Läser tabellen FÄRSKT vid klick → skalade mängder (×½/×2,
     skivläge) följer med exakt som de visas.
   · Samma UI-städning som kockläget (SPEC 226): matchnings-
     rullistor, radknappar och verktyg följer ALDRIG med.
   · Ingenting sparas i filen – ren utskriftsvy i eget fönster.
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_INKOP_LOADED) return;
  window.__MK_INKOP_LOADED = true;

  var isRecipePage = (window.__MK_IS_RECIPE !== undefined ? window.__MK_IS_RECIPE : !!document.querySelector('meta[name="recept:namn"]'));
  if (!isRecipePage) return;

  var SKRAP = 'select, button, .mk-saknas, .mk-prodlank, .drop, .mk-rowbtn, .mk-bytsmak, .mk-smakval, .mk-kallval, .mk-gruppval, .mk-ingsub, .no-print';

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
  function cellText(td) {
    var c = td.cloneNode(true);
    c.querySelectorAll(SKRAP).forEach(function (x) { x.remove(); });
    return c.textContent.replace(/[✕✖]/g, ' ').replace(/\s+/g, ' ').trim();
  }

  function skrivUt() {
    var tbl = ingTable();
    if (!tbl) return;
    var namn = (document.querySelector('meta[name="recept:namn"]') || {}).content || document.title;
    var rader = [];
    tbl.querySelectorAll('tr').forEach(function (tr) {
      if (tr.classList.contains('mk-del-rubrik')) return;   /* SPEC 336: delrubriker är inte varor */
      if (tr.classList.contains('total')) return;
      var tds = tr.querySelectorAll('td');
      if (tds.length < 2) return;
      var n = cellText(tds[0]), m = cellText(tds[1]);
      if (!n || /^total/i.test(n)) return;
      rader.push('<li><span class="ruta"></span><b>' + n.replace(/</g, '&lt;') + '</b><span class="m">' + m.replace(/</g, '&lt;') + '</span></li>');
    });
    if (!rader.length) return;
    var w = window.open('', '_blank');
    if (!w) { if (window.__MK_TOAST) window.__MK_TOAST('Tillåt popup-fönster för att skriva ut inköpslistan'); return; }
    w.document.write('<!DOCTYPE html><html lang="sv"><head><meta charset="UTF-8"><title>🛒 Inköpslista – ' + namn.replace(/</g, '&lt;') + '</title><style>' +
      '@page{size:A5;margin:12mm;}' +
      'body{font-family:-apple-system,"Segoe UI",Roboto,sans-serif;color:#222;font-size:11pt;max-width:420px;margin:0 auto;padding:12px;}' +
      'h1{font-size:13pt;margin:0 0 4px;}' +
      '.sub{font-size:8.5pt;color:#777;margin:0 0 10px;}' +
      'ul{list-style:none;padding:0;margin:0;}' +
      'li{display:flex;align-items:baseline;gap:8px;padding:6px 0;border-bottom:1px dotted #bbb;}' +
      '.ruta{flex:0 0 auto;width:13px;height:13px;border:1.5px solid #555;border-radius:3px;transform:translateY(2px);}' +
      'li b{flex:1;font-weight:600;}' +
      '.m{color:#444;white-space:nowrap;}' +
      'footer{margin-top:14px;font-size:8pt;color:#999;}' +
      '</style></head><body>' +
      '<h1>🛒 ' + namn.replace(/</g, '&lt;') + '</h1>' +
      '<p class="sub">Inköpslista · mängderna som de visas just nu (inkl. din skalning)</p>' +
      '<ul>' + rader.join('') + '</ul>' +
      '<footer>Mitt Maskinkök · tokke2.github.io/recept</footer>' +
      '</body></html>');
    w.document.close();
    w.focus();
    setTimeout(function () { try { w.print(); } catch (e) {} }, 350);
  }

  /* knappen in i verktygsraden när den finns (receptnav bygger async) */
  var forsok = 0;
  var iv = setInterval(function () {
    forsok++;
    var rnav = document.getElementById('mk-rnav');
    if (!rnav && forsok < 20) return;
    clearInterval(iv);
    if (!rnav || document.getElementById('rnInkop')) return;
    var b = document.createElement('button');
    b.id = 'rnInkop';
    b.type = 'button';
    b.innerHTML = '🛒<span>Inköp</span>';
    b.title = 'Skriv ut inköpslista (A5): endast ingredienserna + kryssrutor';
    b.onclick = skrivUt;
    rnav.appendChild(b);   /* 174-regeln: appendChild – trayen sorterar */
  }, 400);

  /* ============================================================
     🛒 SPEC 331 (ägarorder): klick på ingrediens i receptet →
     fråga: till butiksdiskarna ELLER lägg i inköpslistan.
     Lagrad lista i localStorage 'mk-inkop' (namn+datum+klar).
     ============================================================ */
  var ROT2 = window.__MK_ROT || '../';
  function lasInkop() {
    try { return JSON.parse(localStorage.getItem('mk-inkop')) || []; } catch (e) { return []; }
  }
  function sparaInkop(l) {
    try { localStorage.setItem('mk-inkop', JSON.stringify(l.slice(0, 200))); } catch (e) {}
  }
  /* 🛒 Publikt API (förslag 22, ägarorder 2026-12-27): kocklägets
     "Ställ fram allt"-steg lägger HELA råvarulistan – med DE SKALADE
     mängderna som visas just nu (×½/×2) – rakt i inköpslistan. */
  function laggTill(namn, mangd) {
    if (!namn) return false;
    var l = lasInkop();
    var gammal = null;
    for (var i = 0; i < l.length; i++) {
      if (!l[i].klar && String(l[i].n).toLowerCase() === String(namn).toLowerCase()) { gammal = l[i]; break; }
    }
    if (gammal) {
      if (mangd) gammal.m = mangd;      /* nyaste skalningen vinner */
      sparaInkop(l);
      uppdateraBadge();
      return false;                     /* fanns redan – inte "ny" */
    }
    l.unshift({ n: String(namn).slice(0, 60), m: mangd ? String(mangd).slice(0, 24) : '', d: new Date().toISOString().slice(0, 10), klar: false });
    sparaInkop(l);
    uppdateraBadge();
    return true;
  }
  window.__MK_INKOP = { laggTill: laggTill, visa: visaLista, skrivUt: skrivUt, las: lasInkop };
  function rentNamn(td) {
    /* bara själva varan: text före parentes/komma/tankstreck */
    return cellText(td).split(/[(,–—]| - /)[0].trim().slice(0, 60);
  }
  function stangDialog() {
    var d = document.getElementById('mk-ing-dlg');
    if (d) d.remove();
  }
  function visaLista() {
    stangDialog();
    var l = lasInkop();
    var bg = document.createElement('div');
    bg.id = 'mk-ing-dlg';
    bg.className = 'no-print';
    bg.style.cssText = 'position:fixed;inset:0;z-index:1000;background:rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;padding:18px;';
    var rader = l.length ? l.map(function (p, ix) {
      return '<label style="display:flex;align-items:center;gap:10px;padding:9px 4px;border-bottom:1px solid #eee;cursor:pointer;">' +
        '<input type="checkbox" data-ix="' + ix + '" ' + (p.klar ? 'checked' : '') + ' style="width:19px;height:19px;">' +
        '<span style="flex:1;font-size:.92rem;' + (p.klar ? 'text-decoration:line-through;opacity:.55;' : '') + '">' +
        String(p.n).replace(/</g, '&lt;') + '</span>' +
        (p.m ? '<span style="color:#8a7f6f;font-size:.82rem;white-space:nowrap;">' + String(p.m).replace(/</g, '&lt;') + '</span>' : '') +
        '<button type="button" data-bort="' + ix + '" title="Ta bort" style="border:none;background:none;color:#c0392b;font-size:1rem;cursor:pointer;">🗑️</button></label>';
    }).join('') : '<p style="color:#7f8c8d;font-size:.9rem;">Listan är tom. Tryck 🛒 vid en ingrediens för att lägga till.</p>';
    bg.innerHTML = '<div style="background:#fff;border-radius:18px;padding:22px;max-width:420px;width:100%;max-height:80vh;overflow:auto;">' +
      '<h3 style="margin:0 0 4px;font-size:1.05rem;color:#2c3e50;">📋 Inköpslistan (' + l.filter(function (p) { return !p.klar; }).length + ' kvar)</h3>' +
      '<p style="font-size:.76rem;color:#7f8c8d;margin:0 0 10px;">Sparas i din webbläsare – bocka av i butiken.</p>' +
      '<div id="mk-ink-rader">' + rader + '</div>' +
      '<div style="display:flex;gap:8px;margin-top:14px;flex-wrap:wrap;">' +
      (l.length ? '<button type="button" id="mk-ink-tom" style="border:1.5px solid #c0392b;background:#fff;color:#c0392b;border-radius:10px;padding:9px 16px;font-weight:700;cursor:pointer;font-family:inherit;">🗑️ Töm listan</button>' : '') +
      '<button type="button" id="mk-ink-stang" style="margin-left:auto;background:#2c3e50;color:#fff;border:none;border-radius:10px;padding:9px 20px;font-weight:700;cursor:pointer;font-family:inherit;">✕ Stäng</button></div></div>';
    bg.addEventListener('click', function (e) { if (e.target === bg) bg.remove(); });
    bg.querySelector('#mk-ink-stang').onclick = function () { bg.remove(); };
    var tomBtn = bg.querySelector('#mk-ink-tom');
    if (tomBtn) tomBtn.onclick = function () {
      if (confirm('Tömma hela inköpslistan?')) { sparaInkop([]); visaLista(); }
    };
    bg.querySelectorAll('[data-ix]').forEach(function (cb) {
      cb.addEventListener('change', function () {
        var l2 = lasInkop();
        if (l2[+cb.getAttribute('data-ix')]) { l2[+cb.getAttribute('data-ix')].klar = cb.checked; sparaInkop(l2); visaLista(); }
      });
    });
    bg.querySelectorAll('[data-bort]').forEach(function (kb) {
      kb.addEventListener('click', function (e) {
        e.preventDefault();
        var l2 = lasInkop();
        l2.splice(+kb.getAttribute('data-bort'), 1);
        sparaInkop(l2); visaLista();
      });
    });
    document.body.appendChild(bg);
  }
  function fragaIngrediens(namn) {
    stangDialog();
    var antal = lasInkop().filter(function (p) { return !p.klar; }).length;
    var bg = document.createElement('div');
    bg.id = 'mk-ing-dlg';
    bg.className = 'no-print';
    bg.style.cssText = 'position:fixed;inset:0;z-index:1000;background:rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;padding:18px;';
    bg.innerHTML = '<div style="background:#fff;border-radius:18px;padding:24px;max-width:360px;width:100%;text-align:center;">' +
      '<h3 style="margin:0 0 14px;font-size:1.02rem;color:#2c3e50;">🥫 ' + String(namn).replace(/</g, '&lt;') + '</h3>' +
      '<button type="button" id="mk-ing-butik" style="display:block;width:100%;background:#27ae60;color:#fff;border:none;border-radius:12px;padding:13px;font-weight:700;cursor:pointer;font-family:inherit;font-size:.92rem;margin-bottom:8px;">🏬 Till butiksdiskarna</button>' +
      '<button type="button" id="mk-ing-lagg" style="display:block;width:100%;background:#e67e22;color:#fff;border:none;border-radius:12px;padding:13px;font-weight:700;cursor:pointer;font-family:inherit;font-size:.92rem;margin-bottom:8px;">➕ Lägg i inköpslistan</button>' +
      '<button type="button" id="mk-ing-visa" style="display:block;width:100%;background:#fff;color:#2c3e50;border:1.5px solid #d5cbb8;border-radius:12px;padding:11px;font-weight:700;cursor:pointer;font-family:inherit;font-size:.86rem;margin-bottom:8px;">📋 Visa inköpslistan (' + antal + ')</button>' +
      '<button type="button" id="mk-ing-avbryt" style="background:none;border:none;color:#7f8c8d;cursor:pointer;font-family:inherit;font-size:.82rem;">Avbryt</button></div>';
    bg.addEventListener('click', function (e) { if (e.target === bg) bg.remove(); });
    bg.querySelector('#mk-ing-avbryt').onclick = function () { bg.remove(); };
    bg.querySelector('#mk-ing-butik').onclick = function () {
      location.href = ROT2 + 'ingredienser.html#ing=' + encodeURIComponent(namn);
    };
    bg.querySelector('#mk-ing-lagg').onclick = function () {
      var l = lasInkop();
      if (!l.some(function (p) { return p.n.toLowerCase() === namn.toLowerCase() && !p.klar; })) {
        l.unshift({ n: namn, d: new Date().toISOString().slice(0, 10), klar: false });
        sparaInkop(l);
      }
      bg.remove();
      if (window.__MK_TOAST) window.__MK_TOAST('🛒 ' + namn + ' ligger i inköpslistan');
      uppdateraBadge();
    };
    bg.querySelector('#mk-ing-visa').onclick = visaLista;
    document.body.appendChild(bg);
  }
  function uppdateraBadge() {
    var b = document.getElementById('rnInkop');
    if (!b) return;
    var n = lasInkop().filter(function (p) { return !p.klar; }).length;
    var tag = b.querySelector('.ink-bdg');
    if (n && !tag) {
      tag = document.createElement('em');
      tag.className = 'ink-bdg';
      tag.style.cssText = 'position:absolute;top:2px;right:6px;background:#e67e22;color:#fff;border-radius:999px;min-width:17px;height:17px;line-height:17px;font-size:.62rem;font-style:normal;font-weight:800;text-align:center;padding:0 3px;';
      b.style.position = 'relative';
      b.appendChild(tag);
    }
    if (tag) { tag.textContent = n; tag.style.display = n ? '' : 'none'; }
  }
  /* 🛒-knappar på ingrediensraderna (stör inte avbockningsklicket) */
  function byggIngKnappar() {
    var tbl = ingTable();
    if (!tbl) return;
    tbl.querySelectorAll('tr').forEach(function (tr) {
      if (tr.querySelector('th') || tr.classList.contains('tot') || tr.classList.contains('mk-del-rubrik') || tr.querySelector('.mk-ing-shop')) return;
      var td = tr.querySelector('td');
      if (!td) return;
      var namn = rentNamn(td);
      if (!namn || namn.length < 2) return;
      var k = document.createElement('button');
      k.type = 'button';
      k.className = 'mk-ing-shop no-print';
      k.textContent = '🛒';
      k.title = 'Köp ' + namn + ' – butiksdiskar eller inköpslista';
      k.setAttribute('aria-label', k.title);
      k.style.cssText = 'border:none;background:none;cursor:pointer;font-size:.95rem;padding:2px 4px;margin-left:6px;opacity:.6;vertical-align:middle;';
      k.addEventListener('click', function (e) {
        e.stopPropagation();
        e.preventDefault();
        fragaIngrediens(namn);
      });
      td.appendChild(k);
    });
    uppdateraBadge();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', byggIngKnappar);
  else setTimeout(byggIngKnappar, 300);
})();
