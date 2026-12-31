/* 🧪 jsdom-beteendetest RUNDA 10 (ägarorder 2026-12-29):
   1. 📏 "Ej sida fast ner/upp endast" – kockläget ALDRIG vågrät:
      overflow-x:hidden på #cmLista + långa ingrediensrader BRYTS om
      (min-width:0 + overflow-wrap) i stället för att trycka ut sidan.
   2. 👆 "Kunna välja bort maskin via att klicka på den" – klick på redan
      vald maskin = ta bort valet (anpassningskortet försvinner, ✓-markering
      tas bort från alla knappar).
   Kör: node test_runda10_beteende.js */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('jsdom');

const ROT = path.join(__dirname, '..');
const GROT = 'recept/tillbehor/risgrynsgrot-i-bakmaskin-allt-kokat-med.html';
let FEL = 0;
function krav(namn, ok, extra) {
  console.log((ok ? '  ✓ ' : '  ✗ ') + namn + (ok ? '' : ' – ' + (extra || '')));
  if (!ok) FEL++;
}
const vanta = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  console.log('test_runda10_beteende.js (jsdom)');

  const html = fs.readFileSync(path.join(ROT, GROT), 'utf8');
  const dom = new JSDOM(html, {
    url: 'https://tokke2.github.io/recept/' + GROT + '?kock=1',
    runScripts: 'outside-only',
    pretendToBeVisual: true
  });
  const w = dom.window;
  let loadFel = null;
  try { w.eval(fs.readFileSync(path.join(ROT, 'assets/recept.js'), 'utf8')); } catch (e) { loadFel = e; }
  await vanta(700);
  const ov = [...w.document.body.children].find(el =>
    el.tagName === 'DIV' && el.className === 'no-print' && el.innerHTML.length > 5000);

  krav('kockläget öppnar utan fel (regression)', !!ov && !loadFel,
    'overlay=' + !!ov + ' · fel=' + (loadFel && loadFel.message));

  /* ── 1) NER/UPP ENDAST ── */
  const css = w.document.getElementById('mk-cm-css');
  krav('1a: skydds-CSS:n injicerad (#mk-cm-css)', !!css);
  krav('1b: #cmLista har overflow-x:hidden (aldrig vågrät pan/scrollbar)',
    !!css && css.textContent.indexOf('#cmLista{overflow-x:hidden!important;') !== -1,
    css && css.textContent.slice(0, 80));
  krav('1c: tabeller/celler i listan bryts om (white-space:normal + break-word)',
    !!css && css.textContent.indexOf('word-break:break-word') !== -1 &&
    css.textContent.indexOf('white-space:normal') !== -1);
  const ingLi = ov.querySelector('#cmLista .cmMatt');
  krav('1d: ingrediensradens label har min-width:0 (namnet bryts om, trycker ej ut listan)',
    !!ingLi && (ingLi.closest('label').getAttribute('style') || '').indexOf('min-width:0') !== -1,
    ingLi && ingLi.closest('label').getAttribute('style'));
  krav('1e: ingrediensnamnet har overflow-wrap:break-word',
    !!ingLi && (ingLi.nextElementSibling || ingLi.parentElement.querySelector('b') || {}).getAttribute &&
    (ingLi.closest('label').querySelector('span').getAttribute('style') || '').indexOf('overflow-wrap:break-word') !== -1);
  krav('1f: mängden kan brytas inom skärmen',
    !!ingLi && !!(ingLi.closest('li').querySelector('b')) &&
    (ingLi.closest('li').querySelector('b').getAttribute('style') || '').indexOf('overflow-wrap:anywhere') !== -1);

  /* ── 2) VÄLJA BORT MASKIN VIA KLICK ── */
  const msk = () => [...ov.querySelectorAll('.cmMsk')];
  const tefal = () => msk().find(x => x.textContent.indexOf('Tefal Pain & Delices') !== -1);
  krav('2a: Tefal-alternativet finns i maskinvalet', !!tefal(),
    JSON.stringify(msk().map(x => x.textContent)));
  tefal().click();
  await vanta(150);
  krav('2b: Tefal markerad och kopplad till receptets uttryckliga alternativ',
    tefal().getAttribute('aria-pressed') === 'true' &&
    [...ov.querySelectorAll('.cmStegMaskin')].filter(x => x.dataset.m === tefal().dataset.m).some(x => x.getAttribute('aria-pressed') === 'true'));
  const assoc = () => [...ov.querySelectorAll('.cmStegMaskin')].find(x => x.dataset.m === tefal().dataset.m && x.getAttribute('aria-pressed') === 'false');
  if (assoc()) assoc().click();
  krav('2c: manuell koppling visar rätt programuppgift', !!ov.querySelector('.cmKoppladInfo') && ov.querySelector('.cmKoppladInfo').textContent.includes('Tefal'));
  const anpassning = ov.querySelector('.cmKoppladInfo');
  krav('2i: programrutan har mörk text på ljus bakgrund', !!anpassning && anpassning.style.color === 'rgb(36, 56, 75)');
  tefal().click();
  krav('2d: andra klicket avmarkerar och tar bort kopplingen',
    msk().every(x => x.getAttribute('aria-pressed') === 'false') && !ov.querySelector('.cmKoppladInfo'));
  krav('2e: inget maskinval kvar i permanent lagring', w.localStorage.getItem('mk-maskin-valj') === null);
  const prim = () => msk().find(x => x.getAttribute('data-kind') === 'prim');
  prim().click();
  krav('2g: originalmaskinen kan väljas', prim().getAttribute('aria-pressed') === 'true');
  prim().click();
  krav('2h: originalmaskinen kan också avmarkeras', msk().every(x => x.getAttribute('aria-pressed') === 'false'));
  tefal().click();
  krav('2f: valet kan sättas igen efter borttag', tefal().getAttribute('aria-pressed') === 'true');
  krav('2j: maskinvalssteget innehåller inget programkort', !ov.querySelector('.cmMsk').closest('.cmKort').querySelector('.cmKoppladInfo'));
  const toolbar = ov.querySelector('#cmFontM').parentElement;
  krav('1g: verktygsraden får brytas på smala skärmar', toolbar.style.flexWrap === 'wrap');
  // Sparad avmarkering överlever en ny sidladdning.
  const reload = new JSDOM(html, { url: 'https://tokke2.github.io/recept/' + GROT + '?kock=1', runScripts: 'outside-only', pretendToBeVisual: true });
  reload.window.localStorage.setItem('mk-maskin-valj', '__ingen__');
  reload.window.fetch = () => Promise.resolve({ok:true, json: () => Promise.resolve({tider: {}})});
  reload.window.eval(fs.readFileSync(path.join(ROT, 'assets/recept.js'), 'utf8'));
  await vanta(700);
  const reloadButtons = [...reload.window.document.querySelectorAll('.cmMsk')];
  krav('2k: avmarkering överlever omladdning', reloadButtons.length > 0 && reloadButtons.every(x => x.getAttribute('aria-pressed') === 'false'));
  reload.window.close();

  const medTid = new JSDOM(html, { url: 'https://tokke2.github.io/recept/' + GROT + '?kock=1', runScripts: 'outside-only', pretendToBeVisual: true });
  medTid.window.fetch = () => Promise.resolve({ok:true, json: () => Promise.resolve({tider: {
    'risgrynsgrot-i-bakmaskin-allt-kokat-med.html': {'clatronic bba 3774': 65, 'tefal pain & delices pf240e': 42}
  }})});
  medTid.window.eval(fs.readFileSync(path.join(ROT, 'assets/recept.js'), 'utf8'));
  await vanta(700);
  const tknapp = [...medTid.window.document.querySelectorAll('.cmMsk')].find(x => x.getAttribute('data-m') === 'Tefal Pain & Delices PF240E');
  tknapp.click();
  const koppling = [...medTid.window.document.querySelectorAll('.cmStegMaskin')].find(x=>x.dataset.m === tknapp.dataset.m);
  koppling.click();
  const tider = [...medTid.window.document.querySelectorAll('.cmEgenTid')].map(x => x.textContent);
  krav('2l: alternativmaskinens testade tid visas på dess anpassade steg', tider.some(x => x.includes('42 min') && x.includes('Tefal Pain & Delices PF240E')), JSON.stringify(tider));
  krav('2m: originalmaskinens tid visas inte som alternativmaskinens tid', !tider.some(x => x.includes('65 min') && x.includes('Tefal Pain & Delices PF240E')));
  medTid.window.close();
  console.log();
  if (FEL) { console.log('❌ %d fel i test_runda10_beteende.js', FEL); process.exit(1); }
  console.log('✅ runda 10: ner/upp endast + välja bort maskin via klick');
  process.exit(0);
})().catch(e => { console.error('TESTKRASCH:', e); process.exit(1); });
