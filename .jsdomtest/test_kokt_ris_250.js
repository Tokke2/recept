/* node .jsdomtest/test_kokt_ris_250.js */
const assert = require('assert'), fs = require('fs'), {JSDOM} = require('jsdom');
const file = 'recept/tillbehor/kokt-ris-i-riskokare-500-g-ris-1000-g-vatten.html';
const html = fs.readFileSync(file, 'utf8'), db = JSON.parse(fs.readFileSync('json/ingredienser.json', 'utf8'));
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
 const dom = new JSDOM(html, {url:'https://example.org/'+file+'?kock=1', runScripts:'outside-only', pretendToBeVisual:true});
 const w = dom.window, d = w.document;
 const rows = [...d.querySelectorAll('table.mk-ing2 tr[data-namn]')];
 assert.deepEqual(rows.map(r => r.getAttribute('data-mangd')), ['500 g','250 g','5 g']);
 assert.deepEqual(rows.map(r => r.querySelector('.matt').textContent.trim()), ['500 g','250 g','5 g']);
 const schema = JSON.parse(d.querySelector('script[type="application/ld+json"]').textContent);
 assert.deepEqual(schema.recipeIngredient, ['500 g Vatten','250 g Ris Långkornigt','5 g Salt']);
 assert(/behöver provlagas/i.test(d.body.textContent));
 assert(!d.querySelector('meta[name="recept:verifierad"],meta[name="recept:testad"]'));
 assert(!d.querySelector('[data-mk-livekorr]'), 'gammal näring för förra satsen borttagen');
 w.__MK_ROT='../../';
 w.fetch=async url => ({ok:true,json:async()=>String(url).includes('ingredienser.json') ? db : {tider:{}}});
 for (const f of ['ingrediens.js','kalkyl.js','skala.js','recept.js']) w.eval(fs.readFileSync('assets/'+f,'utf8'));
 await sleep(1200);
 assert.equal(w.__MK_KALKYL_TOT.g, 755, 'live-kalkyl räknar grundsats');
 assert(d.querySelector('#cmLista'));
 d.querySelector('#cmNasta').click();
 for (const amount of ['500 g','250 g','5 g']) assert(d.querySelector('#cmLista').textContent.includes(amount), amount + ' i kockläge');
 w.__MK_SKALA_APPLY(2); await sleep(800);
 assert.equal(w.__MK_KALKYL_TOT.g,1510, 'live-kalkyl räknar dubbel sats');
 dom.window.close(); console.log('PASS ris: mängder, schema, live-kalkyl, skalning och kockläge');
})().catch(e=>{console.error(e);process.exit(1)});
