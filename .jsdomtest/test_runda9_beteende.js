/* 🧪 jsdom-beteendetest RUNDA 9 (ägarorder 2026-12-29, förslag 1+3+4):
   1. ✅ Verifiera i Klart-flödet – "Hur gick det?" efter Klart!
   3. 🌍 Global lagat-räknare i provenance-raden (Abacus, hit endast i Klart)
   4. ⏰ Halvvägs-påminnelser ur stegtexten ("rör om EN gång vid ~20 min")
   + maskinmatch.js publika hookar (__MK_VERIF / __MK_MASKIN_ID).
   Kör: node test_runda9_beteende.js */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('jsdom');

const ROT = path.join(__dirname, '..');
const GROT = 'recept/tillbehor/risgrynsgrot-i-bakmaskin-allt-kokat-med.html';
let FEL = 0;
function krav(namn, ok, extra) {
  console.log((ok ? '  ✓ ' : '  ✗ ') + namn + (ok ? '' : ' – ' + (extra || '')));
  if (!ok) FEL++;
}

function mockFetchFraDisk(w) {
  /* serverar maskindatabasen ur repot (maskinmatch.js loadMachines) */
  w.fetch = function (u) {
    const m = String(u).match(/maskiner-index\.json$/) || String(u).match(/json\/maskiner\/([^/]+)$/);
    if (m) {
      const fil = String(u).endsWith('maskiner-index.json')
        ? 'json/maskiner-index.json'
        : 'json/maskiner/' + m[1];
      const txt = fs.readFileSync(path.join(ROT, fil), 'utf8');
      return Promise.resolve({ ok: true, json: () => Promise.resolve(JSON.parse(txt)) });
    }
    return new Promise(() => {});
  };
}

async function oppna(relFil, urlExtra) {
  const html = fs.readFileSync(path.join(ROT, relFil), 'utf8');
  const dom = new JSDOM(html, {
    url: 'https://tokke2.github.io/recept/' + relFil + (urlExtra || '?kock=1'),
    runScripts: 'outside-only',
    pretendToBeVisual: true
  });
  const w = dom.window;
  let loadFel = null;
  return { dom, w, loadFelRef: v => { loadFel = v; }, js: fil => fs.readFileSync(path.join(ROT, fil), 'utf8') };
}
const vanta = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  console.log('test_runda9_beteende.js (jsdom)');

  /* ============================================================
     A) maskinmatch.js: publika hookar för Klart-flödet
     ============================================================ */
  {
    const a = await oppna(GROT);
    mockFetchFraDisk(a.w);
    let mmFel = null;
    try { a.w.eval(a.js('assets/maskinmatch.js')); } catch (e) { mmFel = e; }
    await vanta(700);
    krav('A0: maskinmatch.js laddar utan kastat fel', !mmFel, mmFel && mmFel.message);
    krav('A1: __MK_VERIF är exponerad på window (Klart-flödet kan öppna verifieringen)',
      typeof a.w.__MK_VERIF === 'function', typeof a.w.__MK_VERIF);
    krav('A2: __MK_MASKIN_ID hittar Tefal Pain & Delices PF240E i maskindatabasen',
      !!a.w.__MK_MASKIN_ID && a.w.__MK_MASKIN_ID('Tefal Pain & Delices PF240E') &&
      a.w.__MK_MASKIN_ID('Tefal Pain & Delices PF240E').id === 'tefal-pain-delices-pf240e',
      JSON.stringify(a.w.__MK_MASKIN_ID && a.w.__MK_MASKIN_ID('Tefal Pain & Delices PF240E')));
    krav('A3: __MK_MASKIN_ID hittar Clatronic BBA 3774',
      !!a.w.__MK_MASKIN_ID('Clatronic BBA 3774') &&
      a.w.__MK_MASKIN_ID('Clatronic BBA 3774').id === 'clatronic-bba3774',
      JSON.stringify(a.w.__MK_MASKIN_ID('Clatronic BBA 3774')));
    krav('A4: __MK_MASKIN_ID ger null för okänd maskin',
      a.w.__MK_MASKIN_ID('Okänd Maskin 999') === null,
      JSON.stringify(a.w.__MK_MASKIN_ID('Okänd Maskin 999')));
  }

  /* ============================================================
     B) Klart-flödet: "Hur gick det?" + global lagat-räknare
     ============================================================ */
  {
    const b = await oppna(GROT);
    const lagatHitSamtal = [];
    const verifSamtal = [];
    /* betyg.js-mock: lagat = GET (anropas vid render), lagatHit = HIT (endast Klart!) */
    b.w.__MK_BETYG = {
      lagat: () => Promise.resolve(7),
      lagatHit: f => { lagatHitSamtal.push(f); }
    };
    /* markeraTestad-hook-mockar (i verkligheten: maskinmatch.js) */
    b.w.__MK_VERIF = o => verifSamtal.push(o);
    b.w.__MK_MASKIN_ID = n => {
      const nl = String(n).toLowerCase();
      if (nl.indexOf('tefal') !== -1) return { id: 'tefal-pain-delices-pf240e', namn: 'Tefal Pain & Delices PF240E' };
      if (nl.indexOf('clatronic') !== -1) return { id: 'clatronic-bba3774', namn: 'Clatronic BBA 3774' };
      return null;
    };
    let loadFel = null;
    try { b.w.eval(b.js('assets/recept.js')); } catch (e) { loadFel = e; }
    await vanta(700);
    const ov = [...b.w.document.body.children].find(el =>
      el.tagName === 'DIV' && el.className === 'no-print' && el.innerHTML.length > 5000);
    krav('B0: kockläget öppnar utan fel', !!ov && !loadFel,
      'overlay=' + !!ov + ' · fel=' + (loadFel && loadFel.message) + ' · ' + (b.w.__KOCK_FEL && b.w.__KOCK_FEL.message));

    /* 🌍 förslag 3: global räknare i provenance-raden (GET, ökar inte) */
    const prov = b.w.document.getElementById('mk-provenance');
    const globSpan = prov && prov.querySelector('#mk-lagat-global');
    krav('B1: provenance-raden har 🌍-span för global lagat-räknare', !!globSpan, 'prov=' + !!prov);
    await vanta(150);
    krav('B2: räknaren fylls async: "Lagat 7 ggr i Maskinköket" (ur Abacus-mock)',
      !!globSpan && globSpan.textContent.indexOf('Lagat 7 ggr i Maskinköket') !== -1,
      globSpan && globSpan.textContent);
    krav('B3: GET är GET – lagatHit anropas INTE vid vanlig sidladdning',
      lagatHitSamtal.length === 0, lagatHitSamtal.length + ' HIT-anrop');

    /* ✅ förslag 1: Klart! → "Hur gick det?" → verifieringsknappar */
    const klar = ov.querySelector('#cmKlar');
    krav('B4: Klart-knappen finns i kockläget', !!klar);
    klar.click();
    await vanta(200);
    krav('B5: Klart! öppnar "Hur gick det?"-vyn (overlayen stängs inte direkt)',
      !!ov.querySelector('.cmHurDet') && ov.querySelector('#cmLista').textContent.indexOf('Hur gick det') !== -1,
      ov.querySelector('#cmLista').textContent.slice(0, 120));
    const knappar = [...ov.querySelectorAll('.cmHurDet')];
    krav('B6: båda receptmaskinerna föreslås (Clatronic + Tefal)',
      knappar.length === 2 &&
      knappar.some(x => x.getAttribute('data-id') === 'clatronic-bba3774') &&
      knappar.some(x => x.getAttribute('data-id') === 'tefal-pain-delices-pf240e'),
      JSON.stringify(knappar.map(x => x.getAttribute('data-id'))));
    krav('B7: Tefal-knappen är FÖRFYLLD med receptets program (Gröt (Porridge) ur recept:maskinalt)',
      knappar.some(x => x.getAttribute('data-id') === 'tefal-pain-delices-pf240e' &&
        (x.getAttribute('data-forslag') || '').indexOf('Gröt (Porridge)') !== -1),
      JSON.stringify(knappar.map(x => x.getAttribute('data-forslag'))));
    krav('B8: lagningen räknad: kock-<fil> har cooked=1 i localStorage',
      (() => {
        try {
          const s = JSON.parse(b.w.localStorage.getItem('kock-risgrynsgrot-i-bakmaskin-allt-kokat-med.html') || '{}');
          return s.cooked === 1;
        } catch (e) { return false; }
      })(),
      b.w.localStorage.getItem('kock-risgrynsgrot-i-bakmaskin-allt-kokat-med.html'));
    krav('B9: HIT-skydd: global räknare ökad EXAKT en gång (mk-lagat-hit + lagatHit)',
      lagatHitSamtal.length === 1 && lagatHitSamtal[0] === 'risgrynsgrot-i-bakmaskin-allt-kokat-med.html' &&
      !!b.w.localStorage.getItem('mk-lagat-hit:risgrynsgrot-i-bakmaskin-allt-kokat-med.html:' +
        new Date().toISOString().slice(0, 10)),
      JSON.stringify(lagatHitSamtal));
    krav('B10: Klart-knappen är spärrad efter klick (ingen dubbel-räkning)',
      klar.disabled === true, 'disabled=' + klar.disabled);
    knappar.find(x => x.getAttribute('data-id') === 'tefal-pain-delices-pf240e').click();
    await vanta(100);
    krav('B11: ✅-knappen anropar __MK_VERIF (markeraTestad) med maskin + förslag',
      verifSamtal.length === 1 && verifSamtal[0].id === 'tefal-pain-delices-pf240e' &&
      verifSamtal[0].namn === 'Tefal Pain & Delices PF240E' &&
      (verifSamtal[0].forslag || '').indexOf('Gröt (Porridge)') !== -1,
      JSON.stringify(verifSamtal));
    krav('B12: overlayen stängs innan verifieringsdialogen öppnas',
      !b.w.document.getElementById('cmKlar'), 'cmKlar finns kvar');
  }

  /* ============================================================
     C) Halvvägs-påminnelse: "rör om EN gång vid ~20 min" → ⏰-timer
     ============================================================ */
  {
    const c = await oppna(GROT);
    let loadFel = null;
    const huvudSteg = [...c.w.document.querySelectorAll('.card ol li')].find(x=>x.textContent.includes('Program 9 Jam'));
    huvudSteg.append(' rör om EN gång vid ~20 min.');
    try { c.w.eval(c.js('assets/recept.js')); } catch (e) { loadFel = e; }
    await vanta(700);
    const ov = [...c.w.document.body.children].find(el =>
      el.tagName === 'DIV' && el.className === 'no-print' && el.innerHTML.length > 5000);
    krav('C0: kockläget öppnar (halvvägs-testet)', !!ov && !loadFel,
      'overlay=' + !!ov + ' · fel=' + (loadFel && loadFel.message));
    /* välj Tefal-alternativet → anpassningskortet med "rör om EN gång vid ~20 min" injiceras */
    const tefal = [...ov.querySelectorAll('.cmMsk')].find(x => x.textContent.indexOf('Tefal') !== -1);
    krav('C1: Tefal-alternativet finns i maskinvalet', !!tefal,
      JSON.stringify([...ov.querySelectorAll('.cmMsk')].map(x => x.textContent)));
    [...ov.querySelectorAll('.cmMsk')].find(x=>x.dataset.kind==='prim').click();
    await vanta(200);
    /* Påminnelsen testas med originalmaskinens faktiska programtid. */
    const huvudKort = [...ov.querySelectorAll('.cmKort')].find(k=>k.querySelector('.cmTid[data-sec="3900"]'));
    if (huvudKort && huvudKort.querySelector('.cmStegMaskin').getAttribute('aria-pressed') !== 'true') huvudKort.querySelector('.cmStegMaskin').click();
    /* flera kort innehåller meta-infot (maskinvalet + Tefal-steget) –
       det relevanta är det som också har en HUVUDTIMER (längsta ▶) */
    const kortKandidater = [...ov.querySelectorAll('.cmKort')].filter(k => k.textContent.indexOf('rör om EN gång vid') !== -1);
    const kort = kortKandidater.length ? kortKandidater.reduce((kA, kB) =>
      (Math.max(...[...kB.querySelectorAll('.cmTid')].map(x => +x.getAttribute('data-sec') || 0)) >
       Math.max(...[...kA.querySelectorAll('.cmTid')].map(x => +x.getAttribute('data-sec') || 0)) ? kB : kA)) : null;
    krav('C2: steget med "rör om EN gång vid ~20 min" + huvudtimer finns i listan', !!kort,
      'kandidater=' + kortKandidater.length);
    if (kort) {
      kort.click();          /* markera steget (idx = detta steg) */
      await vanta(100);
      /* HUVUDTIMERN = längsta ▶ i steget (stegtextens "vid ~20 min" ger också
         en manuell ▶-knapp – den ska inte stjäla huvudrollen) */
      const allaT = [...kort.querySelectorAll('.cmTid')];
      const knapp = allaT.length ? allaT.reduce((bA, bB) => (+bB.getAttribute('data-sec') > +bA.getAttribute('data-sec') ? bB : bA)) : null;
      krav('C3: steget har en huvudtimer ≥ 3 min att starta (längsta ▶)', !!knapp && +knapp.getAttribute('data-sec') >= 180,
        'timers i steget: ' + JSON.stringify(allaT.map(x => x.getAttribute('data-sec'))));
      if (knapp) {
        knapp.click();
        await vanta(200);
        const timers = ov.querySelector('#cmTimers');
        const tText = timers ? timers.textContent : '';
        krav('C4: ⏰-påminnelsen schemalagd ("⏰ Rör om!" + 20 min)',
          tText.indexOf('⏰ Rör om!') !== -1 && tText.indexOf('20 min') !== -1,
          tText.slice(0, 220));
        /* huvudtimerns etikett följer receptets egna tidstext ("05 h") –
           kravet är två IGÅNG-timers: huvudtimern + ⏰-påminnelsen */
        krav('C5: HUVUDTIMERN lever kvar BREDVID påminnelsen (två timer-rader)',
          (tText.match(/✕/g) || []).length === 2 && tText.indexOf('⏰ Rör om! (20 min)') !== -1,
          tText.slice(0, 220));
      }
    }
  }

  console.log();
  if (FEL) { console.log('❌ %d fel i test_runda9_beteende.js', FEL); process.exit(1); }
  console.log('✅ runda 9: Klart→verifiera, global räknare, halvvägs-påminnelse, hookar');
  process.exit(0);
})().catch(e => { console.error('TESTKRASCH:', e); process.exit(1); });
