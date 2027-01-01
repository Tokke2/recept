/* Kör: node .jsdomtest/test_verifierade_forst.js */
const {JSDOM}=require('jsdom'),fs=require('fs'),assert=require('assert');
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const rec=fs.readFileSync('assets/recept.js','utf8'),match=fs.readFileSync('assets/maskinmatch.js','utf8');
const machines=[
 {id:'alpha-one',namn:'Alpha One 100',varumarke:'Alpha',modellnamn:'One 100',typ:'Bakmaskin',program:[]},
 {id:'alpha-two',namn:'Alpha Two 200',varumarke:'Alpha',modellnamn:'Two 200',typ:'Bakmaskin',program:[]},
 {id:'third',namn:'Third 300',varumarke:'Third',modellnamn:'300',typ:'Airfryer',program:[]}
];
function html(tested) {return `<!doctype html><html><head><title>Recept</title><meta name="recept:namn" content="Test"><meta name="recept:maskiner" content="Steg 1: Alpha One 100 · 8. Dough 1:30 h | Alternativ: Alpha Two 200 · 11. Jästa degar 1:09 h | Steg 2: Third 300 · Bake 30 min"><meta name="recept:testad" content="${tested}"></head><body><header><h1>Test</h1></header><div class="card"><h2>Gör så här</h2><div class="machine-step"><h3>Steg 1: Alpha One 100 · 8. Dough</h3></div><ol><li>Starta Program 8 Dough.</li><li>Tillaga.</li></ol></div></body></html>`;}
async function open(tested){let dom=new JSDOM(html(tested),{url:'https://example.org/recept/x/y.html?kock=1',runScripts:'outside-only',pretendToBeVisual:true}),w=dom.window;
 w.fetch=async()=>({ok:true,json:async()=>({tider:{}})});w.eval(rec);await wait(750);
 // Modulerna kan laddas i valfri ordning; kockläget är redan öppet.
 w.sessionStorage.setItem('mk-maskinpark',JSON.stringify(machines));w.eval(match);await wait(80);return dom;}
(async()=>{
 let dom=await open('alpha-two: 11. Jästa degar (degmomentet verifierat) | third: Bake 30 min'),d=dom.window.document;
 let chips=[...d.querySelectorAll('#mk-maskintop [data-mk-mid]')];assert.equal(chips[0].dataset.mkMid,'alpha-two');assert.equal(chips[1].dataset.mkMid,'third');assert.equal(chips[2].dataset.mkMid,'alpha-one');
 let summary=d.querySelector('#mk-verifierade-forst');assert(summary.textContent.includes('Alpha Two 200'));assert(summary.textContent.includes('standardtid 1:09 h (inte uppmätt)'));assert(summary.textContent.includes('Bake 30 min'));assert(!summary.textContent.includes('Alpha One 100'));
 let buttons=[...d.querySelectorAll('.cmMsk')];assert.equal(buttons[0].dataset.m,'Third 300');assert.equal(buttons[1].dataset.m,'Alpha Two 200');assert.equal(buttons[2].dataset.m,'Alpha One 100');
 assert(buttons[1].textContent.includes('standardtid 1:09 h (inte uppmätt)'));assert(!buttons[2].textContent.includes('✅'));
 buttons[1].click();assert(d.querySelector('.cmKort[data-i="1"] .cmStegText').textContent.includes('Program 11 Jästa degar'));
 assert(!d.querySelector('.cmKort[data-i="1"] .cmStegText').textContent.includes('Dough'));dom.window.close();
 dom=await open('alpha-two: Kontroll utan angiven tid');d=dom.window.document;
 assert(d.querySelector('#mk-verifierade-forst').textContent.includes('ingen tid registrerad'));assert(!d.querySelector('#mk-verifierade-forst').textContent.includes('standardtid'));dom.window.close();
 dom=await open('');d=dom.window.document;assert(d.querySelector('#mk-verifierade-forst').textContent.includes('Ingen maskinspecifik verifiering'));assert(![...d.querySelectorAll('.cmMsk')].some(x=>x.textContent.includes('✅')));dom.window.close();
 // Spara en brödvariant: ändringen får inte förvandlas till generell maskinverifiering.
 const raw=fs.readFileSync('recept/brod/snabba-frallor-bakmaskin.html','utf8');
 dom=new JSDOM(raw,{url:'https://example.org/recept/brod/snabba-frallor-bakmaskin.html',runScripts:'outside-only'});
 let w=dom.window;d=w.document;w.__MK_ROT='../../';
 w.sessionStorage.setItem('mk-maskinpark',JSON.stringify(['clatronic-bba3774','tefal-pain-delices-pf240e','cosori-twinfry-10l'].map(n=>JSON.parse(fs.readFileSync('json/maskiner/'+n+'.json','utf8')))));
 let saved='';w.__MK_SPARA={unlock:async()=>true,load:async()=>raw,save:async(path,text)=>{saved=text;return {ok:true}}};
 w.eval(match);await wait(80);let btn=[...d.querySelectorAll('.mk-verifdel')].find(x=>x.textContent.includes('BITAR'));assert(btn);btn.click();await wait(20);
 d.querySelector('#mt-prog').value='Bake 25 min';d.querySelector('#mt-spara').click();await wait(40);assert(saved.includes('cosori-twinfry-10l#fralla: Bake 25 min'));
 let meta=d.querySelector('meta[name="recept:testad"]').content;assert(meta.includes('cosori-twinfry-10l#fralla: Bake 25 min'));assert(!/\|\s*cosori-twinfry-10l:/.test(meta));
 d.querySelector('#mt-klar').click();await wait(80);assert(d.querySelector('#mk-verifierade-forst').textContent.includes('Bitar · Bake 25 min'));assert.equal(d.querySelectorAll('#mk-verifierade-forst').length,1);
 assert(fs.readFileSync('assets/redigera.js','utf8').includes('#mk-verifierade-forst'),'redigeraren sparar inte dynamisk verifieringsruta');dom.window.close();
 console.log('✅ Verifierade först, tydliga tider, flera maskiner, asynkron laddning och inga gissningar');
})().catch(e=>{console.error(e);process.exit(1)});
