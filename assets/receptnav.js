/* ============================================================
   PLATS: /assets/receptnav.js  (assets-mappen i repo-roten)
   ============================================================
   FOKUSERAD RECEPTVY – Mitt Maskinkök
   ============================================================
   Laddas automatiskt av site.js på RECEPTSIDOR.

   SPEC: När man klickat in på ett recept ska det ENDAST finnas:
     ← Föregående recept   → Nästa recept
     🖨️ Skriv ut   📤 Dela   🏠 Startsida   👨‍🍳 Kockläge

   Allt annat flytande döljs (FAB-menyn, Till toppen, språkpillret)
   → 100% fokus på receptet. En elegant verktygsrad längst ner
   samlar exakt dessa sex funktioner.

   ✔ Pilarna bläddrar mellan recepten (A–Ö, samma ordning som
     receptsamlingen) – listan hämtas en gång och cachas per session
   ✔ Piltangenter ← → bläddrar också (när kockläget är stängt)
   ✔ Kockläge = stor mittknapp (viktigast vid spisen)
   ✔ Döljs vid utskrift
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_RECEPTNAV_LOADED) return;
  window.__MK_RECEPTNAV_LOADED = true;

  var isRecipePage = (window.__MK_IS_RECIPE !== undefined ? window.__MK_IS_RECIPE : !!document.querySelector('meta[name="recept:namn"]'));
  if (!isRecipePage) return;

  /* ============================================================
     1) DÖLJ allt annat flytande – endast verktygsraden kvar
     ============================================================ */
  var css = document.createElement('style');
  css.id = 'mk-rnav-style';
  css.textContent =
    /* Dölj FAB, Till toppen, språkpiller på receptsidor */
    '#mk-fab{display:none!important;}' +
    /* 🌍 SPEC 338 (ägarorder): språkpillret göms INTE längre – det ligger
       numera i flödet under menyn (sprak.js) och täcker inget */
    /* ⬆️ SPEC 328 (ägarorder): topp-pilen VISAS på receptsidor – ovanför verktygsraden */
    '#mk-top{bottom:108px!important;right:14px!important;}' +
    /* Luft i botten så raden inte täcker innehållet */
    'body{padding-bottom:86px!important;}' +
    /* 📲 APP-LÄGET (ägarens skärmdump 2026-12-26: "dockan äger botten i
       app-läget; mk-rnav-verktygsraden är kvar längst upp"): verktygsraden
       flyttas HÖGST UPP när appdockan ligger i botten – förr låg BÅDA på
       bottom:0 och dockan (z120) skuggade hela verktygsraden (z115). */
    'body.mk-has-bottomnav #mk-rnav{top:0;bottom:auto;padding:6px 10px;' +
      'border-radius:0 0 14px 14px;box-shadow:0 4px 18px rgba(0,0,0,.25);}' +
    'body.mk-has-bottomnav{padding-top:62px!important;}' +
    /* 📱 ENDAST upp/ner-scroll på receptsidor: ingen sidledsscroll/
       gummiband i x-led (pan-y = vertikal panorering + nyp-zoom OK).
       Receptbyte sker ENDAST via klick på sidopilarna/bottenraden. */
    'html,body{overflow-x:clip!important;touch-action:pan-y pinch-zoom;overscroll-behavior-x:none;}' +
    /* 🛡️ SIDLEDSLÅSET (punkt 224): hidden → clip! På iOS går en
       hidden-yta FORTFARANDE att panorera/gummibanda i x-led –
       clip förbjuder scroll helt (172-lärdomen, nu även här).
       hidden!important körde dessutom över site.js-clippet. */

    /* ---------- Verktygsraden ---------- */
    '#mk-rnav{position:fixed;bottom:0;left:0;right:0;z-index:115;' +
      'background:rgba(44,62,80,.97);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);' +
      'display:flex;align-items:stretch;justify-content:center;gap:2px;' +
      'padding:8px 10px calc(8px + env(safe-area-inset-bottom,0px));' +
      'box-shadow:0 -6px 24px rgba(0,0,0,.3);font-family:Segoe UI,system-ui,sans-serif;}' +

    '#mk-rnav .rb{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;' +
      'background:none;border:none;color:#fff;cursor:pointer;text-decoration:none;' +
      'border-radius:12px;padding:7px 13px;min-width:56px;font-family:inherit;transition:background .14s,transform .1s;}' +
    '#mk-rnav .rb:hover{background:rgba(255,255,255,.12);}' +
    '#mk-rnav .rb:active{transform:scale(.94);}' +
    '#mk-rnav .rb .ic{font-size:1.35rem;line-height:1;}' +
    '#mk-rnav .rb .lb{font-size:.62rem;font-weight:700;opacity:.75;letter-spacing:.02em;white-space:nowrap;}' +
    '#mk-rnav .rb.off{opacity:.28;pointer-events:none;}' +

    /* Kockläge – stor huvudknapp i mitten */
    '#mk-rnav .rb.cook{background:linear-gradient(135deg,#e67e22,#f39c12);margin:0 8px;' +
      'padding:7px 22px;box-shadow:0 4px 14px rgba(230,126,34,.45);}' +
    '#mk-rnav .rb.cook:hover{background:linear-gradient(135deg,#d35400,#e67e22);}' +
    '#mk-rnav .rb.cook .ic{font-size:1.6rem;}' +
    '#mk-rnav .rb.cook .lb{opacity:1;font-size:.68rem;}' +

    /* Pilar – tydliga */
    '#mk-rnav .rb.arr .ic{font-size:1.5rem;font-weight:800;}' +

    '@media (max-width:480px){#mk-rnav .rb{padding:7px 9px;min-width:48px;}' +
      '#mk-rnav .rb.cook{padding:7px 16px;margin:0 4px;}}' +
    '@media print{#mk-rnav{display:none!important;}body{padding-bottom:0!important;}}';
  css.textContent +=
    '#mk-rnav{flex-wrap:wrap;}' +
    '#mk-rnav-mer{display:none;flex-basis:100%;order:-1;flex-wrap:wrap;justify-content:center;' +
      'gap:2px;padding:6px 4px;border-bottom:1px solid rgba(255,255,255,.12);}' +
    '#mk-rnav-mer .rb{flex:0 1 86px;}';
  document.head.appendChild(css);

  /* ============================================================
     2) BYGG VERKTYGSRADEN
     ============================================================ */
  var bar = document.createElement('nav');
  bar.id = 'mk-rnav';
  bar.className = 'no-print';
  bar.setAttribute('aria-label', 'Receptnavigering');
  bar.innerHTML =
    '<button class="rb" id="rnHome" title="Tillbaka dit du kom ifrån (annars receptsamlingen)">' +
      '<span class="ic">↩️</span><span class="lb">Tillbaka</span></button>' +
    '<button class="rb arr off" id="rnPrev" title="Föregående recept">' +
      '<span class="ic">←</span><span class="lb">Föregående</span></button>' +
    '<button class="rb cook" id="rnCook" title="Starta kockläget">' +
      '<span class="ic">👨‍🍳</span><span class="lb">Kockläge</span></button>' +
    '<button class="rb arr off" id="rnNext" title="Nästa recept">' +
      '<span class="ic">→</span><span class="lb">Nästa</span></button>' +
    '<button class="rb" id="rnShare" title="Dela receptet">' +
      '<span class="ic">📤</span><span class="lb">Dela</span></button>' +
    /* ⋯ MER (punkt 163, användarens designorder C): verktygsraden
       bantad till 6 primära – resten bor i en tray som fälls upp */
    '<div id="mk-rnav-mer" role="group" aria-label="Fler verktyg"></div>' +
    '<button class="rb" id="rnMer" title="Fler verktyg" aria-expanded="false">' +
      '<span class="ic">⋯</span><span class="lb">Mer</span></button>' +
    '<button class="rb" id="rnPrint" title="Skriv ut (A4)">' +
      '<span class="ic">🖨️</span><span class="lb">Skriv ut</span></button>';
  document.body.appendChild(bar);

  /* trayen + autosortering: ALLT som moduler lägger i raden efter de
     primära flyttas automatiskt in i Mer (knapparnas lyssnare följer med) */
  var merTray = bar.querySelector('#mk-rnav-mer');
  var merBtn = bar.querySelector('#rnMer');
  var PRIMARA = { rnHome: 1, rnPrev: 1, rnCook: 1, rnNext: 1, rnShare: 1, rnMer: 1 };
  function tillMer(el) { if (el && el.classList && el.classList.contains('rb') && !PRIMARA[el.id]) merTray.appendChild(el); }
  tillMer(bar.querySelector('#rnPrint'));
  new MutationObserver(function (ms) {
    ms.forEach(function (m) { Array.prototype.forEach.call(m.addedNodes, tillMer); });
  }).observe(bar, { childList: true });
  merBtn.addEventListener('click', function () {
    var open = merTray.style.display === 'flex';
    merTray.style.display = open ? 'none' : 'flex';
    merBtn.setAttribute('aria-expanded', String(!open));
    merBtn.querySelector('.ic').textContent = open ? '⋯' : '✕';
  });

  /* ---------- ↩️ Tillbaka (SPEC 328, ägarorder): historik om vi kom
     inifrån sajten, annars receptsamlingen – alltid med RÄTT djup ---------- */
  document.getElementById('rnHome').addEventListener('click', function () {
    var intern = false;
    try { intern = document.referrer && new URL(document.referrer).origin === location.origin; } catch (e) {}
    if (intern && history.length > 1) history.back();
    else location.href = (window.__MK_ROT || '../') + 'recept.html';
  });
  /* 🏠 Startsida + 📖 Receptsamlingen bor i Mer-trayn (rätt djup) */
  (function () {
    var rot = window.__MK_ROT || '../';
    [['🏠', 'Startsida', rot + 'index.html'], ['📖', 'Alla recept', rot + 'recept.html']].forEach(function (k) {
      var a = document.createElement('a');
      a.className = 'rb';
      a.href = k[2];
      a.title = k[1];
      a.innerHTML = '<span class="ic">' + k[0] + '</span><span class="lb">' + k[1] + '</span>';
      merTray.appendChild(a);
    });
  })();

  /* ---------- Kockläge ---------- */
  document.getElementById('rnCook').addEventListener('click', function () {
    var tries = 0;
    (function go() {
      if (window.__MK_COOK) window.__MK_COOK();
      else if (++tries < 20) setTimeout(go, 150);
    })();
  });

  /* ---------- Skriv ut ---------- */
  document.getElementById('rnPrint').addEventListener('click', function () {
    if (window.__MK_PRINT) window.__MK_PRINT();
    else window.print();
  });

  /* ---------- Dela ---------- */
  document.getElementById('rnShare').addEventListener('click', async function () {
    var meta = document.querySelector('meta[name="recept:namn"]');
    var title = meta ? meta.content + ' – Mitt Maskinkök' : document.title;
    if (navigator.share) {
      try { await navigator.share({ title: title, text: title, url: location.href }); } catch (e) {}
    } else {
      try {
        await navigator.clipboard.writeText(location.href);
        if (window.__MK_TOAST) window.__MK_TOAST('✅ Länk kopierad!');
      } catch (e) { prompt('Kopiera länken:', location.href); }
    }
  });

  /* ============================================================
     3) FÖREGÅENDE / NÄSTA – bläddra mellan recepten (A–Ö)
     ============================================================ */
  var myFile = decodeURIComponent(location.pathname.split('/').pop());

  async function fetchList() {
    var files = [];
    try {
      var dIx = await (await fetch((window.__MK_ROT || '../') + 'json/recept-index.json', { cache: 'no-store' })).json();
      if (dIx && dIx.recept && dIx.recept.length) files = dIx.recept
        .map(function (r) { return r.fil; })
        .filter(function (f) { return /\.html?$/i.test(f); })
        .sort(function (a, b) { return a.localeCompare(b, 'sv'); });
    } catch (e) {}
    if (!files.length) try {
      var parts = location.pathname.split('/').filter(Boolean);
      var user = location.hostname.split('.')[0];
      var repo = parts.length > 1 ? parts[0] : user + '.github.io';
      var res = await fetch('https://api.github.com/repos/' + user + '/' + repo + '/contents/recept?ref=main');
      if (res.ok) {
        files = (await res.json())
          .filter(function (i) { return i.type === 'file' && /\.html?$/i.test(i.name); })
          .map(function (i) { return i.name; })
          .sort(function (a, b) { return a.localeCompare(b, 'sv'); });
      }
    } catch (e) {}
    return files;
  }

  async function getList() {
    // Sessionscache (delas med relaterade-recept-modulen om möjligt)
    var cached = null;
    try { cached = JSON.parse(sessionStorage.getItem('mk-rnav-list')); } catch (e) {}
    /* NYA RECEPT: om denna sida saknas i cachen är listan gammal
       (t.ex. recept nyss sparat via nytt-recept.html) → hämta färskt. */
    if (cached && cached.length && cached.some(function (f) { return f.split('/').pop() === myFile; })) return cached;

    var files = await fetchList();
    /* GitHub-API:t kan släpa efter någon minut efter en sparning –
       lägg då in denna sida på rätt A–Ö-plats lokalt så bläddringen
       fungerar direkt ändå. */
    if (files.length && !files.some(function (f) { return f.split('/').pop() === myFile; }) && /\.html?$/i.test(myFile)) {
      files.push(myFile);
      files.sort(function (a, b) { return a.localeCompare(b, 'sv'); });
    }
    if (files.length) {
      try { sessionStorage.setItem('mk-rnav-list', JSON.stringify(files)); } catch (e) {}
    }
    return files.length ? files : (cached || []);
  }

  var prevFile = null, nextFile = null;
  /* 🧭 SPEC 328: EN länkbyggare med rätt rot – sidopilarna/tangenterna
     byggde tidigare relativa länkar som 404:ade mellan kategorimappar */
  /* ✏️ OSPARADE ÄNDRINGAR (användarens order): byter man recept
     (pilar/knappar) medan redigeringsläget har osparat innehåll
     ska sidan fråga om ändringarna ska sparas först. */
  async function gaTill(fil) {
    if (window.__MK_EDI_UNSAVED && window.__MK_EDI_UNSAVED()) {
      if (!confirm('Du har OSPARADE ändringar.\n\nOK = 💾 Spara på sajten först och byt sedan recept.\nAvbryt = stanna kvar och spara själv.')) return;
      try { await window.__MK_EDI_SAVE(); } catch (e) { return; }
    }
    location.href = (window.__MK_ROT || '../') + 'recept/' + fil.split('/').map(encodeURIComponent).join('/');
  }

  getList().then(function (files) {
    /* 📁 hitta MIN fil även när listan har kategorisökvägar (deg/x.html) */
    var i = files.indexOf(myFile);
    if (i === -1) i = files.findIndex(function (f) { return f.split('/').pop() === myFile; });
    if (i === -1) return;
    prevFile = i > 0 ? files[i - 1] : null;
    nextFile = i < files.length - 1 ? files[i + 1] : null;

    var pb = document.getElementById('rnPrev');
    var nb = document.getElementById('rnNext');
    if (prevFile) {
      pb.classList.remove('off');
      pb.title = 'Föregående: ' + prevFile.replace(/\.html$/i, '').replace(/[-_]+/g, ' ');
      pb.addEventListener('click', function () { gaTill(prevFile); });
    }
    if (nextFile) {
      nb.classList.remove('off');
      nb.title = 'Nästa: ' + nextFile.replace(/\.html$/i, '').replace(/[-_]+/g, ' ');
      nb.addEventListener('click', function () { gaTill(nextFile); });
    }
    byggSidopilar();
  });

  /* ============================================================
     3b) ⬅️➡️ SIDOPILAR på sidorna av receptet (ALLA skärmar):
     stora fasta pilar mitt på vänster-/högerkant → föregående/
     nästa recept med namn-tooltip. På mobil: smalare, halv-
     genomskinliga (skymmer ej texten) men fortfarande ≥44 px
     träffyta. Receptbyte sker ENDAST via klick på pilarna –
     aldrig via svep (sidan scrollar bara upp/ner).
     ============================================================ */
  function byggSidopilar() {
    if (!prevFile && !nextFile) return;
    if (document.getElementById('mk-sidepil-css')) return;
    var pcss = document.createElement('style');
    pcss.id = 'mk-sidepil-css';
    pcss.textContent =
      '.mk-sidepil{position:fixed;top:50%;transform:translateY(-50%);z-index:96;' +
        'width:52px;height:88px;border:none;cursor:pointer;color:#fff;font-size:1.7rem;font-weight:800;' +
        'background:rgba(44,62,80,.72);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px);display:flex;flex-direction:column;' +
        'align-items:center;justify-content:center;gap:4px;transition:background .15s,width .15s;' +
        'font-family:Segoe UI,system-ui,sans-serif;-webkit-tap-highlight-color:transparent;}' +
      '.mk-sidepil:hover{background:#c0392b;width:60px;}' +
      '.mk-sidepil.v{left:0;border-radius:0 16px 16px 0;}' +
      '.mk-sidepil.h{right:0;border-radius:16px 0 0 16px;}' +
      '.mk-sidepil small{font-size:.55rem;font-weight:700;opacity:.85;letter-spacing:.03em;}' +
      /* 📱 Mobil/surfplatta: smalare & diskretare men lätta att träffa (≥44px) */
      '@media (max-width:1149px){' +
        '.mk-sidepil{width:44px;height:72px;font-size:1.35rem;background:rgba(44,62,80,.5);}' +
        '.mk-sidepil:hover{width:44px;}' +
        '.mk-sidepil small{font-size:.5rem;}' +
        '.mk-sidepil:active{background:#c0392b;}}' +
      '@media print{.mk-sidepil{display:none!important;}}';
    document.head.appendChild(pcss);
    function namn(f) { return f.replace(/\.html$/i, '').replace(/[-_]+/g, ' '); }
    if (prevFile) {
      var vp = document.createElement('button');
      vp.className = 'mk-sidepil v no-print';
      vp.title = 'Föregående recept: ' + namn(prevFile);
      vp.setAttribute('aria-label', vp.title);
      vp.innerHTML = '←<small>Förra</small>';
      vp.addEventListener('click', function () { gaTill(prevFile); });
      document.body.appendChild(vp);
    }
    if (nextFile) {
      var hp = document.createElement('button');
      hp.className = 'mk-sidepil h no-print';
      hp.title = 'Nästa recept: ' + namn(nextFile);
      hp.setAttribute('aria-label', hp.title);
      hp.innerHTML = '→<small>Nästa</small>';
      hp.addEventListener('click', function () { gaTill(nextFile); });
      document.body.appendChild(hp);
    }
  }

  /* ---------- Piltangenter (när inget kockläge/dialog är öppet) ---------- */
  document.addEventListener('keydown', function (e) {
    if (e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
    /* ✏️ användarens order: när man REDIGERAR ett recept ska
       tangentbordet INTE byta recept – piltangenterna är avstängda */
    if (document.body.classList && document.body.classList.contains('mk-editing')) return;
    if (document.querySelector('[style*="z-index:1000"], #mk-pd-bg')) return; // overlay öppet
    if (e.key === 'ArrowLeft' && prevFile) gaTill(prevFile);
    if (e.key === 'ArrowRight' && nextFile) gaTill(nextFile);
  });
})();
