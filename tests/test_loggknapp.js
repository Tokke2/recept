/* ============================================================
   tests/test_loggknapp.js – 📋 "Kopiera loggar"-knappen i
   adminpanelen (ägarens order 2026-12-15: "knapp i appen/
   adminpanelen för att kopiera all text i loggarna för enkel
   och snabb felsökning")
   Kör: node tests/test_loggknapp.js
   ============================================================ */
'use strict';
const fs = require('fs');
let fel = 0;
const krav = (namn, fakt) => {
  if (!fakt()) { console.error('  ✗ ' + namn); fel++; } else { console.log('  ✓ ' + namn); }
};

console.log('test_loggknapp.js');

const adm = fs.readFileSync('bw-admin/index.html', 'utf8');
const sw = fs.readFileSync('sw.js', 'utf8');
const panelIx = adm.indexOf('<script src="../assets/spara.js">');
const kodIx = adm.indexOf('LOGG-KOPIERARE');

/* ---------- knappen ---------- */
krav('knappen finns (id="adm-loggar", 📋 "Kopiera loggar")',
  () => /id="adm-loggar"[^>]*>📋 Kopiera loggar<\/button>/.test(adm));
krav('knappen ligger i rubrikraden (före Logga ut-knappen)',
  () => adm.indexOf('adm-loggar') !== -1 &&
        adm.indexOf('adm-loggar') < adm.indexOf('adm-loggaut'));
krav('knappens title förklarar syftet (felsökning + urklipp)',
  () => /title="Kopiera ALL loggtext[^"]*felsökning"/.test(adm));
krav('knappen är ghost-stil som de övriga rubrikknapparna',
  () => /class="knapp ghost" id="adm-loggar"/.test(adm));

/* ---------- vilka filer hämtas ---------- */
krav('dagens 3 filer hämtas (dagens-logg, fel-logg, robotar-logg)',
  () => /\['dagens-logg\.md', 'fel-logg\.md', 'robotar-logg\.md'\]/.test(adm));
krav('samlad-fel-logg.md hämtas',
  () => /samlad-fel-logg\.md/.test(adm));
krav('arkivet hämtas 7 dagar bakåt (arkiv/<dag>/)',
  () => /i <= 7/.test(adm) && /'arkiv\/' \+ dag \+ '\/' \+ f/.test(adm));
krav('arkivdatum räknas i UTC som loggroboten roterar i (toISOString)',
  () => /toISOString\(\)\.slice\(0, 10\)/.test(adm));

/* ---------- hämtningens robusthet ---------- */
krav('cache-buster på alla fetch (?t=Date.now())',
  () => /\?t=' \+ Date\.now\(\)/.test(adm));
krav('404/HTML-svar hoppas över (r.ok-guard + <"-guard)',
  () => /r\.ok \? r\.text\(\) : null/.test(adm) && /charAt\(0\) === '<'/.test(adm));
krav('relativ rot ../loggar/ (sidan bor i /bw-admin/)',
  () => /var ROOT = '\.\.\/loggar\/'/.test(adm));

/* ---------- urklipp med fallback (Brave/iOS) ---------- */
krav('navigator.clipboard.writeText provas först',
  () => /navigator\.clipboard\.writeText\(text\)/.test(adm));
krav('fallback: ruta med textarea + execCommand("copy") när urklipp blockas',
  () => /bg\.id = 'mk-loggruta'/.test(adm) && /execCommand\('copy'\)/.test(adm));
krav('feedback på knappen (⏳ Hämtar / ✅ Kopierat med antal filer)',
  () => /⏳ Hämtar loggar…/.test(adm) && /✅ Kopierat \(' \+ delar\.length \+ ' filer\)/.test(adm));
krav('tom träff ger tydligt fel (❌ Inga loggar hittades)',
  () => /❌ Inga loggar hittades/.test(adm));

/* ---------- utdataformat ---------- */
krav('varje fil markeras med avdelare (=== loggar/<fil> ===)',
  () => /=== loggar\/' \+ fil \+ ' ===/.test(adm));
krav('dumpens huvud har tidsstämpel + adress + webbläsare (felsökningsdata)',
  () => /LOGGDUMP FÖR FELSÖKNING/.test(adm) &&
        /navigator\.userAgent/.test(adm) && /toLocaleString\('sv-SE'\)/.test(adm));
krav('byte-antal i huvudet (Blob-storlek i kB)',
  () => /new Blob\(\[delar\.join\(''\)\]\)\.size/.test(adm));

/* ---------- placering & isolation ---------- */
krav('logiken ligger i panelens IIFE efter spara.js-laddningen',
  () => panelIx !== -1 && kodIx > panelIx && /var knapp = document\.getElementById\('adm-loggar'\);/.test(adm));
krav('guard om knappen saknas (if (!knapp) return)',
  () => /if \(!knapp\) return;/.test(adm));
krav('ruta-fallback har Stäng-knapp (ingen dead end)',
  () => /id="mk-loggruta-stang"/.test(adm));

/* ---------- cache ---------- */
krav('sw-bump: versionen är minst maskinkok-v286 (klientfil bw-admin/index.html ändrad)',
  () => { const m = sw.match(/maskinkok-v(\d+)/); return !!m && parseInt(m[1], 10) >= 286; });

/* ---------- loggfilerna som knappen läser finns i repot ---------- */
const LOGGAR = ['loggar/dagens-logg.md', 'loggar/fel-logg.md',
                'loggar/fel-logg.md', 'loggar/robotar-logg.md',
                'loggar/samlad-fel-logg.md'];
const unika = new Set(LOGGAR);
krav('alla 4 rot-loggfiler finns i repot (knappen hittar dem live)',
  () => [...unika].every(f => fs.existsSync(f)));

process.exit(fel ? 1 : 0);
