/* Kör från reporoten: node .jsdomtest/test_checklista_rost.js */
const { JSDOM } = require('jsdom');
const fs = require('fs');
const assert = require('assert');
const html = fs.readFileSync('recept/bakning/proteinsockerkaka.html', 'utf8');
const recept = fs.readFileSync('assets/recept.js', 'utf8');
const wait = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const dom = new JSDOM(html, {url:'https://example.org/recept/bakning/proteinsockerkaka.html?kock=1', runScripts:'outside-only', pretendToBeVisual:true});
  const w = dom.window;
  const created = [];
  class MockSpeech {
    constructor() { this.started = false; this.stopped = false; created.push(this); }
    start() { this.started = true; }
    stop() { this.stopped = true; }
    say(text) { const item = [{transcript:text}]; item.isFinal = true; this.onresult({resultIndex:0, results:[item]}); }
  }
  w.SpeechRecognition = MockSpeech;
  w.fetch = async () => ({ok:true, json:async()=>({tider:{}})});
  w.eval(fs.readFileSync('assets/ingrediens.js', 'utf8'));
  await wait(20);
  w.eval(recept);
  await wait(750);
  const q = s => w.document.querySelector(s);
  const listBox = name => [...w.document.querySelectorAll('.cmMatt')].find(x => x.getAttribute('data-namn') === name);
  const panelBox = name => [...w.document.querySelectorAll('.cmIngBox')].find(x => x.getAttribute('data-namn') === name);
  assert.equal(created.length,0,'mikrofonen startar inte utan användarens val');
  assert(q('#cmRost'),'mikrofonknapp finns när API stöds');
  q('#cmNasta').click();
  assert(q('#cmLista').textContent.includes('check ägg'));
  const css = q('#mk-cm-css').textContent;
  assert(css.includes('background:#fff!important') && css.includes('border:3px solid #172c3c'));
  assert(css.includes(':checked::after') && css.includes('border:solid #fff'));
  assert(css.includes('forced-colors:active') && css.includes(':focus-visible'));
  assert(listBox('ägg') && panelBox('ägg'));
  for (const classes of ['', 'mk-dark', 'mk-hc', 'mk-dark mk-hc']) {
    w.document.documentElement.className = classes;
    assert(css.includes('input.cmMatt') && css.includes('input.cmIngBox'), 'samma kontrastregler oavsett tema');
  }
  q('#cmRost').click();
  assert.equal(created.length,1); assert(created[0].started);
  created[0].say('check ägg');
  assert(listBox('ägg').checked, 'check ägg kryssar steg 2');
  assert(panelBox('ägg').checked, 'check ägg synkar panelen');
  assert(q('#cmRostInfo').textContent.includes('Avbockad'));
  created[0].say('check ägg');
  assert(listBox('ägg').checked, 'upprepat kommando avmarkerar inte');
  assert(q('#cmRostInfo').textContent.includes('redan avbockad'));
  created[0].say('tillagt vetemjöl');
  assert(listBox('vetemjöl').checked, 'tillagt-kommandot fungerar');
  assert(panelBox('vetemjöl').checked);
  const before = [...w.document.querySelectorAll('.cmMatt:checked')].length;
  created[0].say('ägg');
  created[0].say('check vatten');
  assert.equal([...w.document.querySelectorAll('.cmMatt:checked')].length,before, 'okända/vanliga ord bockar inte');
  q('#cmIng').click();
  panelBox('ägg').click();
  assert(!listBox('ägg').checked, 'manuell ändring i panelen synkas tillbaka');
  assert(q('#cmIngKlar').textContent.includes('1/'));
  q('#cmIngClose').click();
  q('#cmFontP').click();
  assert.equal(created.length,1,'omritning startar inte flera mikrofoner');
  assert(listBox('vetemjöl').checked && !listBox('ägg').checked, 'status överlever omritning');
  created[0].say('tillagt ägg');
  assert(listBox('ägg').checked && panelBox('ägg').checked);
  q('#cmClose').click();
  assert(created[0].stopped, 'mikrofonen stoppas när kockläget stängs');
  dom.window.close();
  const ambiguousHtml = html.replace('<tr><td>Strösocker</td><td>40 g</td></tr>', '<tr><td>Ljust socker</td><td>20 g</td></tr><tr><td>Mörkt socker</td><td>20 g</td></tr>');
  const amb = new JSDOM(ambiguousHtml, {url:'https://example.org/recept/bakning/kaka.html?kock=1',runScripts:'outside-only',pretendToBeVisual:true});
  const a = amb.window; a.SpeechRecognition = MockSpeech;
  a.fetch = async () => ({ok:true, json:async()=>({tider:{}})});
  a.eval(recept); await wait(750);
  a.document.querySelector('#cmRost').click();
  const ar = created[created.length-1];
  ar.say('check socker');
  assert.equal(a.document.querySelectorAll('.cmMatt:checked').length,0, 'tvetydigt kommando bockar inget');
  assert(a.document.querySelector('#cmRostInfo').textContent.includes('Flera'));
  ar.say('check mörkt socker');
  assert(a.document.querySelector('.cmMatt[data-namn="mörkt socker"]').checked, 'exaktare kommando fungerar');
  assert(!a.document.querySelector('.cmMatt[data-namn="ljust socker"]').checked);
  amb.window.close();
  const unsupported = new JSDOM(html,{url:'https://example.org/recept/bakning/kaka.html?kock=1',runScripts:'outside-only',pretendToBeVisual:true});
  unsupported.window.fetch = async () => ({ok:true,json:async()=>({tider:{}})});
  unsupported.window.eval(recept); await wait(750);
  assert(!unsupported.window.document.querySelector('#cmRost'));
  assert(unsupported.window.document.querySelector('#cmLista').textContent.includes('Röststyrning stöds inte'));
  unsupported.window.close();
  console.log('✅ Checklistans kontrastregler, röstkommandon, synkning och mikrofonlivscykel');
})().catch(e => {console.error(e);process.exit(1);});
