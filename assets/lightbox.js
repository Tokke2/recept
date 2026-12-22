/* ============================================================
   PLATS: /assets/lightbox.js
   🔍 LIGHTBOX (SPEC 276) – delad av nyheter.html och galleri.html.
   window.__MK_LIGHTBOX.open(lista, index)
     lista = [{ src:'...', text:'bildtext' }, ...]
   · Pilknappar + piltangenter + svep · Esc/klick utanför stänger
   · Bildtext under bilden · Ingen extern kod, inga beroenden.
   · 📈 PER-BILD-RÄKNARE (ägarens order 2026-12-20 "roboten för
     bilder ska bli bättre + unika på panelen"): varje öppnad bild
     pingar bild-<slug> (1 per session) + unik-bild-<slug> (1 per
     besökare & dag, localStorage-vakt). Endast live-sajten.
     Adminpanelen bygger SAMMA slug ur galleri.json.
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_LIGHTBOX) return;

  var lista = [], idx = 0, overlay = null, startX = null;

  function bygg() {
    overlay = document.createElement('div');
    overlay.id = 'mk-lightbox';
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-label', 'Bildvisare');
    overlay.style.cssText = 'position:fixed;inset:0;z-index:500;background:rgba(10,14,18,.93);' +
      'display:flex;flex-direction:column;align-items:center;justify-content:center;padding:14px;' +
      'font-family:Segoe UI,system-ui,sans-serif;';
    overlay.innerHTML =
      '<button id="mk-lb-x" aria-label="Stäng" style="position:absolute;top:10px;right:12px;background:none;' +
        'border:none;color:#fff;font-size:2rem;cursor:pointer;line-height:1;padding:6px;">✕</button>' +
      '<button id="mk-lb-prev" aria-label="Föregående bild" style="position:absolute;left:4px;top:50%;' +
        'transform:translateY(-50%);background:rgba(255,255,255,.1);border:none;color:#fff;font-size:1.6rem;' +
        'cursor:pointer;border-radius:12px;padding:14px 10px;">‹</button>' +
      '<button id="mk-lb-next" aria-label="Nästa bild" style="position:absolute;right:4px;top:50%;' +
        'transform:translateY(-50%);background:rgba(255,255,255,.1);border:none;color:#fff;font-size:1.6rem;' +
        'cursor:pointer;border-radius:12px;padding:14px 10px;">›</button>' +
      '<img id="mk-lb-img" alt="" style="max-width:94vw;max-height:80vh;border-radius:10px;' +
        'box-shadow:0 10px 40px rgba(0,0,0,.6);object-fit:contain;">' +
      '<div id="mk-lb-txt" style="color:#e8e2d6;font-size:.9rem;margin-top:12px;text-align:center;' +
        'max-width:640px;"></div>' +
      '<a id="mk-lb-lank" href="#" style="display:none;color:#f1c40f;font-size:.88rem;font-weight:700;' +
        'margin-top:8px;text-decoration:underline;">📖 Öppna receptet</a>' +
      '<div id="mk-lb-nr" style="color:#9aa7ab;font-size:.75rem;margin-top:4px;"></div>';
    document.body.appendChild(overlay);

    overlay.addEventListener('click', function (e) {
      if (e.target === overlay) stang();
    });
    overlay.querySelector('#mk-lb-x').onclick = stang;
    overlay.querySelector('#mk-lb-prev').onclick = function () { byt(-1); };
    overlay.querySelector('#mk-lb-next').onclick = function () { byt(1); };
    /* 📱 svep */
    overlay.addEventListener('touchstart', function (e) {
      startX = e.touches && e.touches[0] ? e.touches[0].clientX : null;
    }, { passive: true });
    overlay.addEventListener('touchend', function (e) {
      if (startX === null) return;
      var dx = (e.changedTouches && e.changedTouches[0] ? e.changedTouches[0].clientX : startX) - startX;
      if (Math.abs(dx) > 40) byt(dx < 0 ? 1 : -1);
      startX = null;
    }, { passive: true });
  }

  function tangent(e) {
    if (!overlay) return;
    if (e.key === 'Escape') stang();
    else if (e.key === 'ArrowLeft') byt(-1);
    else if (e.key === 'ArrowRight') byt(1);
  }

  var senastPingad = null;
  function pingBild(b) {
    try {
      if (location.hostname !== 'tokke2.github.io') return;   /* räkna aldrig test/preview */
      var slugFn = window.__MK_BESOK_SLUG;
      if (!slugFn || !b || !b.src || b.src === senastPingad) return;
      senastPingad = b.src;
      var namn = String(b.src).split('/').pop().replace(/\.[a-z0-9]+$/i, '');
      if (!namn) return;
      var slug = slugFn('bild-' + namn);
      var API = 'https://abacus.jasoncameron.dev/hit/mitt-maskinkok-tokke2/';
      try {   /* visning: 1 per session & bild */
        var vk = 'mk-lbhit:' + slug;
        if (!sessionStorage.getItem(vk)) {
          sessionStorage.setItem(vk, '1');
          try { fetch(API + slug); } catch (e) {}
        }
      } catch (e) {}
      try {   /* unika: 1 per besökare & dag */
        var dag = new Date().toISOString().slice(0, 10);
        var uk = 'mk-unik:' + slug;
        if (localStorage.getItem(uk) !== dag) {
          localStorage.setItem(uk, dag);
          try { fetch(API + 'unik-' + slug); } catch (e2) {}
        }
      } catch (e) {}
    } catch (e) {}
  }

  function visa() {
    var b = lista[idx] || {};
    pingBild(b);
    overlay.querySelector('#mk-lb-img').src = b.src || '';
    overlay.querySelector('#mk-lb-img').alt = b.text || 'Bild ' + (idx + 1);
    overlay.querySelector('#mk-lb-txt').textContent = b.text || '';
    overlay.querySelector('#mk-lb-nr').textContent = lista.length > 1 ? (idx + 1) + ' / ' + lista.length : '';
    var lank = overlay.querySelector('#mk-lb-lank');   /* 🔗 SPEC 280: bild ↔ recept */
    if (b.href) { lank.href = b.href; lank.style.display = 'inline-block'; }
    else { lank.style.display = 'none'; }
    var flera = lista.length > 1;
    overlay.querySelector('#mk-lb-prev').style.display = flera ? '' : 'none';
    overlay.querySelector('#mk-lb-next').style.display = flera ? '' : 'none';
  }

  function byt(riktning) {
    idx = (idx + riktning + lista.length) % lista.length;
    visa();
  }

  function open(nyLista, startIdx) {
    lista = (nyLista || []).filter(function (b) { return b && b.src; });
    if (!lista.length) return;
    idx = Math.min(Math.max(startIdx || 0, 0), lista.length - 1);
    if (!overlay) bygg();
    overlay.style.display = 'flex';
    document.addEventListener('keydown', tangent);
    document.body.style.overflow = 'hidden';
    visa();
  }

  function stang() {
    if (overlay) overlay.style.display = 'none';
    document.removeEventListener('keydown', tangent);
    document.body.style.overflow = '';
  }

  window.__MK_LIGHTBOX = { open: open, stang: stang };
})();
