/* node .jsdomtest/test_pizza_tefal_350.js */
const assert=require('assert'),fs=require('fs'),{JSDOM}=require('jsdom');
const file='recept/deg/pizzadeg-bakmaskin-4x250g.html',html=fs.readFileSync(file,'utf8'),wait=ms=>new Promise(r=>setTimeout(r,ms));
async function open(){const dom=new JSDOM(html,{url:'https://example.org/'+file+'?kock=1',runScripts:'outside-only',pretendToBeVisual:true});const w=dom.window;w.fetch=async()=>({ok:true,json:async()=>({tider:{}})});w.eval(fs.readFileSync('assets/recept.js','utf8'));await wait(750);return dom;}
(async()=>{
 let dom=await open(),w=dom.window,d=w.document;
 const schema=[...d.querySelectorAll('script[type="application/ld+json"]')].map(x=>JSON.parse(x.textContent)).find(x=>x['@type']==='Recipe');
 const steps=[...d.querySelectorAll('.card ol li')].map(x=>x.textContent.trim());assert.deepEqual(schema.recipeInstructions.map(x=>x.text),steps);
 assert(schema.recipeIngredient.includes('320 g Vatten'));assert(schema.recipeIngredient.includes('600 g Vetemjöl (Garant)'));assert(schema.recipeIngredient.includes('1014 g Totalt'));assert(schema.recipeInstructions.some(x=>x.text.includes('cirka 254 g')));
 assert.equal(d.querySelector('tr[data-namn="Vetemjöl (Garant)"] .matt').textContent.trim(),'600 g');assert(d.querySelector('.warn').textContent.includes('590 g'));assert(d.querySelector('.warn').textContent.includes('600 g'));assert(d.querySelector('.warn').textContent.includes('behöver provas'));
 assert(!d.querySelector('meta[name="recept:verifierad"]'));const tested=d.querySelector('meta[name="recept:testad"]').content;assert(tested.includes('clatronic-bba3774'));assert(!/tefal/i.test(tested));
 assert(d.querySelector('.alt').textContent.includes('1 timme 9 minuter'));assert(d.querySelector('.alt').textContent.includes('inte verifierat'));
 const choices=[...d.querySelectorAll('.cmMsk')],tefal=choices.find(x=>x.dataset.m==='Tefal PF240E40');assert(tefal);assert.equal(choices.filter(x=>/tefal/i.test(x.dataset.m)).length,1);tefal.click();
 const c=d.querySelector('.cmKort[data-i="5"]');assert(c);assert(c.querySelector('.cmStegText').textContent.includes('Program 11 Jästa degar'));assert(!c.querySelector('.cmStegText').textContent.includes('1:30 h'));
 assert.equal(c.querySelector('.cmProgramTid').dataset.sec,'4140');assert(!c.querySelector('.cmKoppladInfo').textContent.includes('Program verifierat'));
 assert(d.querySelector('.card ol').textContent.includes('Program 8 Dough'),'källreceptet bevaras');dom.window.close();
 console.log('✅ 600 g mjöl, 320 g vatten och Tefals programtid i kockläget');
})().catch(e=>{console.error(e);process.exit(1)});
