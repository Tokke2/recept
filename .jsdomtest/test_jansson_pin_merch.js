/* node .jsdomtest/test_jansson_pin_merch.js */
const assert=require('assert'),fs=require('fs'),{JSDOM}=require('jsdom'),crypto=require('crypto');
const tick=()=>new Promise(r=>setTimeout(r,20));
async function waitFor(f){for(let i=0;i<100;i++){const x=f();if(x)return x;await tick()}throw Error('Dialog saknas')}
async function pinScenario(datum,mode){
 const dom=new JSDOM('<body></body>',{url:'https://example.org/index.html',runScripts:'outside-only'}),w=dom.window;
 const RealDate=w.Date,now=Date.parse('2026-05-31T12:00:00Z');
 w.Date=class extends RealDate{constructor(...a){super(...(a.length?a:[now]))}static now(){return now}};
 Object.defineProperty(w.crypto,'subtle',{value:crypto.webcrypto.subtle});w.TextEncoder=TextEncoder;
 const hash=crypto.createHash('sha256').update('mitt-maskinkok:1234').digest('hex');
 w.fetch=async()=>({json:async()=>({pin_hash:hash,pin_datum:datum,las_redigering:true})});
 w.eval(fs.readFileSync('assets/spara.js','utf8'));
 assert.equal(w.__MK_SPARA.pinDagarKvar('2026-03-31'),0);
 assert.equal(w.__MK_SPARA.pinDagarKvar('2026-04-30'),30);
 assert.equal(w.__MK_SPARA.pinDagarKvar('2026-12-31'),273);
 assert.equal(w.__MK_SPARA.pinDagarKvar('2026-02-30'),null);
 let writes=0;w.__MK_SPARA.save=async()=>{writes++;return {ok:mode!=='fail'}};
 const result=w.__MK_SPARA.unlock();(await waitFor(()=>w.document.querySelector('#mkPinIn'))).value='1234';
 w.document.querySelector('#mkPin24').checked=true;w.document.querySelector('#mkPinForm').dispatchEvent(new w.Event('submit',{bubbles:true,cancelable:true}));
 if(mode==='notdue'){assert.equal(await result,true);assert(!w.document.querySelector('#mkNp1'));assert.equal(writes,0)}
 else {const first=await waitFor(()=>w.document.querySelector('#mkNp1'));if(mode==='cancel')w.document.querySelector('#mkNpNej').click();else {first.value='7890!';w.document.querySelector('#mkNp2').value='7890!';w.document.querySelector('#mkNpOk').click();}
 assert.equal(await result,mode==='success');assert.equal(writes,mode==='cancel'?0:1);if(mode!=='success')assert.equal(w.localStorage.getItem('mk-unlock-24h'),null);}
 dom.window.close();
}
async function merch(launched,query,fail=false){
 const html=fs.readFileSync('merch.html','utf8'),dom=new JSDOM(html,{url:'https://example.org/merch.html'+query,runScripts:'outside-only'}),w=dom.window;
 w.fetch=fail?async()=>{throw Error('offline')}:async()=>({json:async()=>({lanserad:launched,varor:[{namn:'Aktiv vara',status:'aktiv'},{namn:'Hemligt utkast',status:'utkast'}]})});
 w.eval([...w.document.querySelectorAll('script')].find(x=>!x.src).textContent);await tick();
 const doc=w.document;assert.equal(doc.querySelector('#butik-rubrik').hidden,!launched||fail);assert.equal(doc.querySelector('#snart').hidden,launched&&!fail);assert.equal(doc.querySelector('#varor').textContent.includes('Aktiv vara'),launched&&!fail);assert(!doc.querySelector('#varor').textContent.includes('Hemligt utkast'));dom.window.close();
}
(async()=>{const cfg=JSON.parse(fs.readFileSync('json/merch.json','utf8'));assert.equal(cfg.lanserad,false);for(const file of ['index.html','assets/site.js','sitemap.xml'])assert(!fs.readFileSync(file,'utf8').includes('merch.html'));assert(fs.readFileSync('merch.html','utf8').includes('noindex, nofollow'));await pinScenario('2026-04-01','notdue');for(const m of ['cancel','fail','success'])await pinScenario('2026-03-31',m);for(const q of ['','?granska=1']){await merch(false,q);await merch(true,q)}await merch(false,'',true);
 const html=fs.readFileSync('recept/varmratt/janssons-frestelse-med-bacon-palsternacka.html','utf8'),dom=new JSDOM(html),d=dom.window.document,li=d.querySelector('.card ol li'),schema=[...d.querySelectorAll('script[type="application/ld+json"]')].map(x=>JSON.parse(x.textContent)).find(x=>x['@type']==='Recipe');assert(/shredder/i.test(li.textContent));assert(/Nils Johan/i.test(li.textContent));assert(/matarpinne.*fingerskydd/i.test(li.textContent));assert.equal(schema.recipeInstructions[0].text,li.textContent);dom.window.close();console.log('PASS Janssons strimling, tvåmånaders-PIN och dold/lanserad merch');})().catch(e=>{console.error(e);process.exitCode=1});
