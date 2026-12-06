/* ============================================================
   tests/test_redigering_navigering.js – ✏️ redigering + navigation
   (användarens order: "när man redigerar ett recept ska ej
   tangentbordet funka för att byta recept, och om man byter
   recept eller lämnar sidan utan att spara ska man frågas om man
   vill spara ändringarna")
   Kör: node tests/test_redigering_navigering.js
   ============================================================ */
'use strict';
const fs = require('fs');
let fel = 0;
const krav = (namn, fakt) => {
  if (!fakt()) { console.error('  ✗ ' + namn); fel++; } else { console.log('  ✓ ' + namn); }
};

console.log('test_redigering_navigering.js');
const nav = fs.readFileSync('assets/receptnav.js', 'utf8');
const red = fs.readFileSync('assets/redigera.js', 'utf8');

/* piltangenterna stängs av i redigeringsläget */
krav('piltangenter gäller inte när mk-editing är aktivt',
  () => /contains\('mk-editing'\)\) return/.test(nav));

/* gaTill frågar om osparade ändringar innan receptbyte */
krav('gaTill kontrollerar __MK_EDI_UNSAVED', () => /__MK_EDI_UNSAVED\(\)/.test(nav));
krav('gaTill frågar om att spara först (confirm)', () => /OSPARADE ändringar/.test(nav) && /confirm\(/.test(nav));
krav('gaTill kan spara innan bytet (__MK_EDI_SAVE)', () => /await window\.__MK_EDI_SAVE\(\)/.test(nav));

/* redigera.js exponerar hookarna */
krav('redigera.js exponerar __MK_EDI_UNSAVED', () => /window\.__MK_EDI_UNSAVED = function/.test(red));
krav('redigera.js exponerar __MK_EDI_SAVE', () => /window\.__MK_EDI_SAVE = function/.test(red));
krav('beforeunload-varning finns kvar', () => /warnUnload/.test(red) && /beforeunload/.test(red));

/* ⏱️ tid-justering per maskinsteg (admin vid redigering) */
krav('⏱️-knapp på maskinsteg i redigeringsläget', () => /mk-tidbtn/.test(red));
krav('tidsdialog uppdaterar .prog i rutan', () => /prog\.textContent = ny/.test(red));
krav('metan recept:maskiner uppdateras med ny tid', () => /uppdateraMaskinMeta/.test(red));
krav('osparat märks efter tid-ändring (markDirty)', () => /markDirty\(\);\s*\n\s*if \(window\.__MK_TOAST\) window\.__MK_TOAST\('⏱️/.test(red));

/* tillbehör kan väljas i kategoriväljaren */
krav('tillbehor finns i kategoriväljaren (eb-kat)', () => /\['tillbehor', '🥔 Tillbehör'\]/.test(red));

/* verifierade maskinsteg tappar sin admin-knapp */
krav('verifierad maskindel rensar knappen (maskinmatch.js)',
  () => /delKlar && box\)\s*box\.querySelectorAll\('\.mk-verifdel'\)\.forEach/.test(fs.readFileSync('assets/maskinmatch.js', 'utf8')));

/* maträtt-sidans deluppslag hittar recept i kategorimappar */
krav('ratt.js slår upp bart filnamn i recept-indexet',
  () => /hittaReceptfil/.test(fs.readFileSync('assets/ratt.js', 'utf8')));

if (fel) { console.error(`\n${fel} fel i test_redigering_navigering.js`); process.exit(1); }
console.log('\n✅ test_redigering_navigering.js – alla krav passerade');
