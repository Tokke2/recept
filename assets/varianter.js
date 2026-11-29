/* ============================================================
   🧬 varianter.js – SPEC 293 (ägarorder 2026-11-29)
   I stället för att lägga upp samma recept flera gånger kan
   ägaren skapa VARIANTER av ett recept, t.ex. "Grönsaksfrallor –
   knåda in riven morot och lök före gräddningen".

   · Visas för ALLA besökare som egen ruta under instruktionerna
     (bara om receptet har varianter – annars inget alls).
   · "➕ Ny variant" syns ENDAST i upplåst ägarläge (samma
     30-minuterslås som ✏️-redigeringen) och sparandet är dessutom
     PIN-låst via __MK_SPARA.save.
   · Variantnamn hålls RENA från maskinnamn (ägarregeln "ej maskin
     i titelnamnet") – maskinord tvättas bort automatiskt.
   · Data: json/varianter.json  { varianter: { "recept/kat/fil.html":
     [ { namn, beskrivning, datum } ] } }
   ============================================================ */
(function () {
  'use strict';
  if (!document.querySelector('meta[name="recept:namn"]')) return;

  var m = location.pathname.match(/(recept\/[^\/]+\/[^\/]+\.html)$/);
  if (!m) return;
  var NYCKEL = m[1];
  var JSONFIL = 'json/varianter.json';
  var ROT = '../../';
  var MASKINORD = /\s*[–—-]?\s*\b(bakmaskin(en)?|airfryer(n)?|glassmaskin(en)?|matberedare(n)?|blender(n)?|mixer(n)?|maskin(en)?)\b\s*/gi;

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
  async function lasData() {
    try {
      var r = await fetch(ROT + JSONFIL + '?x=' + Date.now(), { cache: 'no-store' });
      if (r.ok) { var d = await r.json(); if (d && typeof d === 'object') return d; }
    } catch (e) {}
    return { varianter: {} };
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

  function rita(lista) {
    var agare = arUpplast();
    if (!lista.length && !agare) {
      var fanns = document.getElementById('mk-varianter');
      if (fanns) fanns.remove();
      return;   /* inga varianter + ej ägarläge → ingenting alls */
    }
    var el = ruta();
    if (!el) return;
    var h = '<b style="font-size:1.02rem;">🧬 Varianter av receptet</b>';
    if (lista.length) {
      h += '<div style="margin-top:9px;display:flex;flex-direction:column;gap:9px;">' + lista.map(function (v) {
        return '<div style="border-left:3px solid #8e44ad;padding:2px 0 2px 11px;">' +
          '<b>' + esc(v.namn) + '</b>' +
          (v.datum ? ' <span style="font-size:.74rem;color:var(--muted,#5f6e70);">(' + esc(v.datum) + ')</span>' : '') +
          '<div style="font-size:.88rem;line-height:1.5;color:var(--muted,#5f6e70);">' + esc(v.beskrivning) + '</div></div>';
      }).join('') + '</div>';
    } else {
      h += '<div style="font-size:.85rem;color:var(--muted,#5f6e70);margin-top:6px;">Inga varianter ännu.</div>';
    }
    if (agare) {
      h += '<button id="mk-var-ny" class="no-print" style="margin-top:11px;background:#8e44ad;color:#fff;border:none;' +
        'border-radius:10px;padding:9px 16px;font-weight:700;font-size:.85rem;cursor:pointer;font-family:inherit;">' +
        '➕ Ny variant (ägare)</button>';
    }
    el.innerHTML = h;
    var b = document.getElementById('mk-var-ny');
    if (b) b.onclick = dialog;
  }

  function dialog() {
    var gammal = document.getElementById('mk-var-bg');
    if (gammal) gammal.remove();
    var bg = document.createElement('div');
    bg.id = 'mk-var-bg';
    bg.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:320;display:flex;' +
      'align-items:center;justify-content:center;padding:16px;';
    bg.innerHTML = '<div style="background:#fff;border-radius:18px;padding:22px;max-width:430px;width:100%;' +
      'font-family:Segoe UI,system-ui,sans-serif;color:#2c3e50;">' +
      '<b style="font-size:1.05rem;">🧬 Ny variant</b>' +
      '<p style="font-size:.8rem;color:#5f6e70;margin:7px 0 12px;line-height:1.5;">Samma recept, liten ändring – i stället för ett helt nytt recept. Maskinord tvättas bort ur namnet automatiskt (maskinerna står redan överst på sidan).</p>' +
      '<label style="font-size:.78rem;font-weight:700;">Variantens namn</label>' +
      '<input id="mk-var-namn" type="text" placeholder="T.ex. Grönsaksfrallor" style="width:100%;box-sizing:border-box;border:1.5px solid #e0d9cd;border-radius:10px;padding:10px;font-size:16px;margin:4px 0 12px;font-family:inherit;">' +
      '<label style="font-size:.78rem;font-weight:700;">Vad ändras?</label>' +
      '<textarea id="mk-var-besk" rows="3" placeholder="T.ex. Knåda in 1 dl riven morot och en finhackad liten gul lök i degen efter degprogrammet, precis före gräddningen." style="width:100%;box-sizing:border-box;border:1.5px solid #e0d9cd;border-radius:10px;padding:10px;font-size:16px;margin:4px 0 14px;font-family:inherit;resize:vertical;"></textarea>' +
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
      if (!namn || !besk) { st.innerHTML = '<span style="color:#c0392b;">Både namn och ändring behövs.</span>'; return; }
      if (!window.__MK_SPARA || !window.__MK_SPARA.save) { st.innerHTML = '<span style="color:#c0392b;">Sparfunktionen laddas fortfarande – prova igen.</span>'; return; }
      st.textContent = '⏳ Sparar…';
      var d = await lasData();
      if (!d.varianter) d.varianter = {};
      if (!d.varianter[NYCKEL]) d.varianter[NYCKEL] = [];
      d.varianter[NYCKEL].push({ namn: namn, beskrivning: besk, datum: new Date().toISOString().slice(0, 10) });
      var res = await window.__MK_SPARA.save(JSONFIL, JSON.stringify(d, null, 2),
        '🧬 Ny variant: ' + namn + ' (' + NYCKEL + ')');
      if (res && res.ok) {
        st.innerHTML = '<span style="color:#27ae60;">✅ Sparad! Syns live inom ~2 min.</span>';
        rita(d.varianter[NYCKEL]);
        setTimeout(function () { bg.remove(); }, 1400);
      } else {
        st.innerHTML = '<span style="color:#c0392b;">⚠️ ' + esc((res && res.error) || 'Kunde inte spara') + '</span>';
      }
    };
  }

  async function start() {
    var d = await lasData();
    rita((d.varianter && d.varianter[NYCKEL]) || []);
    /* ritas om när ägaren låser upp redigeringsläget */
    window.addEventListener('storage', function () { lasData().then(function (d2) { rita((d2.varianter && d2.varianter[NYCKEL]) || []); }); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(start, 250); });
  else setTimeout(start, 250);
})();
