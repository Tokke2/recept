/* Kör: node .jsdomtest/test_tillbehor.js */
const {JSDOM}=require('jsdom'), fs=require('fs'), assert=require('assert'), {TextDecoder}=require('util');
const wait=()=>new Promise(r=>setTimeout(r,30));
(async()=>{
 let remote={_plats:'test',tillbehor:[]}, calls=0, fail=false;
 const dom=new JSDOM(fs.readFileSync('bw-admin/index.html','utf8'),{url:'https://example.org/bw-admin/',runScripts:'outside-only'}), w=dom.window;
 w.TextDecoder=TextDecoder; w.confirm=()=>true;
 w.fetch=async(url)=>{assert(String(url).startsWith('https://api.github.com/repos/Tokke2/recept/contents/json/tillbehor.json?')); if(fail)return {ok:false};return {ok:true,json:async()=>({content:Buffer.from(JSON.stringify(remote)).toString('base64')})}};
 w.__MK_SPARA={save:async(path,txt)=>{assert.equal(path,'json/tillbehor.json'); calls++; remote=JSON.parse(txt);return {ok:true}}};
 w.eval(fs.readFileSync('assets/admin-tillbehor.js','utf8'));await wait();
 const $=id=>w.document.getElementById(id), submit=()=>{ $('tb-form').dispatchEvent(new w.Event('submit',{cancelable:true}));return wait();};
 assert($('tb-lista').textContent.includes('Inga tillbehör'));
 $('tb-namn').value='Degskrapa <test>'; $('tb-kategori').value='Bakning'; $('tb-passar').value='Tefal PF240E40';
 $('tb-lank').value='https://www.amazon.se/dp/B012345678'; $('tb-status').value='utkast';
 await submit();assert.equal(calls,1);assert.equal(remote.tillbehor[0].status,'utkast');assert(!$('tb-lista').querySelector('test'));
 $('tb-lista').querySelector('button').click();assert.equal($('tb-namn').value,'Degskrapa <test>');$('tb-status').value='aktiv';
 // Ett annat tillbehör har lagts till på GitHub medan formuläret är öppet.
 remote.tillbehor.push({id:'annan',namn:'Form',lank:'https://example.org/form',status:'aktiv'});
 await submit(); assert.equal(remote.tillbehor.length,2); assert.equal(remote.tillbehor[0].status,'aktiv');
 $('tb-namn').value='Farlig';$('tb-lank').value='javascript:alert(1)';await submit();assert.equal(calls,2);
 $('tb-lank').value='https://example.org';fail=true;await submit();assert.equal(calls,2);assert($('tb-statusrad').textContent.includes('Kunde inte läsa'));
 fail=false; $('tb-lista').querySelectorAll('button')[1].click();await wait(); assert.equal(remote.tillbehor.length,1);assert.equal(remote.tillbehor[0].id,'annan');
 w.close();
 const page=new JSDOM(fs.readFileSync('tillbehor.html','utf8'),{url:'https://example.org/tillbehor.html',runScripts:'outside-only'}), p=page.window;
 p.fetch=async()=>({ok:true,json:async()=>({tillbehor:[
  {namn:'Form <x>',kategori:'Bakning',passar:'Tefal',lank:'https://www.amazon.se/dp/B012345678',status:'aktiv'},
  {namn:'Utkast',lank:'https://example.org',status:'utkast'},
  {namn:'Osäker',lank:'javascript:alert(1)',bild:'javascript:alert(1)',status:'aktiv'}]})});
 p.eval(fs.readFileSync('assets/tillbehor.js','utf8'));await wait();
 assert.equal(p.document.querySelectorAll('.item').length,2);assert(!p.document.body.textContent.includes('Utkast'));assert(!p.document.querySelector('x'));
 assert.equal(p.document.querySelectorAll('.buy').length,1);assert(p.document.querySelector('.buy').rel.includes('sponsored'));assert(p.document.querySelector('.buy').textContent.includes('betald länk'));
 p.document.getElementById('search').value='tefal';p.document.getElementById('search').dispatchEvent(new p.Event('input'));assert.equal(p.document.querySelectorAll('.item').length,1);
 p.document.getElementById('category').value='Bakning';p.document.getElementById('category').dispatchEvent(new p.Event('change'));assert.equal(p.document.querySelectorAll('.item').length,1);
 // Amazon-länken får den centralt konfigurerade taggen även om länken lagts in efter sidladdning.
 p.fetch=async()=>({json:async()=>({amazon_tag:'tokke2-21',visa_disclosure:true})});
 p.eval(fs.readFileSync('assets/affiliate.js','utf8'));await wait();assert.equal(new URL(p.document.querySelector('.buy').href).searchParams.get('tag'),'tokke2-21');
 console.log('✅ Tillbehör: lägg till, ändra, ta bort, utkast, färsk GitHub-data, fel, sök och affiliate');
})().catch(e=>{console.error(e);process.exit(1)});
