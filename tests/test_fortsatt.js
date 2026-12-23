/* ============================================================
   tests/test_fortsatt.js – ⏯️ "Fortsätt laga"-pillret (app-läge)
   🐛 Ägarorder 2026-12-14: "Händer inget när man trycker i
   fortsätt-dialogen". Tre buggar:
   1) Länken sparades som BARA filnamn (utan kategorimapp) → 404
   2) #mk-top (z 98) låg ovanpå pillret (z 96) på samma våning →
      skuggade vänsterkanten + tog trycken (emojin syntes inte)
   3) ✕ var inline-onclick utan aria och pillret kom tillbaka ändå
   Kör: node tests/test_fortsatt.js
   ============================================================ */
'use strict';
const fs = require('fs');
let fel = 0;
const krav = (namn, fakt) => {
  if (!fakt()) { console.error('  ✗ ' + namn); fel++; } else { console.log('  ✓ ' + namn); }
};
const num = (re, s) => { const m = s.match(re); return m ? parseInt(m[1], 10) : NaN; };

console.log('test_fortsatt.js');

const app = fs.readFileSync('assets/app.js', 'utf8');
const site = fs.readFileSync('assets/site.js', 'utf8');
const css = fs.readFileSync('assets/design.css', 'utf8');
const sw = fs.readFileSync('sw.js', 'utf8');

/* ---------- 1) Spåret: hel väg, inte bara filnamn ---------- */
krav('spåret sparar hel väg (path: location.pathname)',
  () => /path: location\.pathname/.test(app));
krav('spåret sparar filnamnet kvar (url – bakåtkompatibelt)',
  () => /url: location\.pathname\.split\('\/'\)\.pop\(\)/.test(app));
krav('länken prioriterar last.path (hel väg) före legacy-url',
  () => /card\.href = last\.path \|\| \('recept\/' \+ last\.url\)/.test(app));

/* ---------- 2) Själväkning: gamla spår + borttagna recept ---------- */
krav('gamla spår (utan path) slås upp i json/recept-index.json',
  () => /json\/recept-index\.json/.test(app));
krav('uppslagen väg skrivs tillbaka till spåret (läkt)',
  () => (app.match(/localStorage\.setItem\('mk-last-recipe'/g) || []).length >= 2);
krav('borttaget recept: pillret döljs (card.remove)',
  () => /card\.remove\(\)/.test(app));
krav('borttaget recept: spåret rensas (removeItem mk-last-recipe)',
  () => /localStorage\.removeItem\('mk-last-recipe'\)/.test(app));
krav('befintligt path-verifieras med HEAD (tar bort-recept-svepet)',
  () => /method: 'HEAD'/.test(app));
krav('index-uppslaget matchar på filnamn (sista segmentet av fil)',
  () => /\(r\.fil \|\| ''\)\.split\('\/'\)\.pop\(\) === last\.url/.test(app));

/* ---------- 3) ✕-knappen: riktig listener + minns stängd ---------- */
krav('✕ är riktig click-listener (inte inline onclick)',
  () => /lastChild\.addEventListener\('click'/.test(app) && !/onclick="event\.preventDefault/.test(app));
krav('✕ stoppar länkens navigation (preventDefault + stopPropagation)',
  () => /e\.preventDefault\(\);\s*e\.stopPropagation\(\)/.test(app));
krav('✕ har aria-label (Stäng fortsätt-raden)',
  () => /aria-label="Stäng fortsätt-raden"/.test(app));
krav('✕ minns att pillret stängts (mk-fortsatt-stangd)',
  () => /mk-fortsatt-stangd/.test(app));
krav('stängt spår visas inte igen (return före byggandet)',
  () => /mk-fortsatt-stangd'\) === String\(last\.tid\)\) return/.test(app));

/* ---------- 4) Z-ordning: pillret ovanför alla hjälpknappar ---------- */
krav('pillret har z-index 118',
  () => /z-index:118;/.test(app));
const zPill = num(/translateX\(-50%\);z-index:(\d+)/, app);
const zTop = num(/#mk-top\{position:fixed;[\s\S]{0,80}?z-index:(\d+)/, site);
krav('pillret (' + zPill + ') ligger ovanför #mk-top (' + zTop + ')',
  () => zPill > zTop);

/* ---------- 5) Våningarna: pillret ovanför till-toppen (56px knopp) ---------- */
const mobPill = num(/@media \(max-width: 640px\) \{\s*\.mk-fortsatt \{ bottom: (\d+)px/, css);
krav('mobil: pillret (' + mobPill + 'px) > mk-top-golvet (76px + 56px knopp)',
  () => mobPill > 76 + 56);
const appPill = num(/body\.mk-has-bottomnav \.mk-fortsatt \{ bottom: (\d+)px/, css);
const appTop = num(/body\.mk-has-bottomnav #mk-top \{ bottom: calc\((\d+)px/, css);
krav('app-läge: pillret (' + appPill + 'px) > mk-top-golvet (' + appTop + 'px + 56px knopp)',
  () => appPill > appTop + 56);
const kbPill = num(/body\.mk-kb-val \.mk-fortsatt \{ bottom: (\d+)px/, css);
const kbTop = num(/body\.mk-kb-val #mk-top \{ bottom: calc\((\d+)px/, css);
krav('kokboksval: pillret (' + kbPill + 'px) > mk-top-golvet (' + kbTop + 'px + 56px knopp)',
  () => kbPill > kbTop + 56);

/* ---------- 6) Tillgänglighet + cache ---------- */
krav('pillret har aria-label med receptnamnet',
  () => /setAttribute\('aria-label', 'Fortsätt: ' \+ last\.namn\)/.test(app));
krav('sw-bump: versionen är minst maskinkok-v285 (klientfiler ändrade)',
  () => { const m = sw.match(/maskinkok-v(\d+)/); return !!m && parseInt(m[1], 10) >= 285; });

/* ---------- 7) Sanity: själväkningen kan hitta ett riktigt recept ---------- */
const idx = JSON.parse(fs.readFileSync('json/recept-index.json', 'utf8')).recept;
const majs = idx.find(r => (r.fil || '').split('/').pop() === 'majsfrallor-bakmaskin.html');
/* (uppdaterad 2026-12-23: majsfrallor RADERADES av ägaren via sajten –
   raderade recept ska inte längre finnas i indexet) */
krav('raderade majsfrallor finns INTE i recept-indexet (ägarens radering)',
  () => !majs);

process.exit(fel ? 1 : 0);
