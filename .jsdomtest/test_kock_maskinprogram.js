/* Kör från reporoten: node .jsdomtest/test_kock_maskinprogram.js */
const {JSDOM}=require('jsdom'), fs=require('fs'), assert=require('assert');
const file='recept/brod/snabba-frallor-bakmaskin.html';
const html=fs.readFileSync(file,'utf8'), script=fs.readFileSync('assets/recept.js','utf8');
const wait=ms=>new Promise(r=>setTimeout(r,ms));
let rec, spoken=[];
class Speech { constructor(){rec=this} start(){} stop(){} say(s){let x=[{transcript:s}];x.isFinal=true;this.onresult({resultIndex:0,results:[x]})} }
async function open(content=html) {
  const dom=new JSDOM(content,{url:'https://example.org/'+file+'?kock=1',runScripts:'outside-only',pretendToBeVisual:true});
  const w=dom.window; w.SpeechRecognition=Speech;
  w.SpeechSynthesisUtterance=class {constructor(s){this.text=s}};
  w.speechSynthesis={cancel(){},speak(x){spoken.push(x.text)}};
  w.fetch=async()=>({ok:true,json:async()=>({tider:{}})});w.eval(script);await wait(750);return dom;
}
(async()=>{
  let dom=await open(),w=dom.window,d=w.document;
  const q=s=>d.querySelector(s), all=s=>[...d.querySelectorAll(s)];
  const global=n=>all('.cmMsk').find(x=>x.dataset.m===n);
  const card=()=>q('.cmKort[data-i="3"]');
  const linked=n=>[...card().querySelectorAll('.cmStegMaskin')].find(x=>x.dataset.m===n);
  const text=()=>card().querySelector('.cmStegText').textContent;
  const tefal='Tefal Pain & Delices PF240E',clatronic='Clatronic BBA 3774';
  assert(all('.cmMsk').every(x=>x.getAttribute('aria-pressed')==='false'));
  assert(text().includes('Program 11 Jästa degar'));
  global(tefal).click();assert(text().includes('Program 11 Jästa degar'));
  assert.equal(card().querySelector('.cmProgramTid').dataset.sec,'4140');
  assert(card().querySelector('.cmKoppladInfo').textContent.includes('Program verifierat'));
  assert(card().querySelector('.cmKoppladInfo').textContent.includes('Tid: Ej testad än'));
  assert(!q('.cmKort[data-i="4"] .cmProgramTid'),'programtid bara i programsteget');
  card().querySelector('.cmProgramTid').click();
  let timers=JSON.parse(w.localStorage.getItem('mk-timers'));
  assert(timers.some(t=>t.label.includes('Tefal') && t.end-Date.now()>4100000 && t.end-Date.now()<=4140000));
  q('#cmRost').click();rec.say('starta timer');timers=JSON.parse(w.localStorage.getItem('mk-timers'));
  assert(timers.some(t=>t.label==='1:09 h' && t.end-Date.now()>4100000));
  q('#cmSpeak').click();assert(spoken.at(-1).includes('Program 11 Jästa degar'));assert(spoken.at(-1).includes('1:09 h'));
  global('COSORI CAF-TF101S (Dual Blaze TwinFry)').click();
  assert.equal(card().querySelector('.cmProgramTid').dataset.sec,'4140','separat gräddmaskin påverkar inte deg');
  global(tefal).click();global(clatronic).click();
  assert.equal(linked(clatronic).getAttribute('aria-pressed'),'true');
  assert(text().includes('Program 8 Dough (Deg)'));assert(!text().includes('Jästa'));assert(!text().includes('(Deg) degar'));
  assert.equal(card().querySelector('.cmProgramTid').dataset.sec,'5400');
  assert(!card().querySelector('.cmKoppladInfo').textContent.includes('Program verifierat'),'Clatronic är inte verifierad');
  assert([...d.querySelectorAll('.card ol')].some(x=>x.textContent.includes('Program 11 Jästa degar')),'originalreceptet ändras inte');
  global(tefal).click();linked(clatronic).click();
  assert(!card().querySelector('.cmProgramTid'),'två kopplade degmaskiner ger ingen gissad timer');
  assert(card().querySelector('.cmProgramKontroll'));assert(text().includes('Program 11'));
  linked(tefal).click();assert(text().includes('Program 8'));assert(card().querySelector('.cmProgramTid'));
  linked(clatronic).click();assert(text().includes('Program 11'));assert(!card().querySelector('.cmProgramTid'));
  q('#cmClose').click();assert(JSON.parse(w.localStorage.getItem('mk-timers')).length>=2);dom.window.close();
  // Saknat program på ett alternativ får aldrig ärva Tefals program eller timer.
  const unknown=html.replace('Clatronic BBA 3774 · 8. Dough (Deg) 1:30 h (timer OK)','Clatronic BBA 3774 · specialläge utan känd tid');
  dom=await open(unknown);d=dom.window.document;
  [...d.querySelectorAll('.cmMsk')].find(x=>x.dataset.m===clatronic).click();
  let c=d.querySelector('.cmKort[data-i="3"]');assert(c.querySelector('.cmProgramKontroll'));
  assert(c.querySelector('.cmStegText').textContent.includes('Program 11'));assert(!c.querySelector('.cmTid'));
  c.click();d.querySelector('#cmRost').click();rec.say('starta timer');
  assert(!dom.window.localStorage.getItem('mk-timers'),'rösttimern gissar inte vid oklar information');dom.window.close();
  const neg=html.replace('<li>Starta Program 11 Jästa degar.', '<li>Använd inte Program 11 Jästa degar.');
  dom=await open(neg);d=dom.window.document;
  [...d.querySelectorAll('.cmMsk')].find(x=>x.dataset.m===clatronic).click();c=d.querySelector('.cmKort[data-i="3"]');
  assert(c.querySelector('.cmStegText').textContent.includes('Program 11'));assert(c.querySelector('.cmProgramKontroll'));assert(!c.querySelector('.cmProgramTid'));dom.window.close();
  console.log('✅ Verifierad Tefal först, alternativa maskinprogram, tider och rösttimer');
})().catch(e=>{console.error(e);process.exit(1)});
