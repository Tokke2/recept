/* ============================================================
   tests/test_collection_paths.js – 📖 recept.html (samlingen)
   Egen flik för hela maträtter, tillbehör som egen kategori
   (kokt potatis/ris/pasta), sort-loopen utan oändlig loop,
   delbar maträtt-länk.
   Kör: node tests/test_collection_paths.js
   ============================================================ */
'use strict';
const fs = require('fs');
let fel = 0;
const krav = (namn, fakt) => {
  if (!fakt()) { console.error('  ✗ ' + namn); fel++; } else { console.log('  ✓ ' + namn); }
};

console.log('test_collection_paths.js');
const s = fs.readFileSync('recept.html', 'utf8');

/* 🍽️ hela maträtter = egen flik (samlingstabbar) */
krav('collectionbar finns (Recept/Maträtter-flikar)', () => /id="collectionbar"/.test(s));
krav('.collection-tab-stil finns', () => /\.collection-tab\s*\{/.test(s));
krav('setCollection() finns', () => /function setCollection\(/.test(s));
krav('buildCollectionTabs() anropas i buildTabs()', () => /buildCollectionTabs\(\);/.test(s));
krav('maträtt-länk delbar via ?c=matratter', () => /prm\.set\('c', 'matratter'\)/.test(s));
krav('maträtter filtreras som egen samling (arRatt)', () => /r\.arRatt/.test(s));
krav('maträtt-vyn döljer maskin-/kategorifiltren', () => /'fProt', 'fLatt', 'fVerif', 'tidFilter'/.test(s));

/* 🥔 tillbehör = egen kategori (kokt potatis, ris, pasta) */
krav('kategori tillbehor finns i KATEGORIER', () => /id:'tillbehor'/.test(s));
krav('"kokt ris" gissas som tillbehor', () => /\['kokt ris','tillbehor'\]/.test(s));
krav('"kokt potatis" gissas som tillbehor', () => /\['kokt potatis','tillbehor'\]/.test(s));
krav('"kokt pasta" gissas som tillbehor', () => /\['kokt pasta','tillbehor'\]/.test(s));
krav('tillbehor har egen kategorifärg', () => /tillbehor:'#8e6e53'/.test(s));

/* 🎲 slump-loopen måste DEKREMENTERA (annars oändlig loop) */
krav('slump-loopen använder i-- (ingen oändlig loop)',
  () => /sort === 'random'\) \{ for \(let i = list\.length - 1; i > 0; i--\)/.test(s));
krav('loopen använder INTE i++', () => !/sort === 'random'\) \{ for \(let i = list\.length - 1; i > 0; i\+\+\)/.test(s));

/* maträtter räknas inte som recept i statistiken */
krav('heroStats räknar recept och maträtter var för sig (plural anpassas: 1 maträtt)',
  () => /RECIPES\.length - dishCount/.test(s) && /dishCount === 1 \? "maträtt" : "maträtter"/.test(s));

/* kategorivyn grupperar recept (inte maträtter) under "Alla kategorier" */
krav('grupperad vy filtrerar bort maträtter', () => /filtered\.filter\(r => !r\.arRatt && r\.kat === k\.id\)/.test(s));

if (fel) { console.error(`\n${fel} fel i test_collection_paths.js`); process.exit(1); }
console.log('\n✅ test_collection_paths.js – alla krav passerade');
