/* Kör: node .jsdomtest/test_tillbehor_detalj.js */
const {JSDOM}=require('jsdom'), fs=require('fs'), assert=require('assert'), {TextDecoder}=require('util');
const wait=()=>new Promise(r=>setTimeout(r,35));
const index={recept:[{fil:'brod/limpa.html',namn:'Bröd &amp; limpa'},{fil:'deg/paj.html',namn:'Pajdeg'},{fil:'deg/pizza.html',namn:'Pizza'},{fil:'../skadlig.html',namn:'Farlig'}]};
const image='images/tillbehor/ai-'+'a'.repeat(64)+'.jpg';
const product={id:'tb-1',namn:'Form <x>',kategori:'Bakning',beskrivning:'En form',bild:image,bildtyp:'ai',lank:'https://www.amazon.se/dp/B012345678',status:'aktiv',recept:['brod/limpa.html','../skadlig.html']};
async function detail(id='tb-1', items=[product], recipeIndex=index) {
 const dom=new JSDOM(fs.readFileSync('tillbehor-detalj.html','utf8'),{url:'https://example.org/tillbehor-detalj.html?id='+encodeURIComponent(id),runScripts:'outside-only'}),w=dom.window;
 w.fetch=async u=>String(u).includes('tillbehor.json') ? {ok:true,json:async()=>({tillbehor:items})} : recipeIndex ? {ok:true,json:async()=>recipeIndex} : {ok:false};
 w.eval(fs.readFileSync('assets/tillbehor-detalj.js','utf8'));await wait();return dom;
}
(async()=>{
 let dom=await detail(), w=dom.window,d=w.document;
 assert.equal(d.querySelector('h1').textContent,product.namn);assert(!d.querySelector('x'));assert(d.querySelector('.ai-note'));assert(d.querySelector('img').alt.includes('AI-illustration'));
 assert.equal(d.querySelector('.recipes a').getAttribute('href'),'recept/brod/limpa.html');assert.equal(d.querySelector('.recipes a').textContent,'Bröd & limpa');
 assert.equal(d.querySelectorAll('.recipes a').length,1);assert(d.querySelector('.buy').rel.includes('sponsored'));
 const NativeObserver=w.MutationObserver; let observer; w.MutationObserver=class extends NativeObserver { constructor(cb){super(cb);observer=this;} };
 w.fetch=async()=>({json:async()=>({amazon_tag:'tokke2-21',visa_disclosure:true})});w.eval(fs.readFileSync('assets/affiliate.js','utf8'));await wait();assert.equal(new URL(d.querySelector('.buy').href).searchParams.get('tag'),'tokke2-21');observer.disconnect();dom.window.close();
 dom=await detail('tb-1',[{...product,bild:'javascript:alert(1)',lank:'javascript:alert(1)',recept:[]}]);d=dom.window.document;assert(d.querySelector('.placeholder'));assert(!d.querySelector('.buy'));assert(d.body.textContent.includes('Inga recept är kopplade'));dom.window.close();
 dom=await detail('tb-1',[{...product,status:'utkast'}]);d=dom.window.document;assert(!d.querySelector('h1'));assert(d.body.textContent.includes('inte publicerat'));dom.window.close();
 dom=await detail('tb-1',[product],null);assert(dom.window.document.body.textContent.includes('Kunde inte hämta kopplade recept'));dom.window.close();
 const list=new JSDOM(fs.readFileSync('tillbehor.html','utf8'),{url:'https://example.org/tillbehor.html',runScripts:'outside-only'});list.window.fetch=async()=>({ok:true,json:async()=>({tillbehor:[product]})});list.window.eval(fs.readFileSync('assets/tillbehor.js','utf8'));await wait();assert.equal(list.window.document.querySelector('h2 a').getAttribute('href'),'tillbehor-detalj.html?id=tb-1');list.window.close();
 let remote={tillbehor:[{...product,recept:['brod/limpa.html','saknat/gammal.html']}]}, available=true;
 dom=new JSDOM(fs.readFileSync('bw-admin/index.html','utf8'),{url:'https://example.org/bw-admin/',runScripts:'outside-only'});w=dom.window;d=w.document;w.TextDecoder=TextDecoder;w.confirm=()=>true;
 w.fetch=async url=>String(url).includes('recept-index')?(available?{ok:true,json:async()=>index}:{ok:false}):({ok:true,json:async()=>({content:Buffer.from(JSON.stringify(String(url).includes('tillbehor-bilder')?{bilder:{}}:remote)).toString('base64')})});
 w.__MK_SPARA={save:async(f,s)=>{remote=JSON.parse(s);return {ok:true}}};w.eval(fs.readFileSync('assets/admin-tillbehor.js','utf8'));await wait();
 d.querySelector('#tb-lista button').click();let boxes=[...d.querySelectorAll('#tb-recept-lista input')];assert.equal(boxes.length,3);assert(boxes[0].checked);assert(d.querySelector('#tb-recept-status').textContent.includes('vissa finns inte'));
 boxes[0].click();boxes[1].click();remote.tillbehor[0].recept.push('deg/pizza.html');
 d.querySelector('#tb-form').dispatchEvent(new w.Event('submit',{cancelable:true}));await wait();assert.deepEqual(remote.tillbehor[0].recept.sort(),['deg/paj.html','deg/pizza.html','saknat/gammal.html']);
 dom.window.close();
 available=false;dom=new JSDOM(fs.readFileSync('bw-admin/index.html','utf8'),{url:'https://example.org/bw-admin/',runScripts:'outside-only'});w=dom.window;d=w.document;w.TextDecoder=TextDecoder;
 w.fetch=async url=>String(url).includes('recept-index')?{ok:false}:{ok:true,json:async()=>({content:Buffer.from(JSON.stringify(String(url).includes('tillbehor-bilder')?{bilder:{}}:remote)).toString('base64')})};w.__MK_SPARA={save:async(f,s)=>{remote=JSON.parse(s);return {ok:true}}};w.eval(fs.readFileSync('assets/admin-tillbehor.js','utf8'));await wait();
 d.querySelector('#tb-lista button').click();assert(d.querySelector('#tb-recept-status').textContent.includes('bevaras'));d.querySelector('#tb-namn').value='Ändrad';d.querySelector('#tb-form').dispatchEvent(new w.Event('submit',{cancelable:true}));await wait();assert.deepEqual(remote.tillbehor[0].recept.sort(),['deg/paj.html','deg/pizza.html','saknat/gammal.html']);dom.window.close();
 console.log('✅ Tillbehörsdetalj, bilder, kopplade recept, admin, samtidiga ändringar och fellägen');
})().catch(e=>{console.error(e);process.exit(1)});
