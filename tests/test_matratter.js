/* ============================================================
   tests/test_matratter.js – 🍽️ matratter.html (byggaren & delar)
   Sökvägslösning (bart filnamn slås upp i recept-index),
   riktiga receptnamn ur metan (rNamn-buggfix), V2-polish.
   Kör: node tests/test_matratter.js
   ============================================================ */
'use strict';
const fs = require('fs');
let fel = 0;
const krav = (namn, fakt) => {
  if (!fakt()) { console.error('  ✗ ' + namn); fel++; } else { console.log('  ✓ ' + namn); }
};

console.log('test_matratter.js');
const s = fs.readFileSync('matratter.html', 'utf8');

/* 🔗 sökvägslösning – kanoniska sökvägar + bart filnamn funkar */
krav('normRecipePath finns', () => /function normRecipePath\(/.test(s));
krav('canonicalRecipeFile slår upp bart filnamn i RECEPT', () => /function canonicalRecipeFile\(/.test(s) && /RECEPT\.filter\(x => normRecipePath\(x\.fil\)\.split\('\('\)/.test(s) || /split\('\/'\)\.pop\(\) === base/.test(s));
krav('findRecipe används av både redigering och lista', () => /findRecipe\(d\.fil\)/.test(s));
krav('recipeHref URL-kodar kategorisökvägar', () => /map\(encodeURIComponent\)/.test(s));

/* 🏷️ rNamn-buggfixen: receptnamn ur metan, INTE odefinierad variabel */
krav('rNamn definieras (buggfix – annars ReferenceError → tom dropdown)',
  () => /const rNamn = namnEl \? namnEl\.getAttribute\('content'\)/.test(s));
krav('ingen odefinierad rNamn-referens kvar',
  () => !/return \{ namn: rNamn/.test(s.replace(/const rNamn = namnEl \? namnEl\.getAttribute\('content'\)[^;]*;[\s\S]*?return \{ namn: rNamn/, 'FIXAD')));
krav('recept:namn-metan läses i receptPerGram', () => /meta\[name="recept:namn"\]/.test(s));

/* maträttsdelar pekar på kanoniska sökvägar (ris under tillbehor) */
const mj = JSON.parse(fs.readFileSync('json/matratter.json', 'utf8'));
krav('maträttsdelar använder kategorisökvägar (tillbehor/…)',
  () => mj.ratter.every(r => r.delar.every(d => /^(ing:|fri:|varmratt\/|tillbehor\/|recept\/)/.test(d.fil))));
krav('ratter-sidan renderas av ratt.js (ratt:delar-meta)',
  () => /ratt:delar/.test(s) && /site\.js/.test(s));

/* 🎨 V2-polish + redigeringsfunktioner */
krav('V2-polish finns (header-gradient + mobil)', () => /V2-POLISH/.test(s) && /@media \(max-width: 640px\)/.test(s));
krav('fullbredd men centrerat', () => /min\(1460px, 95vw\)/.test(s));
krav('✏️ Redigera-knapp på varje maträtt', () => /redigeraRatt\(/.test(s));
krav('🔧 Skapa om sidan vid 404', () => /skapaOmSida/.test(s) && /kollaSidor/.test(s));
krav('egen raderingsdialog (inte confirm)', () => /Ta bort/.test(s) && /tb-ja/.test(s));
krav('⚡ direktöppning via SW-cache', () => /cachaDirekt/.test(s));

/* sparningen respekterar formatet json/matratter.json */
krav('sparar i json/matratter.json', () => /json\/matratter\.json/.test(s));
krav('egna sidor i ratter/-mappen', () => /ratter\/' \+ post\.id \+ '\.html/.test(s) || /ratter\/\$\{r\.id\}\.html/.test(s));

if (fel) { console.error(`\n${fel} fel i test_matratter.js`); process.exit(1); }
console.log('\n✅ test_matratter.js – alla krav passerade');
