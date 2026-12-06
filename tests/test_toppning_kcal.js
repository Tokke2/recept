/* ============================================================
   tests/test_toppning_kcal.js – 🍕 toppningsvarianter med kcal
   (användarens order: "i variant ska man kunna göra pizzatoppning,
   så man kan se total kcal för deg + toppning 1,2,3,4,5,6")
   Kör: node tests/test_toppning_kcal.js
   ============================================================ */
'use strict';
const fs = require('fs');
let fel = 0;
const krav = (namn, fakt) => {
  if (!fakt()) { console.error('  ✗ ' + namn); fel++; } else { console.log('  ✓ ' + namn); }
};

console.log('test_toppning_kcal.js');
const v = JSON.parse(fs.readFileSync('json/varianter.json', 'utf8'));
const NYCKEL = 'recept/deg/pizzadeg-i-bakmaskin-4-250-g-utan-protein.html';
const topp = v.varianter[NYCKEL] || [];

krav('6 toppningsvarianter finns (1–6)', () => topp.length === 6);
krav('alla har namn + beskrivning', () => topp.every(t => t.namn && t.beskrivning));
krav('alla har ingrediensrader', () => topp.every(t => Array.isArray(t.ingredienser) && t.ingredienser.length >= 2));

/* mängdformatet "N g namn" måste gå att tolka (delaRad-mönstret) */
const RE = /^((?:[\d.,\/½¼¾]+)\s*(?:g|kg|ml|msk|tsk|krm|st)?\.?)\s+(.+)$/i;
krav('alla toppningsrader har mängd + namn',
  () => topp.every(t => t.ingredienser.every(r => RE.test(r.trim()))));

/* kcal-räknaren finns i varianter.js och är ärlig */
const src = fs.readFileSync('assets/varianter.js', 'utf8');
krav('variant-kcal-räknaren finns (deg + toppning)', () => /variantKcal/.test(src));
krav('deg + toppning summeras', () => /deg ≈.*toppning|k\.deg \|\| 0\)? \+/.test(src) || /toppning ≈/.test(src));
krav('kcal/portion visas', () => /kcal\/portion/.test(src));
krav('ärlighetsmärkning "ungefärligt" finns', () => /ungefärligt – bara ingredienser som finns i databasen/.test(src));

/* toppningsvarorna finns i ingrediensdatabasen så kcal kan räknas */
const db = JSON.parse(fs.readFileSync('json/ingredienser.json', 'utf8')).ingredienser;
const alla = [];
db.forEach(d => { alla.push(d.namn.toLowerCase()); (d.alias || []).forEach(a => alla.push(a.toLowerCase())); });
const viktiga = ['pepperoni', 'pizzasalami', 'rökt skinka', 'hushållsost', 'gouda', 'passerade tomater', 'olivolja', 'nötfärs', 'zucchini', 'krossad ananas'];
const gjorda = viktiga.filter(x => alla.some(n => n.includes(x)));
krav(`toppningsvaror i databasen: ${gjorda.length}/${viktiga.length}`, () => gjorda.length >= 8);

/* receptsidan läser metan för portioner (kcal/portion) */
const html = fs.readFileSync('recept/deg/pizzadeg-i-bakmaskin-4-250-g-utan-protein.html', 'utf8');
krav('receptet har portioner-meta (för kcal/portion)', () => /name="recept:portioner"/.test(html));
krav('receptet har ingredienskort (grundreceptets deg-kcal)',
  () => /ingrediens/i.test((html.match(/<h2>[^<]*<\/h2>/g) || []).join(' ')));

if (fel) { console.error(`\n${fel} fel i test_toppning_kcal.js`); process.exit(1); }
console.log('\n✅ test_toppning_kcal.js – alla krav passerade');
