/* ============================================================
   PLATS: /assets/site.js  (assets-mappen i repo-roten)
   ============================================================
   CENTRAL LADDARE & KONTROLL v3 – Mitt Maskinkök
   ============================================================
   DEN ENDA raden en sida behöver:
     Rotsidor:     <script src="assets/site.js"></script>
     Receptsidor:  <script src="../assets/site.js"></script>

   v3 – 500% BÄTTRE ÄN v2:
   ✔ CENTRAL TOPPMENY på ALLA sidor (sticky, frostat glas,
     aktiv sida markerad) – sidor med egen .topnav hoppas över.
     Hela sajten får enhetlig navigering från EN fil.
   ✔ SNABBARE NAVIGERING: interna länkar förhämtas (prefetch)
     vid hover/touch → nästa sida känns omedelbar
   ✔ "↑ Till toppen"-knapp vid längre scroll
   ✔ Mjuk sidintoning vid laddning (fade-in, respekterar
     prefers-reduced-motion)
   ✔ Allt från v2: parallell modulladdning + retry, gruppad
     hälsorapport i konsolen, visuell felbanner → status.html,
     designbas (fokusring, scrollbar, selection, tryckkänsla)
   ============================================================ */
/* ============================================================
   🔠 TEXTSTORLEKSVÄXELN (SPEC-punkt 205, förslag 1014): A → A+ →
   A++ cyklas med knappen i verktygsraden (byggs i nav-koden
   nedan). Nivån sparas per besökare (mk-textskala) och appliceras
   HÄR, tidigt, så sidan inte hoppar. Ren rem-skalning – all CSS
   i rem/em följer med automatiskt.
   ============================================================ */
/* ============================================================
   🏷️ UNDERKATEGORIERNA – CENTRAL DEFINITION (SPEC-punkt 190):
   dipp-motorn (185) generaliserad. EN plats styr rullgardinen i
   recept.html, 🗂️-väljaren i redigera.js och kategorivalet i
   adminens receptskapare (/bw-admin/nytt-recept.html). Ny underkategori = EN rad här (ägarens order
   krävs – robotar gissar aldrig). Lagras som egen meta
   recept:underkategori; filerna ligger kvar i huvudkategorins
   mapp (kategorivakten opåverkad).
   ============================================================ */
window.__MK_UNDERKAT = {
  sas:   [['dipp', '🫕 Dipp']],
  glass: [['sorbet', '🧊 Sorbet']],
  brod:  [['sota', '🍩 Söta bröd']]
};

(function () {
  'use strict';
  /* 🌙 MÖRKT LÄGE (SPEC 237, förslag 1085): appliceras TIDIGT (före
     första målningen) så sidan aldrig blinkar vit. Sparat val vinner,
     annars följs systemets inställning. Knappen bor i assets/morkt.js.
     Etiketter & utskrift förblir ALLTID ljusa (regel i design.css). */
  try {
    var tema = localStorage.getItem('mk-tema');
    var morkt = tema === 'mork' ||
      (!tema && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
    if (morkt) document.documentElement.classList.add('mk-dark');
  } catch (e) {}

  /* 🔦 SPEC 343: hög kontrast-läget appliceras lika tidigt (⚙️ i syn.js) */
  try {
    if (localStorage.getItem('mk-kontrast') === '1') document.documentElement.classList.add('mk-hc');
  } catch (e) {}

  var NIV = ['', '112%', '125%'];
  var n = 0;
  try { n = parseInt(localStorage.getItem('mk-textskala'), 10) || 0; } catch (e) {}
  if (n < 0 || n > 2) n = 0;
  if (n) document.documentElement.style.fontSize = NIV[n];
  window.__MK_TEXTSKALA = {
    get niva() { return n; },
    vaxla: function () {
      n = (n + 1) % 3;
      try { localStorage.setItem('mk-textskala', String(n)); } catch (e) {}
      document.documentElement.style.fontSize = NIV[n];
      return n;
    }
  };
})();

(function () {
  'use strict';
  if (window.__MK_SITE_LOADED) return;
  window.__MK_SITE_LOADED = true;

  var t0 = performance.now();

  /* ---------- Basväg utifrån var site.js laddades ---------- */
  var self = document.currentScript || document.querySelector('script[src*="site.js"]');
  var base = self ? self.getAttribute('src').replace(/site\.js.*$/, '') : 'assets/';
  var root = base.replace('assets/', ''); // '', '../' eller '../../' (kategorimappar)
  window.__MK_ROT = root;   /* 📁 central rot för ALLA moduler (kategorimapps-säker) */

  /* RECEPTSIDA = sidan HAR recept-metadata. (Sökvägskoll funkar INTE
     live: repot heter "recept" så ALLA adresser innehåller /recept/!) */
  var isRecipePage = !!document.querySelector('meta[name="recept:namn"]');
  /* 🍽️ MATRÄTTSSIDA = sidan har ratt:namn-metadata (ratter/-mappen) */
  var isRattPage = !!document.querySelector('meta[name="ratt:namn"]');

  /* Delas med alla moduler – EN källa till sanning */
  window.__MK_ROOT = root;
  window.__MK_IS_RECIPE = isRecipePage;
  window.__MK_IS_RATT = isRattPage;

  /* 🏷️ MASKINTYP ÖVERALLT (användarens regel): alla maskinnamn visas
     med typ – "Clatronic BBA 3774 (Bakmaskin)". Kort typ = texten före
     första "/" i maskinfilens typ-fält, utan parenteser. Typen läggs
     ALDRIG till dubbelt (hoppar över om ordet redan finns i namnet). */
  window.__MK_KORT_TYP = function (typ) {
    return String(typ || '').split('/')[0].replace(/\([^)]*\)/g, '').trim();
  };
  window.__MK_MED_TYP = function (namn, typ) {
    namn = String(namn || '').trim();
    var t = window.__MK_KORT_TYP(typ);
    if (!t || !namn) return namn;
    if (namn.toLowerCase().indexOf(t.toLowerCase()) !== -1) return namn;
    return namn + ' (' + t + ')';
  };

  var report = { loaded: [], present: [], failed: [] };

  /* ============================================================
     GEMENSAM DESIGNBAS – moderna detaljer på alla sidor
     ============================================================ */
  (function baseStyles() {
    if (document.getElementById('mk-base-style')) return;
    var st = document.createElement('style');
    st.id = 'mk-base-style';
    st.textContent =
      /* 📏 ÖVERBREDDSVAKTEN (punkt 172): clip stoppar sidledsscroll utan
         att bryta sticky (till skillnad från hidden). Jästkonverteringen
         bryter till egen rad i stället för att spränga tabellbredden. */
      'html,body{overflow-x:clip!important;max-width:100%;overscroll-behavior-x:none;}' +
      'td .mk-jastalt,td .mk-bakpalt{display:block;white-space:normal;font-weight:400;margin-top:2px;}' +
      'html{scroll-behavior:smooth;}' +
      '::selection{background:#e67e22;color:#fff;}' +
      ':focus-visible{outline:3px solid #e67e22;outline-offset:2px;border-radius:4px;}' +
      '::-webkit-scrollbar{width:10px;height:10px;}' +
      '::-webkit-scrollbar-track{background:transparent;}' +
      '::-webkit-scrollbar-thumb{background:#d5cbb8;border-radius:99px;}' +
      '::-webkit-scrollbar-thumb:hover{background:#c0392b;}' +
      'button:active,a.cta:active,.tool-btn:active{transform:scale(.97);}' +
      /* Mjuk sidintoning */
      'body{animation:mkFadeIn .3s ease-out;}' +
      '@keyframes mkFadeIn{from{opacity:0;}to{opacity:1;}}' +
      /* Central toppmeny */
      '#mk-nav{position:sticky;top:0;z-index:110;background:rgba(246,243,238,.93);' +
        'backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);border-bottom:1px solid #e5ddd0;' +
        'display:flex;align-items:center;gap:4px;padding:9px 16px;font-family:Segoe UI,system-ui,sans-serif;' +
        /* 🌬️ SPEC 315: radbryt i stället för att klämma loggan/klippa ikonerna när utrymmet tryter */
        'flex-wrap:wrap;row-gap:2px;}' +
      '#mk-nav .brand{font-family:Georgia,serif;font-weight:700;font-size:1.02rem;color:#2c3e50;' +
        'text-decoration:none;margin-right:auto;display:flex;align-items:center;gap:7px;' +
        'flex:0 0 auto;white-space:nowrap;padding-right:10px;}' +
      '#mk-nav a.lnk{color:#2c3e50;text-decoration:none;font-size:.86rem;font-weight:600;' +
        'padding:8px 12px;border-radius:9px;transition:background .14s;white-space:nowrap;' +
        '-webkit-tap-highlight-color:transparent;}' +
      '#mk-nav a.lnk:hover{background:#eee5d6;}' +
      '#mk-nav a.lnk.on{background:#c0392b;color:#fff;}' +
      /* 📱 MOBIL: ikon + LÄSBAR text under (inte bara emojis!), scrollbar
         rad med stora träffytor – aktiv sida tydligt röd */
      '@media (max-width:640px){' +
        '#mk-nav{padding:6px 8px;gap:2px;overflow-x:auto;-webkit-overflow-scrolling:touch;' +
          'scrollbar-width:none;flex-wrap:nowrap;}' +
        '#mk-nav::-webkit-scrollbar{display:none;}' +
        '#mk-nav .brand{font-size:0;gap:0;margin-right:6px;flex-shrink:0;}' +      /* bara loggan */
        '#mk-nav .brand img{width:32px;height:32px;}' +
        '#mk-nav a.lnk{display:flex;flex-direction:column;align-items:center;gap:2px;' +
          'font-size:1.3rem;line-height:1;padding:7px 10px;min-width:60px;flex-shrink:0;border-radius:12px;}' +
        '#mk-nav a.lnk span{display:block;font-size:.68rem;font-weight:700;letter-spacing:.01em;}' +
        '#mk-nav a.lnk.on{box-shadow:0 2px 8px rgba(192,57,43,.35);}}' +
      /* 📲 APP-LÄGE (installerad PWA, ej receptsidor): riktiga APPFLIKAR
         i botten – ser ut som en riktig app (roadmap 48) */
      '#mk-nav.app-bottom{position:fixed;top:auto;bottom:0;left:0;right:0;z-index:120;' +
        'border-bottom:none;border-top:1px solid #e5ddd0;justify-content:space-around;' +
        'padding:6px 4px calc(6px + env(safe-area-inset-bottom,0px));overflow-x:visible;' +
        'box-shadow:0 -4px 16px rgba(0,0,0,.08);}' +
      '#mk-nav.app-bottom .brand{display:none;}' +
      '#mk-nav.app-bottom a.lnk{display:flex;flex-direction:column;align-items:center;gap:2px;' +
        'flex:1;min-width:0;font-size:1.4rem;line-height:1;padding:7px 2px;border-radius:12px;}' +
      '#mk-nav.app-bottom a.lnk span{display:block;font-size:.7rem;font-weight:700;}' +
      'body.mk-has-bottomnav{padding-bottom:76px!important;}' +
      /* flytande knappar lyfts över bottenflikar i app-läge */
      'body.mk-has-bottomnav #mk-top{bottom:88px;}' +
      /* 🥊 KNAPPSTACKEN (ägarens order 2026-12-26: "tema-knappen
         döljs av settings-knappen" – ↑, tema och syn låg på samma
         plats nere till vänster). Egna höjder + över dockan i app-
         läget. !important slår deras inline-stilar. */
      '.mk-tema-knapp{bottom:70px!important;}' +
      '#mk-syn-knapp{bottom:126px!important;}' +
      'body.mk-has-bottomnav .mk-tema-knapp{bottom:134px!important;}' +
      'body.mk-has-bottomnav #mk-syn-knapp{bottom:190px!important;}' +
      'body.mk-has-bottomnav #mk-topp{bottom:78px!important;}' +
      'body.mk-has-bottomnav #mk-fab{bottom:88px;}' +
      /* Till toppen-knapp */
      '#mk-top{position:fixed;bottom:22px;left:22px;z-index:98;width:46px;height:46px;border-radius:50%;' +
        'background:#2c3e50;color:#fff;border:none;font-size:1.15rem;cursor:pointer;' +
        'box-shadow:0 6px 16px rgba(0,0,0,.28);opacity:0;transform:translateY(12px);pointer-events:none;' +
        'transition:opacity .25s,transform .25s;}' +
      '#mk-top.show{opacity:1;transform:none;pointer-events:auto;}' +
      '#mk-top:hover{background:#c0392b;}' +
      '@media print{#mk-nav,#mk-top{display:none!important;}}' +
      '@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto;}' +
        '*{transition:none!important;animation:none!important;}}';
    document.head.appendChild(st);
  })();

  /* ============================================================
     📱🖥️ SKÄRMANPASSNINGEN (användarens order: "bättre på både
     dator, mobil och padda"): EN global stilmall för recept- och
     maträttssidor (samma mk-std-design). Tre nivåer:
     · DATOR ≥1200px: något bredare läsvinkel (1040px) + större
       hero-bild – 900px-kortet utnyttjar stora skärmar bättre.
     · PADDA 641–1199px: EGEN nivå (saknades helt) – luftigare
       kort, tabellstorlek .92rem, centrerad maxbredd.
     · MOBIL ≤640px: tabeller skrollar INUTI kortet (aldrig klippta
       kolumner), korta avstånd, mindre hero-bild, stora träffytor.
     ============================================================ */
  (function skarmvag() {
    if (!document.querySelector('meta[name="recept:namn"], meta[name="ratt:namn"]')) return;
    if (document.getElementById('mk-skarm-style')) return;
    var st = document.createElement('style');
    st.id = 'mk-skarm-style';
    st.textContent =
      /* 🖥️ DATOR */
      '@media (min-width:1200px){' +
        'body{max-width:1040px!important;}' +
        '.card{padding:22px 28px;}' +
        '.hero-img{max-height:400px;}}' +
      /* 📲 PADDA */
      '@media (min-width:641px) and (max-width:1199px){' +
        'body{padding:28px;max-width:960px;}' +
        'header{padding:24px 26px;}' +
        '.card{padding:18px 22px;}' +
        '.card h2{font-size:1.15rem;}' +
        'table{font-size:.92rem;}' +
        'th,td{padding:8px 10px;}' +
        '.hero-img{max-height:320px;}}' +
      /* 📱 MOBIL */
      '@media (max-width:640px){' +
        'body{padding:12px!important;}' +
        'header{padding:18px 14px;border-radius:14px;}' +
        'header h1{font-size:1.3rem!important;}' +
        '.card{padding:13px 12px;overflow-x:auto;-webkit-overflow-scrolling:touch;}' +
        'table{font-size:.84rem;}' +
        'th,td{padding:6px 5px;}' +
        '.hero-img{max-height:210px;border-radius:11px;}' +
        '.machine-step{padding:10px 12px;}' +
        '.machine-step h3{font-size:.92rem;line-height:1.45;}' +
        '.mk-ing2 td.matt,.mk-ing2 td.pris{white-space:nowrap;}' +
        '.card button,.card .mk-rowbtn{min-height:40px;min-width:40px;}' +
        'ol,ul{padding-left:20px;line-height:1.65;}}';
    document.head.appendChild(st);
  })();

  /* ============================================================
     CENTRAL FAVICON (logotypmärket – alla sidor från EN fil)
     ============================================================ */
  (function favicon() {
    if (!document.querySelector('link[rel="icon"]')) {
      var l = document.createElement('link');
      l.rel = 'icon';
      l.type = 'image/svg+xml';
      l.href = root + 'images/favicon-32.png';
      document.head.appendChild(l);
      /* 🍎 Safari stödjer INTE SVG-favicon → PNG-reserv */
      var p = document.createElement('link');
      p.rel = 'icon';
      p.type = 'image/png';
      p.setAttribute('sizes', '32x32');
      p.href = root + 'images/favicon-32.png';
      document.head.appendChild(p);
    }
    /* 🍎 iPhone/iPad "Lägg till på hemskärmen" kräver apple-touch-icon (PNG) */
    if (!document.querySelector('link[rel="apple-touch-icon"]')) {
      var a = document.createElement('link');
      a.rel = 'apple-touch-icon';
      a.setAttribute('sizes', '180x180');
      a.href = root + 'images/apple-touch-icon.png';
      document.head.appendChild(a);
    }
  })();

  /* ============================================================
     ⬆️ TILLBAKA TILL TOPPEN (SPEC 267, förslag 1166): rund knapp
     nere till höger efter ~2 skärmhöjders scroll – på långa listor
     (receptsamlingen, maskindatabasen) slipper tummen jobba.
     Ligger ovanför 📤-knappen (bottom 84px) och krockar inte med
     verktygsraden mk-rnav.
     ============================================================ */
  (function toppen() {
    var b = null;
    function visa(ja) {
      if (ja && !b) {
        b = document.createElement('button');
        b.id = 'mk-top';   /* ⬆️ SPEC 328: id:t fanns i CSS-reglerna men aldrig på knappen */
        b.className = 'no-print';
        b.textContent = '⬆️';
        b.title = 'Tillbaka till toppen';
        b.setAttribute('aria-label', b.title);
        b.style.cssText = 'position:fixed;bottom:84px;right:14px;z-index:114;width:44px;height:44px;' +
          'border-radius:50%;border:none;background:rgba(44,62,80,.82);color:#fff;font-size:1.15rem;' +
          'cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center;padding:0;';
        b.onclick = function () {
          try { window.scrollTo({ top: 0, behavior: 'smooth' }); } catch (e) { window.scrollTo(0, 0); }
        };
        document.body.appendChild(b);
      }
      if (b) b.style.display = ja ? 'flex' : 'none';
    }
    var vantar = false;
    window.addEventListener('scroll', function () {
      if (vantar) return;
      vantar = true;
      setTimeout(function () {
        vantar = false;
        visa(window.scrollY > window.innerHeight);   /* SPEC 328: 1 skärm räcker */
      }, 150);
    }, { passive: true });
    setTimeout(function () { visa(window.scrollY > window.innerHeight); }, 400);   /* SPEC 328: även utan första scroll-händelse */
  })();

  /* ============================================================
     CENTRAL TOPPMENY (hoppar över sidor med egen .topnav)
     ============================================================ */
  (function topNav() {
    if (document.querySelector('.topnav') || document.getElementById('mk-nav')) return;
    var here = location.pathname.split('/').pop() || 'index.html';
    /* kortNamn = får plats under ikonen på mobil/appflikar */
    var pages = [
      { file: 'recept.html', ikon: '📖', namn: 'Recept', kort: 'Recept' },
      { file: 'matratter.html', ikon: '🍽️', namn: 'Maträtter', kort: 'Rätter' },
      { file: 'maskindatabas.html', ikon: '🔧', namn: 'Maskiner', kort: 'Maskiner' },
      { file: 'ingredienser.html', ikon: '🥫', namn: 'Ingredienser', kort: 'Varor' },
      { file: 'nyheter.html', ikon: '📰', namn: 'Nyheter', kort: 'Nytt' },
      { file: 'galleri.html', ikon: '🖼️', namn: 'Galleri', kort: 'Bilder' },
      { file: 'status.html', ikon: '🩺', namn: 'Status', kort: 'Status' }
    ];
    /* 📲 App-läge (installerad PWA) → bottenflikar som riktig app.
       Även på receptsidor (ägarens skärmdump 2026-12-26 – dockan äger
       botten i app-läget; mk-rnav-verktygsraden är kvar längst upp). */
    var isApp = false;
    try {
      isApp = (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) ||
              window.navigator.standalone === true;
    } catch (e) {}
    var bottenlage = isApp && !isRattPage;

    var smal = false;
    try { smal = window.matchMedia && window.matchMedia('(max-width: 640px)').matches; } catch (e) {}

    var nav = document.createElement('nav');
    nav.id = 'mk-nav';
    nav.className = 'no-print' + (bottenlage ? ' app-bottom' : '');
    nav.setAttribute('aria-label', 'Huvudmeny');
    nav.innerHTML =
      '<a class="brand" href="' + root + 'index.html" aria-label="Startsidan">' +
        '<img src="' + root + 'images/logo-nav.png" alt="" width="26" height="26" ' +
        'style="display:block;" onerror="this.outerHTML=\'🍳\'"> Mitt Maskinkök</a>' +
      pages.map(function (p) {
        var on = here === p.file || (isRecipePage && p.file === 'recept.html') ||
                 (isRattPage && p.file === 'matratter.html');
        var visNamn = (bottenlage || smal) ? p.kort : p.namn;
        return '<a class="lnk' + (on ? ' on' : '') + '" href="' + root + p.file + '"' +
               (on ? ' aria-current="page"' : '') + '>' +
               p.ikon + ' <span>' + visNamn + '</span></a>';
      }).join('');
    /* 🔒 ADMINPANELEN (ägarens order 2026-12-26: "Länk till
       adminpanelen här, ej på sidan") – en enda tab sist i APP-DOCKAN
       (installerad PWA = ägarens egen telefon), aldrig i den publika
       toppmenyn/på startsidan. PIN-skyddet ligger i bw-admin. */
    if (bottenlage) {
      var adm = document.createElement('a');
      adm.className = 'lnk' + (/bw-admin/.test(here) ? ' on' : '');
      adm.href = root + 'bw-admin/';
      adm.innerHTML = '🔒 <span>Admin</span>';
      nav.appendChild(adm);
    }
    /* 🔠 textstorleksknappen (SPEC 205) – sist i verktygsraden */
    var tx = document.createElement('button');
    tx.type = 'button';
    tx.title = 'Textstorlek: A → A+ → A++ (sparas i din webbläsare)';
    tx.style.cssText = 'margin-left:4px;background:rgba(255,255,255,.12);color:#fff;border:none;border-radius:9px;padding:9px 12px;font-weight:700;font-size:.82rem;cursor:pointer;font-family:inherit;flex:0 0 auto;min-height:40px;';
    var visaTx = function (nv) { tx.textContent = ['🔠 A', '🔠 A+', '🔠 A++'][nv] || '🔠 A'; };
    visaTx(window.__MK_TEXTSKALA ? window.__MK_TEXTSKALA.niva : 0);
    tx.onclick = function () { if (window.__MK_TEXTSKALA) visaTx(window.__MK_TEXTSKALA.vaxla()); };
    nav.appendChild(tx);
    document.body.insertBefore(nav, document.body.firstChild);
    if (bottenlage) document.body.classList.add('mk-has-bottomnav');
    /* 📱 scrolla den aktiva fliken i synfältet på mobil */
    if (smal && !bottenlage) {
      var akt = nav.querySelector('a.lnk.on');
      if (akt && akt.scrollIntoView) {
        try { akt.scrollIntoView({ inline: 'center', block: 'nearest' }); } catch (e) {}
      }
    }
  })();

  /* ============================================================
     💚 DONATIONSRAD I SIDFOTEN (alla sidor, diskret)
     Swish (QR-kod – numret visas ALDRIG i klartext) + Ko-fi.
     Centralt ur json/donation.json. Ifyllda alternativ visas.
     QR:n genereras av Swish officiella API forst vid klick.
     ============================================================ */
  (function donation() {
    fetch(root + 'json/donation.json', { cache: 'no-store' })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        var swish = String(d.swish_nummer || '').trim();
        var kofi = String(d.kofi || '').trim()
          .replace(/^https?:\/\/(www\.)?ko-fi\.com\//i, '').replace(/\/+$/, '');
        if (!swish && !kofi) return;

        var msg = d.meddelande || 'Gillar du sajten? Stod utvecklingen - bjud pa en kaffe!';
        var pill = 'display:inline-block;border-radius:999px;padding:3px 14px;font-size:.8rem;' +
          'font-weight:700;cursor:pointer;font-family:inherit;text-decoration:none;margin:2px 3px;background:none;';
        var btns = '';
        if (swish) {
          btns += '<button id="mk-swish-btn" style="' + pill +
            'border:1.5px solid #27ae60;color:#27ae60;">\uD83D\uDC9A Swish</button>';
        }
        if (kofi) {
          btns += '<a href="https://ko-fi.com/' + encodeURIComponent(kofi) + '" target="_blank" rel="noopener" style="' + pill +
            'border:1.5px solid #ff5e5b;color:#e0413e;">\u2764\uFE0F Ko-fi</a>';
        }

        var el = document.createElement('div');
        el.id = 'mk-donation';
        el.className = 'no-print';
        el.style.cssText = 'text-align:center;padding:10px 16px 18px;font-size:.8rem;color:#5f6e70;font-family:Segoe UI,system-ui,sans-serif;';
        btns += '<a href="' + root + 'stod.html" style="' + pill +
          'border:1.5px solid #e67e22;color:#e67e22;">\uD83D\uDC96 St\u00f6dsidan</a>';
        el.innerHTML = msg + ' &nbsp;' + btns;
        var footer = document.querySelector('footer');
        if (footer) footer.parentNode.insertBefore(el, footer.nextSibling);
        else document.body.appendChild(el);

        /* ---- Swish: QR-dialog (numret visas aldrig i klartext) ---- */
        var sb = el.querySelector('#mk-swish-btn');
        if (sb) sb.addEventListener('click', function () {
          /* Mobil: oppna Swish-appen direkt (smidigast dar) */
          if (/android|iphone|ipad/i.test(navigator.userAgent)) {
            var data = encodeURIComponent(JSON.stringify({ version: 1, payee: { value: swish, editable: false }, message: { value: 'Mitt Maskinkok', editable: true } }));
            location.href = 'swish://payment?data=' + data;
            return;
          }
          /* Dator: visa QR att skanna med mobilen */
          if (document.getElementById('mk-swish-qr-bg')) return;
          var bg = document.createElement('div');
          bg.id = 'mk-swish-qr-bg';
          bg.className = 'no-print';
          bg.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:320;display:flex;align-items:center;justify-content:center;padding:16px;';
          bg.innerHTML =
            '<div style="background:#fff;border-radius:18px;padding:26px 30px;text-align:center;max-width:320px;font-family:Segoe UI,system-ui,sans-serif;">' +
              '<h3 style="margin:0 0 4px;color:#2c3e50;">\uD83D\uDC9A Swisha en slant</h3>' +
              '<p style="font-size:.85rem;color:#5f6e70;margin:0 0 14px;">Skanna med Swish-appen i mobilen</p>' +
              '<div id="mk-swish-qr-box" style="min-height:220px;display:flex;align-items:center;justify-content:center;color:#5f6e70;font-size:.85rem;">Laddar QR-kod...</div>' +
              '<button id="mk-swish-qr-close" style="margin-top:14px;background:#ecf0f1;color:#2c3e50;border:none;border-radius:10px;padding:10px 22px;font-weight:700;cursor:pointer;font-family:inherit;">Stang</button>' +
            '</div>';
          document.body.appendChild(bg);
          bg.querySelector('#mk-swish-qr-close').onclick = function () { bg.remove(); };
          bg.addEventListener('click', function (e) { if (e.target === bg) bg.remove(); });
          /* QR med Swish OFFICIELLA C-format: C<nummer>;<belopp>;<medd>;<mask>
             - mask 6 = belopp+meddelande ändringsbara, numret låst.
             (Swish egna QR-API saknar CORS-headers och kan inte anropas
             från webbläsaren - bild-taggen behöver dock ingen CORS.) */
          var qrData = encodeURIComponent('C' + swish.replace(/[^0-9]/g, '') + ';;;6');
          var box = document.getElementById('mk-swish-qr-box');
          if (box) {
            box.innerHTML = '<img src="https://api.qrserver.com/v1/create-qr-code/?size=220x220&data=' + qrData +
              '" alt="Swish QR" width="220" height="220" style="border-radius:10px;" ' +
              'onerror="this.parentNode.textContent=\'Kunde inte ladda QR-koden - prova igen senare.\'">';
          }
        });
      })['catch'](function () {});
  })();

  /* ============================================================
     "TILL TOPPEN"-KNAPP
     ============================================================ */
  (function topBtn() {
    if (document.getElementById('mk-top')) return;
    var b = document.createElement('button');
    b.id = 'mk-top';
    b.className = 'no-print';
    b.title = 'Till toppen';
    b.setAttribute('aria-label', 'Scrolla till toppen');
    b.textContent = '↑';
    b.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
    document.body.appendChild(b);
    var ticking = false;
    window.addEventListener('scroll', function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        b.classList.toggle('show', window.scrollY > 600);
        ticking = false;
      });
    }, { passive: true });
  })();

  /* ============================================================
     PREFETCH – förhämta interna sidor vid hover/touch
     ============================================================ */
  (function prefetch() {
    var done = {};
    function grab(href) {
      if (!href || done[href]) return;
      if (href.indexOf('http') === 0 && href.indexOf(location.host) === -1) return;
      if (!/\.(html?)($|\?|#)/i.test(href) && href.indexOf('.') !== -1) return;
      done[href] = true;
      var l = document.createElement('link');
      l.rel = 'prefetch';
      l.href = href;
      document.head.appendChild(l);
    }
    ['mouseover', 'touchstart'].forEach(function (ev) {
      document.addEventListener(ev, function (e) {
        var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
        if (a) grab(a.getAttribute('href'));
      }, { passive: true });
    });
  })();

  /* ============================================================
     1) CSS-MODULER
     ============================================================ */
  function ensureCss(file) {
    var links = document.querySelectorAll('link[rel="stylesheet"]');
    for (var i = 0; i < links.length; i++) {
      if ((links[i].getAttribute('href') || '').indexOf(file) !== -1) {
        report.present.push(file);
        return;
      }
    }
    var link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = base + file;
    link.onload = function () { report.loaded.push(file); };
    link.onerror = function () { report.failed.push(file); showProblem(); };
    document.head.appendChild(link);
  }

  /* ============================================================
     2) JS-MODULER – parallellt med retry
     ============================================================ */
  function loadScript(file, isRetry) {
    return new Promise(function (resolve) {
      var existing = document.querySelectorAll('script[src]');
      for (var i = 0; i < existing.length; i++) {
        if ((existing[i].getAttribute('src') || '').indexOf(file) !== -1) {
          report.present.push(file);
          return resolve(true);
        }
      }
      var s = document.createElement('script');
      s.src = base + file + (isRetry ? '?retry=' + Date.now() : '');
      s.onload = function () { report.loaded.push(file); resolve(true); };
      s.onerror = function () {
        s.remove();
        if (!isRetry) {
          setTimeout(function () { loadScript(file, true).then(resolve); }, 600);
        } else {
          report.failed.push(file);
          showProblem();
          resolve(false);
        }
      };
      document.body.appendChild(s);
    });
  }

  /* ============================================================
     3) METADATA-KONTROLL (receptsidor)
     ============================================================ */
  function checkMeta() {
    if (!isRecipePage) return null;
    var required = ['recept:namn', 'recept:emoji', 'recept:beskrivning', 'recept:taggar', 'recept:maskiner'];
    var missing = required.filter(function (n) {
      return !document.querySelector('meta[name="' + n + '"]');
    });
    return { missing: missing, hasSteps: !!document.querySelector('ol li') };
  }

  /* ============================================================
     4) HÄLSORAPPORT i konsolen
     ============================================================ */
  function printReport(meta) {
    var ms = Math.round(performance.now() - t0);
    var ok = report.failed.length === 0 && (!meta || meta.missing.length === 0);
    try {
      console.groupCollapsed(
        '%c🍳 Maskinkök v3%c ' + (ok ? '✅ Allt OK' : '⚠️ Se detaljer') + ' · ' + ms + ' ms',
        'padding:2px 8px;border-radius:6px;font-weight:700;background:#c0392b;color:#fff;',
        'font-weight:600;'
      );
      if (report.present.length) console.info('Redan på sidan:', report.present.join(', '));
      if (report.loaded.length) console.info('Laddade:', report.loaded.join(', '));
      if (report.failed.length) console.error('MISSLYCKADES:', report.failed.join(', '), '– kontrollera assets/ på GitHub!');
      if (meta) {
        if (meta.missing.length) {
          console.warn('Saknad metadata: ' + meta.missing.join(', ') +
            '\n→ Lägg till <meta name="recept:..." content="..."> i <head>. Mall: recept/MALL-nytt-recept.html.txt');
        } else console.info('Metadata: komplett ✓');
        console.info(meta.hasSteps ? 'Kockläge: steg hittade ✓' : 'Kockläge: inga <ol>-steg.');
      }
      console.info('Hälsokontroll: ' + root + 'status.html');
      console.groupEnd();
    } catch (e) {}
  }

  /* ============================================================
     5) VISUELL FELBANNER
     ============================================================ */
  var problemShown = false;
  function showProblem() {
    if (problemShown || !document.body) return;
    problemShown = true;
    var bar = document.createElement('div');
    bar.className = 'no-print';
    bar.style.cssText =
      'position:fixed;bottom:0;left:0;right:0;z-index:97;background:#c0392b;color:#fff;' +
      'font-family:Segoe UI,system-ui,sans-serif;font-size:.85rem;padding:10px 16px;text-align:center;' +
      'box-shadow:0 -4px 14px rgba(0,0,0,.2);';
    bar.innerHTML = '⚠️ En sidmodul kunde inte laddas (' + report.failed.join(', ') + '). ' +
      '<a href="' + root + 'status.html" style="color:#fff;text-decoration:underline;font-weight:700;">Kör hälsokontrollen</a> ' +
      '<button onclick="this.parentNode.remove()" style="margin-left:10px;background:rgba(255,255,255,.2);color:#fff;border:none;border-radius:6px;padding:4px 12px;cursor:pointer;">✕</button>';
    document.body.appendChild(bar);
  }

  /* ============================================================
     KÖR – allt parallellt
     ============================================================ */
  ensureCss('print.css');
  ensureCss('design.css');   /* 🎨 central designfil – vinner över sidornas :root */
  var scripts = ['logg.js', 'morkt.js', 'dela.js', 'felrapport.js', 'stadare.js', 'print.js', 'app.js', 'sprak.js', 'betyg.js', 'affiliate.js', 'intakt.js', 'emoji.js', 'seo.js', 'hero.js', 'sok.js', 'syn.js'];
  if (isRecipePage) scripts.push('ingrediens.js', 'kalkyl.js', 'recept.js', 'energi.js', 'receptnav.js', 'redigera.js', 'maskinmatch.js', 'spara.js', 'enheter.js', 'skala.js', 'etikett.js', 'tydlig.js', 'maskinlank.js', 'kommentarer.js', 'verifierad.js', 'maskinkrav.js', 'varianter.js', 'portion.js', 'hydrering.js', 'radio.js', 'jast.js', 'bakpulver.js', 'inkopslista.js', 'tipsa.js', 'favorit.js', 'qrkort.js');
  if (isRattPage) scripts.push('ratt.js');   /* 🍽️ maträttssidor (ratter/) */
  if (/recept\.html$/i.test(location.pathname)) scripts.push('kokbok.js');
  if (/(generator|maskin-import|ingredienser|maskindatabas|forslag|matratter)\.html$/i.test(location.pathname)) scripts.push('spara.js');
  /* Receptskaparen laddar varianter.js separat under /bw-admin/; den gamla URL:en är bara information. */
  if (/(index\.html$|\/recept\/?$)/i.test(location.pathname)) scripts.push('hem.js');   /* 🏠 Startsidan 2.0 */

  /* 🧲 TILL TOPPEN-KNAPPEN (roadmap 126): endast långa listsidor –
     aldrig på receptsidor (mk-rnav äger botten där). Vänster hörn
     (höger hörn har +-FAB på receptsamlingen). */
  (function () {
    if (!/(recept\.html|maskindatabas\.html|ingredienser\.html|matratter\.html)$/i.test(location.pathname)) return;
    var b = document.createElement('button');
    b.id = 'mk-topp';
    b.className = 'no-print';
    b.setAttribute('aria-label', 'Till toppen av sidan');
    b.textContent = '⬆️';
    b.style.cssText = 'position:fixed;left:14px;bottom:14px;z-index:90;display:none;width:46px;height:46px;' +
      'border-radius:50%;border:none;background:#2c3e50;color:#fff;font-size:1.15rem;cursor:pointer;' +
      'box-shadow:0 4px 14px rgba(0,0,0,.25);';
    b.onclick = function () { try { window.scrollTo({ top: 0, behavior: 'smooth' }); } catch (e) { window.scrollTo(0, 0); } };
    document.body.appendChild(b);
    var synlig = false;
    window.addEventListener('scroll', function () {
      var vis = window.scrollY > window.innerHeight;
      if (vis !== synlig) { synlig = vis; b.style.display = vis ? 'block' : 'none'; }
    }, { passive: true });
  })();

  Promise.all(scripts.map(function (f) { return loadScript(f); }))
    .then(function () { printReport(checkMeta()); });
})();

/* ============================================================
   📏 SIDLEDSVAKTEN (SPEC-punkt 224, användarens felrapport "går
   ändå att skjuta appen åt sidan på mobil"): clip-låset ovan
   stoppar själva panoreringen – vakten hittar dessutom BOVEN:
   1,5 s efter load mäts om sidan är bredare än skärmen, och de
   (max 3) yttersta elementen loggas via console.warn → hamnar i
   Svarta lådan (logg.js konsol-warn-kroken) → syns i 🤖-rapporten.
   Endast mätning/logg – ändrar ALDRIG layouten själv.
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_SIDLEDS) return;
  window.__MK_SIDLEDS = true;
  window.addEventListener('load', function () {
    setTimeout(function () {
      try {
        var de = document.documentElement;
        var over = de.scrollWidth - de.clientWidth;
        if (over < 3) return;
        var bovar = [];
        var alla = document.querySelectorAll('body *');
        for (var i = 0; i < alla.length && bovar.length < 3; i++) {
          var el = alla[i];
          var r = el.getBoundingClientRect();
          if (!r.width || (r.right <= de.clientWidth + 2 && r.left >= -2)) continue;
          /* rapportera bara YTTERSTA boven – inte alla dess barn */
          var p = el.parentElement;
          if (p && p !== document.body) {
            var pr = p.getBoundingClientRect();
            if (pr.right > de.clientWidth + 2 || pr.left < -2) continue;
          }
          var namn = el.id ? '#' + el.id
            : el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className
              ? '.' + el.className.trim().split(/\s+/)[0] : '');
          bovar.push(namn + ' (' + Math.round(r.width) + 'px)');
        }
        console.warn('📏 Sidledsvakten: sidan är ' + over + 'px bredare än skärmen. Bovar: ' +
          (bovar.join(', ') || 'okänd (troligen marginal/padding på body-nivå)'));
      } catch (e) {}
    }, 1500);
  });
})();

/* ============================================================
   📈 BESÖKSRÄKNAREN (SPEC-punkt 227, användarens beställning:
   besökarantal + mest besökta recept i adminpanelen): anonym
   sidvisningsräknare via Abacus (samma gratis-API som betygen,
   namnrymd mitt-maskinkok-tokke2). INGEN spårning av personer –
   bara en siffra per sida. Ärlighetsregler:
   · räknar ENDAST på tokke2.github.io (aldrig förhandsvisningar)
   · SIDVISNINGAR: 1 räkning per sida och webbläsarsession
     (sessionStorage) → besok-total + besok-<slug>
   · UNIKA BESÖKARE (ägarens order 2026-12-20): 1 räkning per
     besökare & DAG (localStorage-datumvakt) → unik-total +
     unik-<slug>. Blockerad localStorage (privatläge) = ingen
     räkning – ärligare än att över-räkna.
   · INSTALLERADE APPAR (PWA): 'appinstalled' → app-install-total
     (Android/desktop Chrome & Edge; iOS Safari saknar eventet och
     kan tyvärr inte mätas – adminpanelen skriver ut det).
   Nyckelformat: besok-/unik-<slug> där sluggen byggs av
   __MK_BESOK_SLUG (exporteras – adminpanelen MÅSTE bygga samma).
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_BESOK) return;
  window.__MK_BESOK = true;
  function besokSlug(p) {
    return String(p).toLowerCase()
      .replace(/\.html?$/, '')
      .replace(/å/g, 'a').replace(/ä/g, 'a').replace(/ö/g, 'o')
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-+|-+$/g, '')
      .slice(0, 50).replace(/-+$/, '') || 'start';   /* 🛡️ SPEC 231: 'besok-' + 50 ≤ Abacus 64-teckensgräns */
  }
  window.__MK_BESOK_SLUG = besokSlug;
  if (location.hostname !== 'tokke2.github.io') return;   /* räkna aldrig test/preview */
  var sida = besokSlug(decodeURIComponent(location.pathname.replace(/^\/recept\//, '')));
  var API = 'https://abacus.jasoncameron.dev/hit/mitt-maskinkok-tokke2/';
  /* sidvisningar: 1 per session & sida */
  try {
    var nyckel = 'mk-hit:' + sida;
    if (!sessionStorage.getItem(nyckel)) {
      sessionStorage.setItem(nyckel, '1');
      try { fetch(API + 'besok-total'); } catch (e) {}
      try { fetch(API + 'besok-' + sida); } catch (e) {}
    }
  } catch (e) {}
  /* 🆕 unika besökare: 1 per besökare & dag (localStorage-datumvakt) */
  try {
    var dag = new Date().toISOString().slice(0, 10);
    var uk = 'mk-unik:' + sida;
    if (localStorage.getItem(uk) !== dag) {
      localStorage.setItem(uk, dag);
      try { fetch(API + 'unik-total'); } catch (e) {}
      try { fetch(API + 'unik-' + sida); } catch (e) {}
    }
  } catch (e) {}
  /* 🆕 installerade appar (PWA): en räkning per faktisk installation */
  window.addEventListener('appinstalled', function () {
    try { fetch(API + 'app-install-total'); } catch (e) {}
  });
})();

/* ============================================================
   ⚡ PRESTANDAPASSET (SPEC 253, ägarens order 2026-11-22:
   "bättre minneshantering, snabbare, energisnålare"):
   · Bilder NEDANFÖR vikningen lazy-laddas (hämtas först när
     de närmar sig skärmen = mindre data, mindre minne, mindre
     batteri). Bilder i synfältet rörs ALDRIG (ingen LCP-skada).
   · decoding=async på alla bilder: avkodningen blockerar
     aldrig texten (snabbare upplevd rendering).
   · preconnect till räknar-API:t: första räknaranropet slipper
     DNS+TLS-väntan.
   Körs EN gång per sida, rör aldrig layouten.
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_PERF_LOADED) return;
  window.__MK_PERF_LOADED = true;

  function passet() {
    var vh = window.innerHeight || 800;
    document.querySelectorAll('img').forEach(function (img) {
      if (!img.hasAttribute('decoding')) img.setAttribute('decoding', 'async');
      if (!img.hasAttribute('loading')) {
        var r;
        try { r = img.getBoundingClientRect(); } catch (e) { return; }
        if (r.top > vh * 1.2) img.setAttribute('loading', 'lazy');
      }
    });
    try {
      if (!document.querySelector('link[rel="preconnect"][href*="abacus"]')) {
        var l = document.createElement('link');
        l.rel = 'preconnect';
        l.href = 'https://abacus.jasoncameron.dev';
        document.head.appendChild(l);
      }
    } catch (e) {}
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', passet);
  else passet();
})();


/* ============================================================
   📸 GALLERI ↔ RECEPT-SYNKEN (SPEC 280, ägarorder 2026-11-28
   "bilder i galleriet ska kunna synkas med recepten"):
   bilder i json/galleri.json som kopplats till ett recept (fältet
   "recept", sätts i adminpanelen /bw-admin) visas automatiskt som
   ett "Ur galleriet"-kort på receptsidan. Klick → lightbox
   (assets/lightbox.js laddas först vid behov). Hittas inga
   kopplade bilder händer ingenting – noll kostnad för övriga.
   ============================================================ */
(function receptgalleri() {
  'use strict';
  var rot = window.__MK_ROT || window.__MK_ROOT || './';
  var vag = decodeURIComponent(location.pathname);
  var m = vag.match(/\/recept\/([^\/]+\/[^\/]+\.html)$/);
  if (!m || /MALL/i.test(m[1])) return;
  var mitt = m[1];
  fetch(rot + 'json/galleri.json', { cache: 'no-store' })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      var bilder = ((d && d.bilder) || []).filter(function (b) { return b.recept === mitt && b.src; });
      if (!bilder.length) return;
      var kort = document.createElement('div');
      kort.className = 'card no-print';
      kort.style.cssText = 'background:#fff;border-radius:16px;padding:16px 18px;margin:14px 0;' +
        'box-shadow:0 4px 16px rgba(0,0,0,.07);border-top:5px solid #8e44ad;';
      kort.innerHTML = '<h2 style="font-size:1.05rem;margin:0 0 10px;">📸 Ur galleriet</h2>' +
        '<div style="display:flex;flex-wrap:wrap;gap:10px;">' +
        bilder.map(function (b, i) {
          return '<img src="' + rot + b.src.replace(/"/g, '&quot;') + '" alt="' +
            String(b.text || 'Galleribild').replace(/"/g, '&quot;') + '" loading="lazy" data-gbi="' + i + '" ' +
            'style="width:clamp(90px,22vw,150px);height:clamp(90px,22vw,150px);object-fit:cover;' +
            'border-radius:11px;cursor:zoom-in;background:#efe9df;">';
        }).join('') +
        '</div><div style="font-size:.74rem;color:#a5967e;margin-top:8px;">Fler bilder i ' +
        '<a href="' + rot + 'galleri.html" style="color:#8e44ad;">galleriet</a>.</div>';
      var fot = document.querySelector('footer');
      if (fot && fot.parentNode) fot.parentNode.insertBefore(kort, fot);
      else document.body.appendChild(kort);
      kort.addEventListener('click', function (e) {
        var img = e.target && e.target.getAttribute && e.target.getAttribute('data-gbi');
        if (img === null || img === undefined) return;
        var oppna = function () {
          window.__MK_LIGHTBOX.open(bilder.map(function (b) { return { src: rot + b.src, text: b.text || '' }; }), +img);
        };
        if (window.__MK_LIGHTBOX) return oppna();
        var sc = document.createElement('script');
        sc.src = rot + 'assets/lightbox.js';
        sc.onload = oppna;
        document.head.appendChild(sc);
      });
    })
    .catch(function () {});
})();
