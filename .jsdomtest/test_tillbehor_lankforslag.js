/* Kör: node .jsdomtest/test_tillbehor_lankforslag.js */
const {JSDOM}=require('jsdom'), fs=require('fs'), assert=require('assert'),{TextDecoder}=require('util');
const wait=()=>new Promise(r=>setTimeout(r,20));
(async()=>{
 const dom=new JSDOM(fs.readFileSync('bw-admin/index.html','utf8'),{url:'https://example.org/bw-admin/',runScripts:'outside-only'}), w=dom.window;
 w.TextDecoder=TextDecoder;let writes=0;
 w.fetch=async()=>({ok:true,json:async()=>({content:Buffer.from('{"tillbehor":[]}').toString('base64')})});
 w.__MK_SPARA={save:async()=>{writes++;return {ok:true}}};
 w.eval(fs.readFileSync('assets/admin-tillbehor.js','utf8'));await wait();
 const $=id=>w.document.getElementById(id), link=$('tb-lank');
 assert(link.compareDocumentPosition($('tb-namn')) & w.Node.DOCUMENT_POSITION_FOLLOWING,'länken före övriga fält');
 const original='https://www.amazon.se/Bakformar-silikonformar-rektangul%C3%A4ra-br%C3%B6dformar-oljepensel/dp/B0DGPLN73D/ref=sr_1_2_sspa?sr=8-2-spons&aref=QbF0jdoj1t&sp_csd=d2lkZ2V0TmFtZT1zcF9hdGY&psc=1';
 link.value=original;link.dispatchEvent(new w.Event('paste'));await wait();
 assert.equal($('tb-namn').value,'Bakformar silikonformar rektangulära brödformar oljepensel');assert.equal($('tb-kategori').value,'Bakning');
 assert.equal(link.value,original,'köplänken ändras inte');assert.equal($('tb-bild').value,'');assert.equal($('tb-passar').value,'');assert.equal($('tb-beskrivning').value,'');
 assert.equal($('tb-status').value,'utkast');assert.equal(writes,0);assert($('tb-import-status').textContent.includes('Kontrollera'));
 $('tb-namn').value='Manuellt namn';$('tb-kategori').value='Manuell kategori';
 link.value='https://www.amazon.se/annan-bakform/dp/B123456789';$('tb-import').click();
 assert.equal($('tb-namn').value,'Manuellt namn');assert.equal($('tb-kategori').value,'Manuell kategori');
 $('tb-avbryt').click();link.value='https://www.amazon.se/dp/B0DGPLN73D';$('tb-import').click();assert.equal($('tb-namn').value,'');assert($('tb-import-status').textContent.includes('artikelnummer'));
 link.value='https://www.amazon.se.evil.invalid/produkt/dp/B0DGPLN73D';$('tb-import').click();assert.equal($('tb-namn').value,'');
 link.value='javascript:alert(1)';$('tb-import').click();assert.equal($('tb-namn').value,'');
 link.value='https://www.amazon.se/Bakform/dp/B0DGPLN73D';$('tb-import').click();assert.equal($('tb-namn').value,'Bakform');
 link.value='https://www.amazon.se/Brodform/dp/B0DGPLN73D';$('tb-import').click();assert.equal($('tb-namn').value,'Brodform','automatiska förslag kan ersättas');
 dom.window.close();console.log('✅ Länkförslag: inklistring, säkra fallbacklägen, utkast och manuella ändringar');
})().catch(e=>{console.error(e);process.exit(1)});
