/* ============================================================
   PLATS: /assets/qrkort.js  (assets-mappen i repo-roten)
   ============================================================
   🔗 QR-KORT PER RECEPT – Mitt Maskinkök (ägarens val 2026-12-24,
   förslag 4: "skriv ut QR:n, skanna med mobilen → receptet öppnas
   direkt i kockläget vid maskinen")
   ============================================================
   Lägger ett kort före footern på VARJE receptsida:
     · QR-kod (api.qrserver.com – ingen extern lib behövs; samma
       tjänst som etikett.js redan använder) som länkar till
       receptets URL + ?kock=1
     · recept.js lyssnar på ?kock=1 → kockläget öppnas automatiskt
   Kortet är no-print (QR-kortet självt skriver du via skärmdump
   eller frysetiketterna/etikett.js som har egen QR). Filen röres
   inte; kortet byggs på skärmen och städas ur sparad HTML.
   Laddas av site.js på receptsidor.
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_QRKORT_LOADED) return;
  window.__MK_QRKORT_LOADED = true;

  var isRecipePage = (window.__MK_IS_RECIPE !== undefined ? window.__MK_IS_RECIPE : !!document.querySelector('meta[name="recept:namn"]'));
  if (!isRecipePage) return;

  function init() {
    if (document.getElementById('mk-qrkort')) return;
    var meta = document.querySelector('meta[name="recept:namn"]');
    var namn = meta ? meta.content : (document.title || 'Receptet');
    var mal = location.origin + location.pathname + '?kock=1';
    var img = 'https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=8&data=' + encodeURIComponent(mal);
    var kort = document.createElement('div');
    kort.id = 'mk-qrkort';
    kort.className = 'no-print';
    kort.style.cssText = 'background:#fff;border:1.5px solid #e0d9cd;border-radius:14px;padding:16px 18px;margin:16px 0;' +
      'display:flex;gap:14px;align-items:center;flex-wrap:wrap;font-family:inherit;';
    kort.innerHTML =
      '<img src="' + img + '" alt="QR-kod till receptet i kockläget" width="110" height="110" loading="lazy" ' +
      'style="border:1px solid #eee2d2;border-radius:10px;" onerror="this.parentNode.style.display=\'none\';">' +
      '<div style="flex:1;min-width:180px;">' +
        '<b style="font-size:.95rem;">🔗 Öppna i mobilen – vid maskinen</b>' +
        '<p style="font-size:.85rem;color:#5f6e70;margin:4px 0;">Fota QR-koden med telefonen: receptet öppnas direkt i <b>kockläget</b> ' +
        '(stora steg, timer, röststyrning) – perfekt när händerna är mjöliga.</p>' +
        '<span style="font-size:.72rem;color:#8aa0a3;">' + namn + '</span>' +
      '</div>';
    var footer = document.querySelector('footer');
    if (footer && footer.parentNode) footer.parentNode.insertBefore(kort, footer);
    else document.body.appendChild(kort);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
