/* Kör: node .jsdomtest/test_formar_gratanger.js */
const {JSDOM}=require('jsdom'),fs=require('fs'),assert=require('assert');
(async()=>{
 const catalog=JSON.parse(fs.readFileSync('json/tillbehor.json','utf8')),item=catalog.tillbehor.find(p=>p.id==='tb-mycz5ao3-v9it36ml');
 const urls=['tillbehor/potatisgratang-riskokare-airfryer.html','varmratt/janssons-frestelse-med-bacon-palsternacka.html'];
 for(const path of urls) {
  assert(item.recept.includes(path));const dom=new JSDOM(fs.readFileSync('recept/'+path,'utf8')),d=dom.window.document;
  const link=d.querySelector('a[href="../../tillbehor-detalj.html?id=tb-mycz5ao3-v9it36ml"]');assert(link,'länk till silikonformar i '+path);
  const li=link.closest('li'),schema=[...d.querySelectorAll('script[type="application/ld+json"]')].map(x=>JSON.parse(x.textContent)).find(x=>x['@type']==='Recipe');
  assert(li.textContent.includes('Kontrollera att formen passar'));assert(schema.recipeInstructions.some(x=>x.text===li.textContent));
  if(path.startsWith('tillbehor/')) {const steps=[...d.querySelectorAll('.card ol li')];assert(steps[0].textContent.includes('Skala potatisen'));assert(schema.recipeInstructions[0].text===steps[0].textContent);}
  dom.window.close();
 }
 const dom=new JSDOM(fs.readFileSync('tillbehor-detalj.html','utf8'),{url:'https://example.org/tillbehor-detalj.html?id='+item.id,runScripts:'outside-only'}),w=dom.window;
 w.fetch=async u=>({ok:true,json:async()=>String(u).includes('tillbehor.json')?catalog:JSON.parse(fs.readFileSync('json/recept-index.json','utf8'))});w.eval(fs.readFileSync('assets/tillbehor-detalj.js','utf8'));await new Promise(r=>setTimeout(r,60));
 const links=[...w.document.querySelectorAll('.recipes a')].map(a=>a.getAttribute('href'));assert(urls.every(p=>links.includes('recept/'+p)));assert(w.document.querySelector('.ai-note'));dom.window.close();
 console.log('✅ Båda recepten är kopplade till formarna, och potatisen skalas');
})().catch(e=>{console.error(e);process.exit(1)});
