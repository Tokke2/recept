/* Kör: node .jsdomtest/test_frallor_maskinstatus.js */
const {JSDOM}=require('jsdom'),fs=require('fs'),assert=require('assert');
(async()=>{
 const html=fs.readFileSync('recept/brod/snabba-frallor-bakmaskin.html','utf8');
 const dom=new JSDOM(html,{url:'https://example.org/recept/brod/snabba-frallor-bakmaskin.html',runScripts:'outside-only'}),w=dom.window;
 const machines=['clatronic-bba3774','tefal-pain-delices-pf240e','cosori-twinfry-10l'].map(n=>JSON.parse(fs.readFileSync('json/maskiner/'+n+'.json','utf8')));
 w.sessionStorage.setItem('mk-maskinpark',JSON.stringify(machines));w.eval(fs.readFileSync('assets/maskinmatch.js','utf8'));await new Promise(r=>setTimeout(r,100));
 const deg=w.document.querySelector('.machine-step');
 assert(deg.querySelector('h3').textContent.includes('Tefal') && deg.querySelector('h3').textContent.includes('PF240E40'));
 assert(deg.querySelector('div.mk-verifmask').textContent.includes('Tefal'));assert(!deg.querySelector('.mk-verifdel'),'inte verifiera den redan testade maskindelen');
 assert(deg.textContent.includes('Clatronic BBA 3774') && deg.textContent.includes('inte verifierat'));
 const box=[...w.document.querySelectorAll('.machine-step')].find(b=>b.textContent.includes('CAF-TF101S'));
 assert(box,'COSORI-rutan identifieras av maskinmatcharen');assert(box.querySelector('.prog').textContent.includes('165 °C'));assert(box.querySelector('.prog').textContent.includes('35 min'));
 assert(box.querySelector('.mk-brodstatus').textContent.includes('✅ Bake, 165 °C, 35 min'));assert(box.querySelector('.mk-brodstatus').textContent.includes('Bitar: ⏳ ej verifierad'));
 assert(![...box.querySelectorAll('button')].some(x=>x.textContent.includes('LIMPA')),'verifierad limpa får ingen ny verifieringsknapp');
 assert([...box.querySelectorAll('button')].some(x=>x.textContent.includes('BITAR')),'bitar är fortsatt inte verifierade');
 const text=[...w.document.querySelectorAll('.card ol li')].map(x=>x.textContent).join(' ');
 assert(text.includes('två lika stora delar')&&text.includes('silikonbakformar')&&text.includes('30 min')&&text.includes('35 min')&&text.includes('96 °C'));
 dom.window.close();console.log('✅ Visade baksteg och endast verifierad limpgräddning');
})().catch(e=>{console.error(e);process.exit(1)});
