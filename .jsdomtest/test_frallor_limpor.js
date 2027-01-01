/* Kör från reporoten: node .jsdomtest/test_frallor_limpor.js */
const {JSDOM} = require('jsdom'), fs = require('fs'), assert = require('assert');
const file = 'recept/brod/snabba-frallor-bakmaskin.html';
const html = fs.readFileSync(file, 'utf8');
(async () => {
  const dom = new JSDOM(html, {url: 'https://example.org/' + file + '?kock=1', runScripts: 'outside-only', pretendToBeVisual: true});
  const w = dom.window, d = w.document;
  w.fetch = async () => ({ok:true, json:async()=>({tider:{}})});
  w.eval(fs.readFileSync('assets/recept.js', 'utf8'));
  await new Promise(r => setTimeout(r, 750));
  const instructions = [...d.querySelectorAll('.card ol li')].map(x=>x.textContent);
  assert.equal(instructions.length, 5);
  assert(instructions[2].includes('två lika stora delar'));
  assert(instructions[2].includes('silikonbakformar'));
  assert(instructions[3].includes('handduk') && instructions[3].includes('30 min'));
  assert(instructions[4].includes('165 °C') && instructions[4].includes('35 min') && instructions[4].includes('96 °C'));
  assert(d.querySelector('.cmKort[data-i="5"] .cmTid[data-sec="1800"]'), 'jästimer i kockläge');
  assert(d.querySelector('.cmKort[data-i="6"] .cmTid[data-sec="2100"]'), 'gräddtimer i kockläge');
  const recipe = [...d.querySelectorAll('script[type="application/ld+json"]')].map(x=>JSON.parse(x.textContent)).find(x=>x['@type']==='Recipe');
  assert.equal(recipe.recipeYield, '2 små limpor');
  assert.equal(recipe.recipeInstructions.length, 5);
  assert(recipe.recipeInstructions[4].text.includes('96 °C'));
  dom.window.close();
  console.log('✅ Två formar, jästimer, gräddtimer och receptmetadata');
})().catch(e => {console.error(e); process.exit(1)});
