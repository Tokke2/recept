/* ============================================================
   ⚙️ SYN & LÄSBARHET (SPEC 342+343, förslag 1229+1237)
   · Liten ⚙️-knapp: i verktygsraden (#mk-rnav) på receptsidor,
     annars rund flytande knapp nere till vänster OVANFÖR
     temaknappen (inget döljs, inget överlappas – 338-regeln).
   · Panelen erbjuder:
       🔤 Textstorlek A / A+ / A++  → befintliga motorn
          __MK_TEXTSKALA (mk-textskala 0/1/2, 100/112/125 %)
       🔦 Hög kontrast på/av        → html.mk-hc (mk-kontrast)
          CSS-reglerna bor i design.css; appliceras tidigt i
          site.js så sidan aldrig blinkar.
   · Allt sparas per besökare i localStorage (vitlistat i
     stadare.js). Utskrift/etiketter påverkas ALDRIG (design.css
     print-block nollställer både mk-hc och textskalan).
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_SYN_LOADED) return;
  window.__MK_SYN_LOADED = true;

  var H = document.documentElement;

  function lasText() {
    try { var n = parseInt(localStorage.getItem('mk-textskala'), 10); return (n >= 0 && n <= 2) ? n : 0; }
    catch (e) { return 0; }
  }
  function sattText(n) {
    try { localStorage.setItem('mk-textskala', String(n)); } catch (e) {}
    H.style.fontSize = ['', '112%', '125%'][n] || '';
  }
  function hcPa() {
    try { return localStorage.getItem('mk-kontrast') === '1'; } catch (e) { return false; }
  }
  function sattHc(pa) {
    try { pa ? localStorage.setItem('mk-kontrast', '1') : localStorage.removeItem('mk-kontrast'); } catch (e) {}
    H.classList.toggle('mk-hc', !!pa);
  }

  /* säkerhetsnät: om site.js tidiga block missats – applicera nu */
  if (hcPa()) H.classList.add('mk-hc');

  /* ---------------- panelen ---------------- */
  var panel = null;

  function stang() { if (panel) { panel.remove(); panel = null; } }

  function rita() {
    var tn = lasText(), hc = hcPa();
    var abtn = function (n, txt) {
      var aktiv = tn === n;
      return '<button type="button" data-syn-text="' + n + '" style="flex:1;padding:9px 6px;border-radius:10px;cursor:pointer;' +
        'font-family:inherit;font-weight:800;font-size:' + (0.85 + n * 0.14) + 'rem;' +
        'border:2px solid ' + (aktiv ? '#e67e22' : '#b8b0a3') + ';' +
        'background:' + (aktiv ? '#e67e22' : 'var(--card,#fff)') + ';' +
        'color:' + (aktiv ? '#fff' : 'var(--dark,#2c3e50)') + ';">' + txt + '</button>';
    };
    panel.innerHTML =
      '<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px;">' +
        '<b style="font-size:.95rem;">⚙️ Syn &amp; läsbarhet</b>' +
        '<button type="button" data-syn-stang aria-label="Stäng" style="border:none;background:none;cursor:pointer;font-size:1rem;color:var(--muted,#7f8c8d);">✕</button>' +
      '</div>' +
      '<div style="font-size:.8rem;font-weight:700;color:var(--muted,#7f8c8d);margin-bottom:5px;">🔤 Textstorlek</div>' +
      '<div style="display:flex;gap:8px;margin-bottom:12px;">' + abtn(0, 'A') + abtn(1, 'A+') + abtn(2, 'A++') + '</div>' +
      '<button type="button" data-syn-hc style="width:100%;padding:10px;border-radius:10px;cursor:pointer;font-family:inherit;font-weight:800;' +
        'border:2px solid ' + (hc ? '#e67e22' : '#b8b0a3') + ';' +
        'background:' + (hc ? '#e67e22' : 'var(--card,#fff)') + ';color:' + (hc ? '#fff' : 'var(--dark,#2c3e50)') + ';">' +
        '🔦 Hög kontrast: ' + (hc ? 'PÅ' : 'AV') + '</button>';
  }

  function oppna() {
    if (panel) { stang(); return; }
    panel = document.createElement('div');
    panel.id = 'mk-syn-panel';
    panel.className = 'no-print';
    panel.style.cssText = 'position:fixed;left:14px;bottom:130px;z-index:140;width:230px;max-width:calc(100vw - 28px);' +
      'background:var(--card,#fff);color:var(--dark,#2c3e50);border:2px solid #b8b0a3;border-radius:14px;' +
      'padding:14px 16px;box-shadow:0 8px 26px rgba(0,0,0,.3);font-family:inherit;';
    rita();
    panel.addEventListener('click', function (ev) {
      var t = ev.target.closest('button');
      if (!t) return;
      if (t.hasAttribute('data-syn-stang')) { stang(); return; }
      if (t.hasAttribute('data-syn-text')) { sattText(parseInt(t.getAttribute('data-syn-text'), 10)); rita(); return; }
      if (t.hasAttribute('data-syn-hc')) { sattHc(!hcPa()); rita(); }
    });
    document.body.appendChild(panel);
  }

  /* ---------------- knappen ---------------- */
  function nyKnapp() {
    var b = document.createElement('button');
    b.id = 'mk-syn-knapp';
    b.className = 'no-print';
    b.type = 'button';
    b.title = 'Syn & läsbarhet: textstorlek och hög kontrast';
    b.setAttribute('aria-label', 'Syn och läsbarhet');
    b.textContent = '⚙️';
    b.onclick = oppna;
    return b;
  }

  var arRecept = !!document.querySelector('meta[name="recept:namn"]');

  function hakaRnav(forsok) {
    var rnav = document.getElementById('mk-rnav');
    if (!rnav && forsok < 20) { setTimeout(function () { hakaRnav(forsok + 1); }, 400); return; }
    if (!rnav || document.getElementById('mk-syn-knapp')) return;
    var b = nyKnapp();
    b.style.cssText = 'background:var(--card,#fff);border:1.5px solid #e0d9cd;border-radius:11px;padding:9px 13px;' +
      'font-size:.95rem;cursor:pointer;font-family:inherit;color:var(--dark,#2c3e50);';
    rnav.appendChild(b);
  }

  function flytande() {
    if (document.getElementById('mk-syn-knapp')) return;
    var b = nyKnapp();
    b.style.cssText = 'position:fixed;bottom:74px;left:14px;z-index:115;width:46px;height:46px;' +
      'border-radius:50%;border:1.5px solid #e0d9cd;background:var(--card,#fff);font-size:1.15rem;cursor:pointer;' +
      'box-shadow:0 4px 14px rgba(0,0,0,.18);display:flex;align-items:center;justify-content:center;padding:0;';
    document.body.appendChild(b);
  }

  function start() {
    if (arRecept) hakaRnav(0);
    else if (!/koksskarm\.html$/i.test(location.pathname)) flytande();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
