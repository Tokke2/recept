/* node .jsdomtest/test_pizzadeg_hydrering.js */
const assert=require('assert'),fs=require('fs'),{JSDOM}=require('jsdom');
const file='recept/deg/pizzadeg-bakmaskin-4x250g.html',html=fs.readFileSync(file,'utf8'),wait=ms=>new Promise(r=>setTimeout(r,ms));
async function setup(stored){
 const dom=new JSDOM(html,{url:'https://example.org/'+file,runScripts:'outside-only',pretendToBeVisual:true}),w=dom.window;
 w.fetch=async()=>({ok:true,json:async()=>({tider:{},ingredienser:[]})});
 w.localStorage.setItem('mk-hydr:pizzadeg-bakmaskin-4x250g.html','70'); // tidigare grundrecept
 w.localStorage.setItem('mk-hydr:pizzadeg-bakmaskin-4x250g.html:v2','70'); // tidigare mjölmängd
 if(stored)w.localStorage.setItem('mk-hydr:pizzadeg-bakmaskin-4x250g.html:v3',stored);
 for(const f of ['ingrediens.js','skala.js','hydrering.js'])w.eval(fs.readFileSync('assets/'+f,'utf8'));
 await wait(1100);return dom;
}
(async()=>{
 let dom=await setup(),w=dom.window,d=w.document;
 const $=x=>d.querySelector(x),water=()=>$("tr[data-namn='Vatten'] .matt").textContent.trim(),total=()=>$('.mk-ing2 tr.tot .matt').textContent.trim();
 assert($('#mk-hydr-sl'),'reglaget syns');assert.equal($('#mk-hydr-sl').value,'60');assert.equal(water(),'350 g');assert.equal(total(),'1064 g');
 let range=$('#mk-hydr-sl');range.value='65';range.dispatchEvent(new w.Event('input',{bubbles:true}));
 assert.equal(water(),'383 g');assert.equal($("tr[data-namn='Vatten']").getAttribute('data-mangd'),'383 g');assert.equal(total(),'1097 g');
 assert($('#mk-hydr-info').textContent.includes('+33 g'));assert($('#mk-hydr').textContent.includes('inte verifierad'));
 w.__MK_SKALA_APPLY(0.5);assert.equal(water(),'191 g');assert.equal(total(),'548 g');assert.equal($("tr[data-namn='Vetemjöl (Garant)'] .matt").textContent,'310 g');
 range.value='70';range.dispatchEvent(new w.Event('input',{bubbles:true}));assert.equal(water(),'208 g');assert.equal(total(),'565 g');
 w.__MK_SKALA_APPLY(1);assert.equal(water(),'415 g');assert.equal(total(),'1129 g');
 range.value='65';range.dispatchEvent(new w.Event('input',{bubbles:true}));
 // Redigerarens rena HTML får inte spara en besökares hydrering eller skalning.
 let editor=fs.readFileSync('assets/redigera.js','utf8').replace('function buildCleanHtml() {','window.__testClean = buildCleanHtml; function buildCleanHtml() {').replace('function startEdit() {','window.__testEdit = startEdit; function startEdit() {');w.eval(editor);
 const clean=new JSDOM(w.__testClean()).window.document;assert.equal(clean.querySelector("tr[data-namn='Vatten'] .matt").textContent.trim(),'350 g');assert.equal(clean.querySelector("tr[data-namn='Vatten']").getAttribute('data-mangd'),'350 g');assert.equal(clean.querySelector('.mk-ing2 tr.tot .matt').textContent.trim(),'1064 g');assert(!clean.querySelector('#mk-hydr'));assert(!clean.querySelector('[data-mk-hydr-orig]'));
 // Kockläget läser om mängderna ur den levande tabellen.
 w.history.replaceState({},'',w.location.pathname+'?kock=1');w.eval(fs.readFileSync('assets/recept.js','utf8'));await wait(800);assert($('#cmLista'));assert($('#cmLista').textContent.includes('383 g'),'valt vatten syns i kocklägets ingredienslista');
 $('#mk-hydr-reset').click();assert.equal(water(),'350 g');assert.equal(total(),'1064 g');assert.equal(w.localStorage.getItem('mk-hydr:pizzadeg-bakmaskin-4x250g.html:v3'),null);
 range.value='70';range.dispatchEvent(new w.Event('input',{bubbles:true}));assert.equal(water(),'415 g');w.__testEdit();assert.equal(water(),'350 g');assert(!d.querySelector('#mk-hydr'));
 $("tr[data-namn='Vatten'] .matt").textContent='330 g';
 const edited=new JSDOM(w.__testClean()).window.document;assert.equal(edited.querySelector("tr[data-namn='Vatten'] .matt").textContent.trim(),'330 g','ägarens ändring får inte kastas bort');
 dom.window.close();dom=await setup('70');w=dom.window;d=w.document;assert.equal(d.querySelector('#mk-hydr-sl').value,'70');assert.equal(d.querySelector("tr[data-namn='Vatten'] .matt").textContent.trim(),'415 g');assert.equal(d.querySelector('.mk-ing2 tr.tot .matt').textContent.trim(),'1129 g');dom.window.close();
 // Direkt QR-kockläge öppnas före väljaren: sparad hydrering måste ändå synas.
 dom=new JSDOM(html,{url:'https://example.org/'+file+'?kock=1',runScripts:'outside-only',pretendToBeVisual:true});w=dom.window;d=w.document;
 w.fetch=async()=>({ok:true,json:async()=>({tider:{},ingredienser:[]})});w.localStorage.setItem('mk-hydr:pizzadeg-bakmaskin-4x250g.html:v3','70');
 for(const f of ['ingrediens.js','skala.js','hydrering.js','recept.js'])w.eval(fs.readFileSync('assets/'+f,'utf8'));
 await wait(1300);assert(d.querySelector('#cmLista').textContent.includes('415 g'),'sparat val i direktöppnat kockläge');
 d.querySelector('#cmSats').click();assert(d.querySelector('#cmLista').textContent.includes('830 g'),'dubbel sats och hydrering');d.querySelector('#cmSats').click();assert(d.querySelector('#cmLista').textContent.includes('208 g'),'halv sats och hydrering');dom.window.close();
 console.log('PASS pizzadeg: hydrering, återställning, sparat val, skalning, kockläge och ren sparfil');
})().catch(e=>{console.error(e);process.exit(1)});
