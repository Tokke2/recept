// tests/test_kock_maskinval_meta.js
// 🔧 MASKINVAL i kockläget (ägarens order 2026-12-24): funktionell test
// av meta-parsern i recept.js (MK_META) mot tre verkliga metaformat.
// Kör: node tests/test_kock_maskinval_meta.js
'use strict';
const fs = require('fs');
let fel = 0;
function krav(namn, ok, extra) {
  console.log((ok ? '  ✓ ' : '  ✗ ') + namn + (ok ? '' : (' – ' + (extra || ''))));
  if (!ok) fel++;
}

const src = fs.readFileSync('assets/recept.js', 'utf8');
const m = src.match(/var MK_META = \(function \(\) \{[\s\S]*?return \{ prim: prim, alt: alt \};\s*\}\)\(\);/);
krav('MK_META-parsern finns i recept.js', !!m);

function parse(meta) {
  global.document = { querySelector: () => ({ content: meta }) };
  return eval(m[0].replace(/^var MK_META = /, ''));
}

// 1) risgrynsgröt: Steg 2 + Alternativ
const r1 = parse('Steg 2: Clatronic BBA 3774 · 9 Jam · 1:05 h | Alternativ: Tefal Pain & Delices PF240E · 15. Gröt (Porridge) 0:45 h (programmets max, ställbart – ej timer) – en körning räcker men rör om EN gång vid ~20 min');
krav('gröt: primär = Clatronic BBA 3774 · "9 Jam · 1:05 h"',
     r1.prim.length === 1 && r1.prim[0].namn === 'Clatronic BBA 3774' && r1.prim[0].info.indexOf('9 Jam') === 0,
     JSON.stringify(r1.prim));
krav('gröt: alternativ = Tefal · "15. Gröt (Porridge) 0:45 h …"',
     r1.alt.length === 1 && r1.alt[0].namn === 'Tefal Pain & Delices PF240E' && r1.alt[0].info.indexOf('15. Gröt (Porridge) 0:45 h') === 0,
     JSON.stringify(r1.alt));

// 2) pizzadeg: rubrik-prefix (Deg & jäsning:) + dedup + alternativ
/* .content är ENTITETSAVKODAT i webbläsaren (&amp; → &) */
const r2 = parse('Deg & jäsning: Clatronic BBA 3774 · 8. Dough 1:30 h | Gräddning: KLAIF Pizzaugn · max värme 60–120 sek | Alternativ: Tefal Pain & Delices PF240E · 11. Jästa degar 1:09 h');
krav('pizza: 2 primära (Clatronic + KLAIF), rubrik-prefixet strippat',
     r2.prim.length === 2 && r2.prim[0].namn === 'Clatronic BBA 3774' && r2.prim[1].namn === 'KLAIF Pizzaugn',
     JSON.stringify(r2.prim));
krav('pizza: alternativ = Tefal · "11. Jästa degar 1:09 h"',
     r2.alt.length === 1 && r2.alt[0].namn === 'Tefal Pain & Delices PF240E',
     JSON.stringify(r2.alt));
krav('pizza: maskinnamnet med & bevaras som text (escM skyddar visning)', r2.alt[0] && r2.alt[0].namn.indexOf('&') !== -1,
     r2.alt[0] && r2.alt[0].namn);

// 3) pajdeg: primär + alternativ + primär (dedupe behåller ordningen)
const r3 = parse('Steg 1: Clatronic BBA 3774 · 10. Cake (Kaka) 6 min | Alternativ: Tefal Pain & Delices PF240E · 12. Pasta & pajdeg 0:15 h (knådar pajdegen – bakar ej) | Steg 5: COSORI CAF-TF101S (Dual Blaze TwinFry) · Air Fry 20 min @ 200°C (120–205°C, 1–60 min)');
krav('paj: 2 primära i ordning (Clatronic, COSORI)', r3.prim.length === 2 && r3.prim[1].namn.indexOf('COSORI') === 0, JSON.stringify(r3.prim));
krav('paj: 1 alternativ (Tefal)', r3.alt.length === 1 && r3.alt[0].namn.indexOf('Tefal') === 0);

// 4) tom meta
const r4 = parse('');
krav('tom meta → inga maskiner', r4.prim.length === 0 && r4.alt.length === 0);

console.log();
if (fel) { console.log('❌ test_kock_maskinval_meta.js: %d fel', fel); process.exit(1); }
console.log('✅ test_kock_maskinval_meta.js – meta-parsern klarar alla 3 format');
