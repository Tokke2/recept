/* ============================================================
   tests/test_responsive.js – 📱🖥️ skärmanpassning (dator/padda/mobil)
   Padda-nivå (641–1199px) på startsidan, receptsamlingen, maträtter
   + global recept/maträtt-nivå i site.js; jämnhöjda kort; tabeller
   som skrollar i kortet på mobil; taco-flaggan för maträttsdelar.
   Kör: node tests/test_responsive.js
   ============================================================ */
'use strict';
const fs = require('fs');
let fel = 0;
const krav = (namn, fakt) => {
  if (!fakt()) { console.error('  ✗ ' + namn); fel++; } else { console.log('  ✓ ' + namn); }
};
const PADDA = /@media \(min-width:641px\) and \(max-width:1199px\)/;

console.log('test_responsive.js');

/* recept.html – samlingen */
const rec = fs.readFileSync('recept.html', 'utf8');
krav('recept.html har padda-nivå (641–1199px)', () => PADDA.test(rec));
krav('recept.html: kort-beskrivningar line-clamp:3 (jämnhöjda kort)',
  () => /\.rcard \.desc \{ display:-webkit-box; -webkit-line-clamp:3/.test(rec));
krav('recept.html: padda-grid med minmax(235px,1fr)', () => /repeat\(auto-fill,minmax\(235px,1fr\)\)/.test(rec));
krav('recept.html: min-height 44px på val på padda', () => /min-height: 44px/.test(rec));
krav('recept.html: mobil-nivå finns kvar', () => /@media \(max-width: 640px\)/.test(rec));

/* site.js – global nivå för recept- + maträttssidor */
const site = fs.readFileSync('assets/site.js', 'utf8');
krav('site.js: skärmanpassnings-IIFE finns (skarmvag)', () => /function skarmvag\(\)/.test(site));
krav('site.js: gäller recept- OCH maträttssidor (meta-vakt)',
  () => /meta\[name="recept:namn"\], meta\[name="ratt:namn"\]/.test(site));
krav('site.js: dator-nivå ≥1200px (1040px läsvinkel)', () => /@media \(min-width:1200px\)\{'[^']*'body\{max-width:1040px/.test(site));
krav('site.js: padda-nivå 641–1199px', () => /@media \(min-width:641px\) and \(max-width:1199px\)/.test(site));
krav('site.js: mobil – tabeller skrollar i kortet (overflow-x:auto)',
  () => /overflow-x:auto;-webkit-overflow-scrolling:touch/.test(site));
krav('site.js: mobil – stora träffytor (min-height 40px)', () => /min-height:40px;min-width:40px/.test(site));
krav('site.js: stilen sätts bara en gång (id-vakt)', () => /mk-skarm-style/.test(site));

/* matratter.html + index.html – padda-nivå */
krav('matratter.html har padda-nivå', () => PADDA.test(fs.readFileSync('matratter.html', 'utf8')));
const ix = fs.readFileSync('index.html', 'utf8');
krav('index.html har padda-nivå', () => PADDA.test(ix));
krav('index.html: padda-hero 56px', () => /\.hero \{ padding: 56px 24px 100px; \}/.test(ix));

/* 🥫 taco-flaggan (godkänd av ägaren) – maträttsdelar blir valbara */
const db = JSON.parse(fs.readFileSync('json/ingredienser.json', 'utf8')).ingredienser;
const taco = db.find(d => d.id === 'taco-sauce-hot');
krav('Taco Sauce Hot har mat:true (ägarens godkännande)', () => !!taco && taco.mat === true);
krav('näringen oförändrad (34 kcal, 1,4 prot – bara flaggan tillagd)',
  () => !!taco && taco.kcal === 34 && taco.protein === 1.4 && taco.kolhydrat === 5.8 && taco.fett === 0);
krav('matratter.html läser mat-flaggan (ing:-delar)', () => /d\.mat/.test(fs.readFileSync('matratter.html', 'utf8')));

/* 🔗 inga trasiga relativa receptlänkar (Se även-korten) */
const idx = JSON.parse(fs.readFileSync('json/recept-index.json', 'utf8')).recept;
const path = require('path');
let trasiga = 0;
idx.forEach(r => {
  const kat = r.fil.split('/')[0];
  const html = fs.readFileSync(path.join('recept', r.fil), 'utf8');
  const re = /href="([^"]+\.html)"/g;
  let m;
  while ((m = re.exec(html))) {
    const href = decodeURIComponent(m[1]);
    if (href.startsWith('http') || href.startsWith('../') || href.startsWith('#') || href.startsWith('/')) continue;
    if (!fs.existsSync(path.join('recept', kat, decodeURIComponent(m[1])))) trasiga++;
  }
});
krav('0 trasiga relativa länkar på receptsidorna (var 104)', () => trasiga === 0);

if (fel) { console.error(`\n${fel} fel i test_responsive.js`); process.exit(1); }
console.log('\n✅ test_responsive.js – alla krav passerade');
