/* Kör: node .jsdomtest/test_frallor_sw.js */
const vm=require('vm'),fs=require('fs'),assert=require('assert');
const sw=fs.readFileSync('sw.js','utf8'),target='https://example.org/recept/recept/brod/snabba-frallor-bakmaskin.html';
async function scenario({cached,fetcher,fastTimeout=false}){
 const handlers={}, stored=[];
 const cache={match:async()=>cached?new Response(cached,{headers:{'content-type':'text/html'}}):undefined,open:async()=>({put:async(req,res)=>stored.push(await res.text())})};
 const context={URL,Response,Promise,caches:cache,fetch:fetcher,setTimeout:(f,ms)=>setTimeout(f,fastTimeout?5:ms),self:{registration:{scope:'https://example.org/recept/'},addEventListener:(k,f)=>handlers[k]=f}};
 vm.runInNewContext(sw,context);let response,wait;
 handlers.fetch({request:{method:'GET',url:target},respondWith:p=>response=p,waitUntil:p=>wait=p});
 return {response:await response,wait,stored};
}
(async()=>{
 let r=await scenario({cached:'gammal',fetcher:async(req,opt)=>{assert.equal(opt.cache,'no-cache');return new Response('<body>nya steg<script src="../../assets/site.js"></script></body>')}});
 assert((await r.response.text()).includes('nya steg'));await r.wait;await new Promise(r=>setTimeout(r,5));assert(r.stored.some(x=>x.includes('nya steg')));
 r=await scenario({cached:'offline',fetcher:async()=>{throw Error('offline')}});assert.equal(await r.response.text(),'offline');await r.wait;
 let release;const slow=new Promise(resolve=>release=resolve);
 r=await scenario({cached:'reserv',fetcher:()=>slow,fastTimeout:true});assert.equal(await r.response.text(),'reserv');release(new Response('<body>nytt innehåll</body>'));await r.wait;await new Promise(r=>setTimeout(r,5));assert(r.stored.some(x=>x.includes('nytt innehåll')&&x.includes('../../assets/site.js')));
 r=await scenario({fetcher:async()=>{throw Error('offline')}});assert((await r.response.text()).includes('Offline'));
 r=await scenario({cached:'gammal',fetcher:async()=>new Response('inte funnen',{status:404})});assert.equal(r.response.status,404);
 console.log('✅ Färsk receptsida, offline-reserv och långsamt nätverk');
})().catch(e=>{console.error(e);process.exit(1)});
