/* Kör från reporoten: node .jsdomtest/test_flera_maskiner.js */
const {JSDOM}=require('jsdom'), fs=require('fs'), assert=require('assert');
const file='recept/tillbehor/potatisgratang-riskokare-airfryer.html';
const html=fs.readFileSync(file,'utf8'), script=fs.readFileSync('assets/recept.js','utf8');
const wait=ms=>new Promise(r=>setTimeout(r,ms));
async function open(content=html) {
  let dom=new JSDOM(content,{url:'https://example.org/'+file+'?kock=1',runScripts:'outside-only',pretendToBeVisual:true});
  let w=dom.window;
  w.fetch=async()=>({ok:true,json:async()=>({tider:{'potatisgratang-riskokare-airfryer.html':{'midea mb-fs5017':35,'cosori caf-tf101s (dual blaze twinfry)':17}}})});
  w.localStorage.setItem('kock-potatisgratang-riskokare-airfryer.html',JSON.stringify({idx:0,cooked:5,font:1.2}));
  w.localStorage.setItem('mk-timers',JSON.stringify([{label:'Test',end:Date.now()+600000}]));
  w.eval(fs.readFileSync('assets/ingrediens.js','utf8'));await wait(20);w.eval(script);await wait(750);
  return dom;
}
(async()=>{
  let dom=await open(),w=dom.window,d=w.document;
  const q=s=>d.querySelector(s), all=s=>[...d.querySelectorAll(s)];
  const globals=()=>all('.cmMsk'), global=n=>globals().find(b=>b.dataset.m.includes(n));
  const card=n=>q('.cmKort[data-i="'+(n+1)+'"]'); // 2 extra intro steps
  const step=(n,m)=>[...card(n).querySelectorAll('.cmStegMaskin')].find(b=>b.dataset.m.includes(m));
  const selected=b=>b.getAttribute('aria-pressed')==='true';
  assert(globals().every(b=>!selected(b))); assert(!q('.cmStegMaskin'));
  ['Ninja Detect','Midea','COSORI'].forEach(n=>global(n).click());
  assert.equal(globals().filter(selected).length,3,'tre oberoende maskiner');
  assert(selected(step(1,'Ninja Detect'))); assert(!selected(step(1,'Midea')));
  assert(selected(step(3,'Midea'))); assert(!selected(step(3,'Ninja Detect')));
  assert(selected(step(6,'COSORI'))); assert(!selected(step(6,'Midea')));
  assert(card(3).textContent.includes('35 min')); assert(!card(3).textContent.includes('17 min'));
  assert(card(6).textContent.includes('17 min')); assert(!card(6).textContent.includes('35 min'));
  q('#cmNasta').click();q('#cmNasta').click();
  step(3,'Ninja Detect').focus();step(3,'Ninja Detect').click();
  assert(selected(step(3,'Ninja Detect'))&&selected(step(3,'Midea')),'flera maskiner kopplade till ett steg');
  assert.equal(d.activeElement,step(3,'Ninja Detect'),'fokus stannar på kontrollen');
  step(3,'Midea').click();assert(!selected(step(3,'Midea')));assert(!card(3).textContent.includes('35 min'));
  assert(selected(step(4,'Midea')),'andra steg ändras inte');
  q('#cmFontP').click();assert(selected(step(3,'Ninja Detect')));assert(!selected(step(3,'Midea')));
  q('#cmFore').click();q('#cmFore').click();global('Midea').click();
  assert.equal(globals().filter(selected).length,2);assert(!step(4,'Midea'));
  global('Midea').click(); assert(selected(step(3,'Midea')),'återval föreslår koppling igen');
  q('#cmClose').click(); assert(w.localStorage.getItem('mk-timers').includes('Test'));
  assert.equal(JSON.parse(w.localStorage.getItem('kock-potatisgratang-riskokare-airfryer.html')).cooked,5);
  w.__MK_COOK();assert(globals().every(b=>!selected(b)));global('Ninja Detect').click();
  assert(!selected(step(3,'Ninja Detect')),'manuell koppling återställs i nytt pass');
  dom.window.close();
  // Oklara eller saknade stegnummer ska aldrig tilldela en robotmaskin på gissning.
  dom=await open(html.replace('Steg 1: Ninja Detect','Förberedelse: Ninja Detect'));
  d=dom.window.document;
  [...d.querySelectorAll('.cmMsk')].filter(x=>x.dataset.kind==='prim').forEach(x=>{
    [...d.querySelectorAll('.cmMsk')].find(y=>y.dataset.m===x.dataset.m).click();
  });
  assert([...d.querySelectorAll('.cmKort[data-i="2"] .cmStegMaskin')].every(x=>x.getAttribute('aria-pressed')==='false'),'oklar rubrik ger ingen gissad fördelning');
  assert([...d.querySelectorAll('.cmStegMaskin[aria-pressed="true"]')].every(x=>x.dataset.m.includes('Midea')),'exakt maskinrubrik kan matchas utan stegnummer');
  const first=d.querySelector('.cmStegMaskin');first.click();
  assert(d.querySelector('.cmStegMaskin[aria-pressed="true"]'),'manuell koppling finns trots otydlig metadata');
  dom.window.close();
  // Äldre recept utan metadata eller ol-listor får också stegkopplingar.
  const fallback = `<!doctype html><html><head><meta name="recept:namn" content="Test"></head><body><div class="card"><h2>Gör så här</h2><div class="machine-step"><h3>⚙️ Midea MB-FS5017 · Stuvning</h3><div class="why">Koka i 1:05 h</div></div><div class="machine-step"><h3>⚙️ Midea Testmodell · Stew</h3><div class="why">Koka i 20 min</div></div></div></body></html>`;
  dom=await open(fallback);d=dom.window.document;
  const fallbackMachine=d.querySelector('.cmMsk'); assert(fallbackMachine, 'maskinval även utan recept:maskiner');
  assert.equal(d.querySelectorAll('.cmMsk').length,2,'olika modeller från samma märke förblir valbara');
  fallbackMachine.click(); assert(d.querySelector('.cmStegMaskin'));d.querySelector('.cmStegMaskin').click();
  assert(d.querySelector('.cmStegMaskin[aria-pressed="true"]'));
  assert(d.querySelector('.cmTid[data-sec="3900"]'),'1:05 h ger 65 minuter');
  assert(!d.querySelector('.cmTid[data-sec="18000"]'),'aldrig fem timmar för 1:05 h');
  dom.window.close();
  console.log('✅ Flera maskiner, stegkopplingar, tider, omstart och otydlig metadata');
})().catch(e=>{console.error(e);process.exit(1)});
