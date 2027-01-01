/* ============================================================
   tests/test_machine_step_verification.js – 🧩 maskinstegs-
   verifieringen på pizzadeg-bakmaskin-4x250g.html
   Krav 18–24: program/tid per steg, exakt etikett `Timer OK`,
   timer-status (ingen uppmätt tid), datum 2026-07-05, KLAIF-steg 3
   är EJ verifierat, verifierad del tappar admin-knappen.
   Kör: node tests/test_machine_step_verification.js
   ============================================================ */
'use strict';
const fs = require('fs');
let fel = 0;
const krav = (namn, fakt) => {
  if (!fakt()) { console.error('  ✗ ' + namn); fel++; } else { console.log('  ✓ ' + namn); }
};

console.log('test_machine_step_verification.js');
const html = fs.readFileSync('recept/deg/pizzadeg-bakmaskin-4x250g.html', 'utf8');

/* recept:testad-meta */
const m = html.match(/<meta name="recept:testad" content="([^"]*)">/);
krav('recept:testad-metan finns', () => !!m);
const testad = m ? m[1] : '';

/* krav 19 + 20 + 22: Clatronic, program 8 Dough, 1:30 h, Timer OK, 2026-07-05 */
krav('Clatronic-posten finns (id clatronic-bba3774)', () => /clatronic-bba3774:/.test(testad));
krav('program 8 "Dough (Deg)" finns (krav 19)', () => /8\. Dough \(Deg\)/.test(testad));
krav('tiden 1:30 h finns (krav 19)', () => /1:30 h/.test(testad));
krav('exakt etikett `Timer OK` (krav 20)', () => /Timer OK/.test(testad));
krav('etiketten är timerstatus, inte uppmätt tid (krav 21)', () => !/uppmätt|mätt tid/i.test(testad));
krav('verifierad 2026-07-05 (krav 22)', () => /verifierad 2026-07-05/.test(testad));

/* krav 23: KLAIF-steg 3 (gräddning) är EJ verifierad */
krav('KLAIF-steg 3 har INGEN verifieringspost (krav 23)', () => !/klaif-pizzaugn:/.test(testad));
krav('KLAIF-steg 3 finns fortfarande i recept:maskiner (metadata)',
  () => /Gräddning: KLAIF Pizzaugn/.test(html));

/* krav 24: verifierad del tappar admin-knappen */
const mm = fs.readFileSync('assets/maskinmatch.js', 'utf8');
krav('verifierad maskindel rensar ✅-knappen (krav 24)',
  () => /delKlar && box\)\s*box\.querySelectorAll\('\.mk-verifdel'\)\.forEach/.test(mm));
krav('knappen "✅ Verifiera denna maskindel" finns för overifierade delar',
  () => /Verifiera denna maskindel/.test(mm));
krav('grön ruta "Admin har verifierat i denna maskin" renderas',
  () => /Admin har verifierat i denna maskin/.test(mm));

/* Ny vattenmängd är inte provad; maskinprogrammets tidigare verifiering bevaras separat. */
krav('350 g-varianten är inte markerad som färdigverifierat recept', () => !/<meta name="recept:verifierad"/.test(html));

if (fel) { console.error(`\n${fel} fel i test_machine_step_verification.js`); process.exit(1); }
console.log('\n✅ test_machine_step_verification.js – alla krav passerade');
