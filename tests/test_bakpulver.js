/* ============================================================
   tests/test_bakpulver.js – 🧁 bakpulver-omvandlingen (ENDAST GRAM)
   Krav 11–17: aldrig påsgissning, gram-riktvärden, citronsyra vid
   behov, rådgivande (ändrar aldrig mängder), alltid ungefärligt.
   Kör: node tests/test_bakpulver.js
   ============================================================ */
'use strict';
global.window = { __MK_IS_RECIPE: true };    /* receptläge: hela modulen laddas (hook + matematik) */
require('../assets/bakpulver.js');
const T = window.__MK_BAKP_TEST;

let fel = 0;
function krav(namn, fakt) {
  if (!fakt()) { console.error('  ✗ ' + namn); fel++; } else { console.log('  ✓ ' + namn); }
}

console.log('test_bakpulver.js');
krav('hook exponerad', () => !!T && typeof T.gramAv === 'function');

/* gram-riktvärden: 1 tsk bakpulver ≈ 4 g */
krav('1 tsk = 4 g', () => Math.abs(T.gramAv('1 tsk') - 4) < 0.01);
krav('1 msk = 12 g', () => Math.abs(T.gramAv('1 msk') - 12) < 0.01);
krav('1 krm = 0,8 g', () => Math.abs(T.gramAv('1 krm') - 0.8) < 0.01);
krav('½ tsk = 2 g', () => Math.abs(T.gramAv('½ tsk') - 2) < 0.01);
krav('¼ tsk = 1 g', () => Math.abs(T.gramAv('¼ tsk') - 1) < 0.01);

/* ENDAST GRAM: "påse/paket/pkt" får ALDRIG omvandlas (krav 11) */
krav('"1 påse" = 0 (oöversatt)', () => T.gramAv('1 påse') === 0);
krav('"1 pkt" = 0 (oöversatt)', () => T.gramAv('1 pkt') === 0);
krav('"1 paket" = 0 (oöversatt)', () => T.gramAv('1 paket') === 0);

/* faktor bikarbonat = 3/4 av bakpulverets vikt (4 g → 3 g) */
krav('faktor bikarbonat = 0,75', () => T.FAKTOR_BIK === 0.75);
krav('4 g bakpulver → 3 g bikarbonat', () => T.fmtG(4 * T.FAKTOR_BIK) === '3 g');
krav('8 g bakpulver → 6 g bikarbonat', () => T.fmtG(8 * T.FAKTOR_BIK) === '6 g');
krav('2 tsk (8 g) → 6 g bikarbonat', () => T.fmtG(T.gramAv('2 tsk') * T.FAKTOR_BIK) === '6 g');

/* citronsyra ≈ 3/4 av bikarbonatet (vid behov) */
krav('faktor citronsyra = 0,75', () => T.FAKTOR_SYRA === 0.75);
krav('3 g bikarbonat → ≈ 2 g citronsyra', () => T.fmtG(3 * T.FAKTOR_SYRA) === '2 g');

/* avrundning: aldrig 0 g (minsta visade mängd är 1 g) */
krav('0,4 g → "1 g" (aldrig "0 g")', () => T.fmtG(0.4) === '1 g');

/* rådgivande-principen: inga mängd-skrivande funktioner får finnas
   (jäst-hjälpen har sattForm – bakpulverhjälpen FÅR INTE ha det) */
const src = require('fs').readFileSync('assets/bakpulver.js', 'utf8');
krav('inga mängder skrivs om i tabellen (rådgivande, krav 16)',
  () => !/sattForm|textContent\s*=\s*orig|qc\.textContent\s*=/.test(src));
krav('reservationen "ungefärlig" finns i panelen (krav 13)',
  () => /ungefärlig/i.test(src));
krav('"citronsyra vid behov" finns (krav 12)',
  () => /citronsyra vid behov/i.test(src));
krav('"behör syra för att jäsa" förklaras (krav 14)',
  () => /behöver syra för att jäsa/i.test(src));
krav('"namn ensamma bevisar inte att syran räcker" (krav 15)',
  () => /bevisar inte att syran räcker/i.test(src));
krav('SJÄLVLÄKNING: panelen återstår när tabellen byggs om (parentNode-koll)',
     () => /box\.parentNode !== card/.test(src));
krav('SJÄLVLÄKNING: MutationObserver bevakar hela sidan',
     () => src.includes('new MutationObserver') && src.includes('childList: true, subtree: true'));
krav('SJÄLVLÄKNING: signatur-guard – panelen skrivs bara vid ändring (ingen loop)',
     () => src.includes('dataset.sig === sig') && src.includes('box.dataset.sig = sig'));
krav('SJÄLVLÄKNING: REKALKYL-hook exponerad', () => src.includes('__MK_BAKP_REKALKYL = ensure'));
krav('JÄST: samma självläkning (observer + sig + parentNode)',
     () => { const j = require('fs').readFileSync('assets/jast.js', 'utf8');
       return /box\.parentNode !== card/.test(j) && j.includes('new MutationObserver')
         && j.includes('dataset.sig === sig') && j.includes('__MK_JAST_REKALKYL = ensure'); });
krav('bakpulver.js laddas på alla receptsidor (site.js)',
     () => require('fs').readFileSync('assets/site.js', 'utf8').includes("'bakpulver.js'"));
krav('påsgissning förbjuds i texten (krav 11)',
  () => /påse\/paket.*översätts inte/i.test(src));

if (fel) { console.error(`\n${fel} fel i test_bakpulver.js`); process.exit(1); }
console.log('\n✅ test_bakpulver.js – alla krav passerade');
process.exit(0);   /* avsluta innan modulens DOM-intervall tickar */
