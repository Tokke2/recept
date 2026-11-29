/* ============================================================
   🤖 maskinkrav.js – SPEC 292 (ägarorder 2026-11-29)
   1) ÖVERST på varje recept: chips med maskinerna som behövs
      (ur recept:maskiner-metan). Finns ingen meta → inget alls.
   2) UNDER "Gör så här": grön verifieringsruta med datum +
      maskiner – ENDAST om receptet är verifierat
      (recept:verifierad-metan). Annars visas ingenting.
   ============================================================ */
(function () {
  'use strict';
  if (!document.querySelector('meta[name="recept:namn"]')) return;

  function meta(n) {
    var m = document.querySelector('meta[name="' + n + '"]');
    return m ? (m.getAttribute('content') || '').trim() : '';
  }

  /* --- tolka recept:maskiner: "Roll: Maskin · program | Roll: ..." --- */
  function maskiner() {
    var raw = meta('recept:maskiner');
    if (!raw) return [];
    return raw.split('|').map(function (del) {
      del = del.trim();
      var roll = '', rest = del;
      var i = del.indexOf(':');
      if (i > 0 && i < 30) { roll = del.slice(0, i).trim(); rest = del.slice(i + 1).trim(); }
      var namn = rest.split('·')[0].trim();
      return namn ? { roll: roll, namn: namn } : null;
    }).filter(Boolean);
  }

  /* --- 1) chips överst (direkt under h1) --- */
  function chips() {
    if (document.getElementById('mk-maskinkrav')) return;
    var lista = maskiner();
    if (!lista.length) return;
    var h1 = document.querySelector('h1');
    if (!h1) return;
    var sedda = {}, delar = [];
    lista.forEach(function (m) {
      var nyckel = m.namn.toLowerCase();
      if (sedda[nyckel]) return;
      sedda[nyckel] = 1;
      delar.push('<span data-maskin="' + esc(m.namn) + '" style="display:inline-flex;align-items:center;gap:6px;background:var(--card,#fff);' +
        'border:1.5px solid var(--line,#e0d9cd);border-radius:999px;padding:6px 13px;font-size:.8rem;' +
        'font-weight:700;color:var(--dark,#2c3e50);">🤖 ' +
        (m.roll ? '<span style="color:var(--muted,#5f6e70);font-weight:600;">' + esc(m.roll) + ':</span> ' : '') +
        esc(m.namn) + '</span>');
    });
    var rad = document.createElement('div');
    rad.id = 'mk-maskinkrav';
    rad.className = 'no-print';
    rad.style.cssText = 'display:flex;flex-wrap:wrap;gap:7px;margin:10px 0 4px;font-family:Segoe UI,system-ui,sans-serif;';
    rad.innerHTML = '<span style="font-size:.78rem;font-weight:700;color:var(--muted,#5f6e70);' +
      'align-self:center;">Maskiner som behövs:</span>' + delar.join('');
    h1.insertAdjacentElement('afterend', rad);
    lankaChips(rad);
  }

  /* --- 1190: chipsen länkar till maskinens post i maskindatabasen --- */
  async function lankaChips(rad) {
    try {
      var ROT = '../../';
      var idx = await (await fetch(ROT + 'json/maskiner-index.json', { cache: 'no-store' })).json();
      var park = [];
      await Promise.all(idx.map(async function (f) {
        try { park.push(await (await fetch(ROT + 'json/maskiner/' + f)).json()); } catch (e) {}
      }));
      rad.querySelectorAll('span[data-maskin]').forEach(function (chip) {
        var namn = (chip.getAttribute('data-maskin') || '').toLowerCase();
        var hit = null;
        for (var i = 0; i < park.length; i++) {
          var mdl = (park[i].modellnamn || '').toLowerCase();
          var fullt = (park[i].namn || '').toLowerCase();
          if ((mdl && mdl.length >= 4 && namn.indexOf(mdl) !== -1) ||
              (fullt && (namn.indexOf(fullt) !== -1 || fullt.indexOf(namn) !== -1))) { hit = park[i]; break; }
        }
        if (!hit || !hit.id) return;
        var a = document.createElement('a');
        a.href = ROT + 'maskindatabas.html#' + hit.id;
        a.title = 'Öppna i maskindatabasen (program & tider)';
        a.style.cssText = 'text-decoration:none;color:inherit;';
        chip.parentNode.insertBefore(a, chip);
        a.appendChild(chip);
        chip.style.cursor = 'pointer';
        chip.insertAdjacentHTML('beforeend', ' <span style="font-size:.7rem;color:var(--muted,#5f6e70);">↗</span>');
      });
    } catch (e) {}
  }

  /* --- 2) verifieringsrutan under instruktionerna --- */
  function verifRuta() {
    if (document.getElementById('mk-verif-ruta')) return;
    var datum = meta('recept:verifierad');
    if (!datum) return;   /* ej verifierat → INGET visas */
    var ankare = instruktionsSektion();
    if (!ankare) return;
    var namn = maskiner().map(function (m) { return m.namn; })
      .filter(function (n, i, a) { return a.indexOf(n) === i; });
    var ruta = document.createElement('div');
    ruta.id = 'mk-verif-ruta';
    ruta.style.cssText = 'margin:14px 0;background:rgba(39,174,96,.1);border:1.5px solid #27ae60;' +
      'border-radius:14px;padding:13px 16px;font-family:Segoe UI,system-ui,sans-serif;font-size:.9rem;' +
      'line-height:1.55;color:var(--dark,#2c3e50);';
    ruta.innerHTML = '<b style="color:#27ae60;">✅ Verifierat i köket</b> – receptet testades på riktigt ' +
      esc(datum) + (namn.length ? ' med <b>' + namn.map(esc).join('</b> och <b>') + '</b>' : '') +
      ', med tiderna och programmen som står i instruktionerna.';
    ankare.insertAdjacentElement('afterend', ruta);
  }

  function instruktionsSektion() {
    var h2s = document.querySelectorAll('h2');
    for (var i = 0; i < h2s.length; i++) {
      if (/gör så här|instruktioner/i.test(h2s[i].textContent)) {
        return h2s[i].closest('section') || h2s[i].parentElement;
      }
    }
    return null;
  }
  window.__MK_INSTR_SEKTION = instruktionsSektion;   /* delas med varianter.js */

  function esc(t) {
    return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function start() { chips(); verifRuta(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
