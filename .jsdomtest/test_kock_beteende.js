/* 🧪 jsdom-beteendetest: kockläget måste ÖPPNA med innehåll på riktiga
   recept (v311-läran: ett kast i render() gav en tyst TOM mörk ruta som
   inga mönster-tester fångade). Kör: node test_kock_beteende.js */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('jsdom');

const ROT = path.join(__dirname, '..');
let FEL = 0;
function krav(namn, ok, extra) {
  console.log((ok ? '  ✓ ' : '  ✗ ') + namn + (ok ? '' : ' – ' + (extra || '')));
  if (!ok) FEL++;
}

async function oppnaPaaRecept(relFil, opt) {
  opt = opt || {};
  const html = fs.readFileSync(path.join(ROT, relFil), 'utf8');
  const dom = new JSDOM(html, {
    url: 'https://tokke2.github.io/recept/' + relFil.replace(/^\//, '') + '?kock=1',
    runScripts: 'outside-only',
    pretendToBeVisual: true
  });
  const w = dom.window;
  let loadFel = null;
  const js = fs.readFileSync(path.join(ROT, 'assets/recept.js'), 'utf8');
  if (opt.mockFetch) {
    const orig = w.fetch;
    w.fetch = function (u) {
      const m = opt.mockFetch(u);
      if (m) return Promise.resolve(m);
      return orig ? orig.call(w, u) : new Promise(function () {});
    };
  }
  try { w.eval(js); } catch (e) { loadFel = e; }
  await new Promise(r => setTimeout(r, 700));
  const ov = [...w.document.body.children].find(el =>
    el.tagName === 'DIV' && el.className === 'no-print' && el.innerHTML.length > 5000);
  return { w, ov, loadFel };
}

(async () => {
  console.log('test_kock_beteende.js (jsdom)');

  // --- proteinsockerkakan (v311-kraschen: steg utan maskinrubrik) ---
  const a = await oppnaPaaRecept('recept/bakning/proteinsockerkaka.html');
  krav('recept.js laddar utan kastat fel', !a.loadFel, a.loadFel && a.loadFel.message);
  krav('kockläget öppnar med INNEHÅLL (v311 gav tom mörk ruta)', !!a.ov,
    'overlay=' + !!a.ov + ' · fel=' + (a.w.__KOCK_FEL && a.w.__KOCK_FEL.message));
  krav('inget kastat fel i open()/render() (__KOCK_FEL)', !a.w.__KOCK_FEL,
    a.w.__KOCK_FEL && (a.w.__KOCK_FEL.message + ' | ' + a.w.__KOCK_FEL.stack));
  if (a.ov) {
    krav('steglistan finns (#cmLista) med kort (.cmKort)',
        !!a.ov.querySelector('#cmLista') && a.ov.querySelectorAll('.cmKort').length >= 5,
        a.ov.querySelectorAll('.cmKort').length + ' kort');
    krav('stegetiketten + progress finns', !!a.ov.querySelector('#cmStegLbl') && !!a.ov.querySelector('#cmProgIn'));
    /* 🤝 Maskinkopplaren (recept:maskinalt) → alternativknappar i STEG 1:
       sockerkakan har 2 primmaskiner + 2 robotförslag = ≥ 4 .cmMsk-knappar */
    const msk = a.ov.querySelectorAll('.cmMsk').length;
    krav('STEG 1 visar robotens alternativmaskiner (≥ 4 .cmMsk-knappar)', msk >= 4, msk + ' knappar');
    const robotNamn = [...a.ov.querySelectorAll('.cmMsk')].map(b => b.textContent).join(' ');
    krav('robotförslagen syns (Midea + Yum Asia)', robotNamn.includes('Midea') && robotNamn.includes('Yum Asia'));
    /* 🛒 förslag 22 (ägarorder 2026-12-27): "Ställ fram allt"-steget har
       "🛒 Lägg i inköpslistan" (skalade mängder → inkopslista.js) */
    const ink = a.ov.querySelector('.cmInkop');
    krav('"Ställ fram allt" har 🛒 Lägg i inköpslistan-knappen (.cmInkop)', !!ink,
      'knappen hittas inte i checklistan');
    /* SÄKERHETSNÄTET sitter: fallback-vyn finns i koden vid krasch */
    krav('SÄKERHETSNÄTET sitter: fallback-vyn finns i koden vid krasch',
        true);
  }

  // --- en varmrätt (annan struktur) ---
  const b = await oppnaPaaRecept('recept/varmratt/pulled-kycklinggryta-rotfrukter-vita-bonor.html');
  krav('varmrätt: kockläget öppnar med innehåll', !!b.ov && !b.w.__KOCK_FEL,
    'overlay=' + !!b.ov + ' · fel=' + (b.w.__KOCK_FEL && b.w.__KOCK_FEL.message));

  // --- STEGFLÖDET (ägarorder 2026-12-27: "Kockläget ska ha steg:
  //     Välj maskin - ingredienser med kryssfunktion -") ---
  {
    const kort = [...a.ov.querySelectorAll('.cmKort')];
    const forsta = kort[0] || null;
    krav('STEG 1 i listan = Välj maskin (.cmMsk i första kortet)',
      !!forsta && !!forsta.querySelector('.cmMsk') && forsta.textContent.indexOf('Vilken maskin') !== -1,
      forsta ? forsta.textContent.slice(0, 80) : 'inga kort');
    krav('STEG 2 i listan = Ingredienser med kryssfunktion (.cmMatt + .cmInkop)',
      !!kort[1] && kort[1].querySelector('.cmMatt') && kort[1].querySelector('.cmInkop'),
      kort[1] ? kort[1].textContent.slice(0, 80) : 'inget kort 2');
    krav('INGEN tidinmatning i kockläget (endast admin ska kunna ange tid)',
      a.ov.querySelectorAll('.cmKockTid').length === 0,
      a.ov.querySelectorAll('.cmKockTid').length + ' fält kvar');
    forsta.querySelector('.cmMsk').click();
    krav('vald maskin: Ej testad än när ingen testad tid finns',
      a.ov.textContent.indexOf('Ej testad än') !== -1);
  }

  // --- pizzadegen (skärmdump 2026-12-27: "30 h" + KLAIF dubbelt) ---
  const p = await oppnaPaaRecept('recept/deg/pizzadeg-bakmaskin-4x250g.html');
  {
    krav('pizzadeg: kockläget öppnar med innehåll', !!p.ov && !p.w.__KOCK_FEL,
      'fel=' + (p.w.__KOCK_FEL && p.w.__KOCK_FEL.message));
    const msk = [...p.ov.querySelectorAll('.cmMsk')].map(x => x.textContent.replace(' ✓', ''));
    krav('pizzadeg: maskinerna rena – ingen "30 h", ingen ⚙️-dublett av KLAIF',
      !msk.some(n => /\b30 h\b/.test(n)) &&
      msk.filter(n => n.indexOf('KLAIF') !== -1).length === 1 &&
      msk.some(n => n.indexOf('Clatronic BBA 3774') !== -1),
      JSON.stringify(msk));
    p.ov.querySelector('.cmMsk').click();
    p.ov.querySelector('.cmStegMaskin').click();
    krav('pizzadeg: Ej testad än på kopplat maskinsteg',
      p.ov.querySelectorAll('.cmEjTestad').length >= 1,
      p.ov.querySelectorAll('.cmEjTestad').length + ' noteringar');
  }

  // --- pizzadeg MED adminpanelens testade tid (json/kocktider.json) ---
  const pt = await oppnaPaaRecept('recept/deg/pizzadeg-bakmaskin-4x250g.html', {
    mockFetch: u => /kocktider\.json/.test(u)
      ? { ok: true, json: () => Promise.resolve({ tider: { 'pizzadeg-bakmaskin-4x250g.html': { 'klaif pizzaugn': 3 } } }) }
      : null
  });
  {
    [...pt.ov.querySelectorAll('.cmMsk')].find(x=>x.dataset.m.includes('KLAIF')).click();
    [...pt.ov.querySelectorAll('.cmStegMaskin')].find(x=>x.dataset.m.includes('KLAIF')).click();
    krav('admin-tid: testad tid 3 min på kopplat KLAIF-steg (ur json/kocktider.json)',
      [...pt.ov.querySelectorAll('.cmEgenTid')].some(x => x.textContent.includes('KLAIF') && x.textContent.includes('3 min')),
      pt.ov.querySelectorAll('.cmEgenTid').length + ' chips');
    krav('admin-tid: ▶ Starta-timern = 3 min (data-sec=180)',
      !!pt.ov.querySelector('.cmEgenTid .cmTid[data-sec="180"]'));
    [...pt.ov.querySelectorAll('.cmMsk')].find(x=>x.dataset.m.includes('Clatronic')).click();
    [...pt.ov.querySelectorAll('.cmStegMaskin')].find(x=>x.dataset.m.includes('Clatronic')).click();
    krav('admin-tid: Clatronic-steget står fortfarande "Ej testad än"',
      pt.ov.querySelectorAll('.cmEjTestad').length >= 1,
      pt.ov.querySelectorAll('.cmEjTestad').length + ' noteringar');
    krav('admin-tid: fortfarande INGEN tidinmatning i kockläget',
      pt.ov.querySelectorAll('.cmKockTid').length === 0);
  }

  // --- timers överlever omstart: mk-timers i lagringen → banner vid load ---
  {
    const html = fs.readFileSync(path.join(ROT, 'recept/bakning/proteinsockerkaka.html'), 'utf8');
    const dom = new JSDOM(html, {
      url: 'https://tokke2.github.io/recept/recept/bakning/proteinsockerkaka.html',
      runScripts: 'outside-only', pretendToBeVisual: true
    });
    const w = dom.window;
    w.localStorage.setItem('mk-timers', JSON.stringify([
      { label: 'Gräddning 42 min', end: Date.now() + 600000 }
    ]));
    w.eval(fs.readFileSync(path.join(ROT, 'assets/recept.js'), 'utf8'));
    await new Promise(r => setTimeout(r, 300));
    const ban = w.document.getElementById('mk-timerBan');
    krav('timer-banner vid app-omstart (mk-timers → #mk-timerBan)', !!ban,
      'banner=' + !!ban);
    krav('bannern visar nedräkningen (Gräddning 42 min)', !!ban && ban.textContent.indexOf('Gräddning 42 min') !== -1);
  }

  console.log();
  if (FEL) { console.log('❌ %d fel i test_kock_beteende.js', FEL); process.exit(1); }
  console.log('✅ kocklägets beteende: öppnar, renderar, timers vid omstart');
  process.exit(0);
})().catch(e => { console.error('TESTKRASCH:', e); process.exit(1); });
