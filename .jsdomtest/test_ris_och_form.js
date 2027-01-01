/* Kör: node .jsdomtest/test_ris_och_form.js */
const {JSDOM}=require('jsdom'),fs=require('fs'),assert=require('assert');
const wait=()=>new Promise(r=>setTimeout(r,35));
(async()=>{
 const file='recept/tillbehor/risgrynsgrot-i-bakmaskin-allt-kokat-med.html';
 const dom=new JSDOM(fs.readFileSync(file,'utf8'),{url:'https://example.org/'+file,runScripts:'outside-only'}),d=dom.window.document;
 const rice=d.querySelector('tr[data-namn="Grötris (puddingris)"]');assert.equal(rice.dataset.mangd,'150 g');assert.equal(rice.querySelector('.matt').textContent,'150 g');
 for(const [name,amount] of [['Vatten','700 g'],['Mjölk 3%','400 g'],['Turkisk yoghurt 10%','80 g']])assert.equal(d.querySelector('tr[data-namn="'+name+'"]').dataset.mangd,amount);
 assert(d.body.textContent.includes('Apelsin eller clementiner'));assert(d.body.textContent.includes('200 g (2 st)'));assert(d.body.textContent.includes('behöver provlagas'));
 const recipe=[...d.querySelectorAll('script[type="application/ld+json"]')].map(x=>JSON.parse(x.textContent)).find(x=>x['@type']==='Recipe');assert(recipe.recipeIngredient.includes('150 g Grötris (puddingris)'));assert(!recipe.recipeIngredient.includes('200 g Grötris (puddingris)'));dom.window.close();
 const products=JSON.parse(fs.readFileSync('json/tillbehor.json','utf8')),p=products.tillbehor.find(x=>x.id==='tb-mycx8kvs-mqdv096u');assert(p.lank.includes('/dp/B0G11HV828/'));assert.equal(p.bildtyp,'ai');assert(fs.existsSync(p.bild));assert(p.recept.includes('brod/snabba-frallor-bakmaskin.html'));
 const page=new JSDOM(fs.readFileSync('tillbehor-detalj.html','utf8'),{url:'https://example.org/tillbehor-detalj.html?id='+p.id,runScripts:'outside-only'}),w=page.window;
 w.fetch=async u=>({ok:true,json:async()=>String(u).includes('tillbehor.json')?products:JSON.parse(fs.readFileSync('json/recept-index.json','utf8'))});w.eval(fs.readFileSync('assets/tillbehor-detalj.js','utf8'));await wait();
 assert(w.document.querySelector('.photo').getAttribute('src')===p.bild);assert(w.document.querySelector('.ai-note').textContent.includes('AI-illustration'));assert(w.document.querySelector('.recipes a').href.includes('snabba-frallor-bakmaskin.html'));dom.window.close();page.window.close();
 console.log('✅ 150 g grötris, oförändrad vätska, bakformar med märkt illustration och receptkoppling');
})().catch(e=>{console.error(e);process.exit(1)});
