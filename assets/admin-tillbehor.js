/* Admin: läs alltid färskt från GitHub före ändring så att Pages-fördröjning
   inte skriver över tidigare sparade tillbehör. S.save sköter PIN och sparning. */
(function () {
  'use strict';
  var S = window.__MK_SPARA, file = 'json/tillbehor.json', data = null, aiData = {}, busy = false;
  var $ = function (id) { return document.getElementById(id); };
  var fields = ['namn','kategori','passar','beskrivning','bild','lank','status'];
  var forslagna = {}, recipes = null, chosen = new Set(), baseline = new Set();
  function safeRecipe(path) { return typeof path === 'string' && /^[a-z0-9_/-]+\.html$/i.test(path) && !path.split('/').some(function(v){return !v || v==='..';}); }
  function recipeName(s) { var t=document.createElement('textarea'); t.innerHTML=String(s || ''); return t.value; }
  function drawRecipes() {
    var list=$('tb-recept-lista'), label=$('tb-recept-status'); list.replaceChildren();
    if (!recipes) { label.textContent='Receptlistan kunde inte hämtas. Befintliga kopplingar bevaras när du sparar.'; return; }
    var query=$('tb-recept-sok').value.trim().toLocaleLowerCase('sv'), visible=0;
    function updateCount() { label.textContent=chosen.size+' valda · '+visible+' recept visas'+(chosen.size > recipes.filter(function(r){return chosen.has(r.fil);}).length ? ' (vissa finns inte i aktuell receptlista)' : '')+'.'; }
    recipes.forEach(function(r){
      var name=recipeName(r.namn); if(query && (name+' '+r.fil).toLocaleLowerCase('sv').indexOf(query)<0) return;
      visible++; var row=document.createElement('label'); row.style.cssText='display:flex;align-items:center;gap:8px;margin:6px 0;font-weight:normal;';
      var box=document.createElement('input'); box.type='checkbox'; box.checked=chosen.has(r.fil); box.style.cssText='width:auto;margin:0;';
      box.addEventListener('change',function(){if(box.checked) chosen.add(r.fil); else chosen.delete(r.fil); updateCount();});
      row.appendChild(box); row.appendChild(document.createTextNode(name)); list.appendChild(row);
    });
    updateCount();
  }
  $('tb-recept-sok').addEventListener('input',drawRecipes);
  async function loadRecipes() {
    try {
      var r=await fetch('../json/recept-index.json',{cache:'no-store'}); if(!r.ok) throw Error();
      var d=await r.json(); if(!Array.isArray(d.recept)) throw Error();
      var seen=new Set(); recipes=d.recept.filter(function(x){
        if(!x || !safeRecipe(x.fil) || typeof x.namn!=='string' || seen.has(x.fil)) return false;
        seen.add(x.fil); return true;
      });
    } catch(e) { recipes=null; }
    drawRecipes();
  }
  loadRecipes();
  function status(text, ok) { $('tb-statusrad').textContent=text; $('tb-statusrad').className='status '+(ok?'ok':'fel'); }
  function safeHttps(s) { try { var u=new URL(s); return u.protocol==='https:' && !u.username && !u.password; } catch(e) {return false;} }
  function robotBild(s) { return /^images\/tillbehor\/ai-[a-f0-9]{64}\.jpg$/.test(s || ''); }
  function matchar(p, f) {
    return f && robotBild(f.bild) && ['namn','kategori','beskrivning'].every(function(k){return String(p[k] || '') === String(f[k] || '');});
  }
  async function lasBilder() {
    try {
      var r=await fetch('https://api.github.com/repos/Tokke2/recept/contents/json/tillbehor-bilder.json?ref=main&_='+Date.now(),{cache:'no-store',headers:{Accept:'application/vnd.github+json'}});
      if(!r.ok) return;
      var json=await r.json(), bin=atob(json.content.replace(/\s/g,''));
      var parsed=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(Uint8Array.from(bin,function(c){return c.charCodeAt(0);})));
      if(parsed && parsed.bilder && typeof parsed.bilder==='object') aiData=parsed.bilder;
    } catch(e) { /* Ägarens produkter fungerar även om bildroboten inte går att nå. */ }
  }
  async function latest() {
    var r = await fetch('https://api.github.com/repos/Tokke2/recept/contents/json/tillbehor.json?ref=main&_=' + Date.now(), {cache:'no-store',headers:{Accept:'application/vnd.github+json'}});
    if (!r.ok) throw Error('Kunde inte läsa senaste listan från GitHub. Inget sparades.');
    var res = await r.json();
    if (!res.content) throw Error('GitHub returnerade ingen lista. Inget sparades.');
    var binary=atob(res.content.replace(/\s/g,'')), bytes=Uint8Array.from(binary,function(c){return c.charCodeAt(0);});
    var d=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
    if (!d || !Array.isArray(d.tillbehor)) throw Error('Listan har oväntat format. Inget sparades.');
    return d;
  }
  function reset() { $('tb-form').reset(); $('tb-id').value=''; chosen=new Set(); baseline=new Set(); drawRecipes(); forslagna={}; $('tb-import-status').textContent=''; $('tb-spara').textContent='💾 Spara tillbehör'; }
  /* Inga Amazon-produktsidor eller -bilder skrapas. URL-sluggen är en
     ofullständig söktext, aldrig verifierad produktdata eller passform. */
  function urlForslag(raw) {
    var u; try { u=new URL(raw); } catch(e) { return null; }
    if(u.protocol!=='https:' || u.username || u.password || !/^(?:www\.)?amazon\.se$/i.test(u.hostname)) return null;
    var match=u.pathname.match(/^\/([^/]+)\/dp\/([a-z0-9]{10})(?:\/|$)/i);
    if(!match) return null;
    var name; try { name=decodeURIComponent(match[1]).replace(/[-_]+/g,' ').replace(/\s+/g,' ').trim(); } catch(e) { return null; }
    if(!name || /^(?:dp|gp|ref)$/i.test(name)) return null;
    name=name.charAt(0).toLocaleUpperCase('sv')+name.slice(1);
    var cat=/\b(?:bakform\w*|silikonform\w*|brödform\w*|bakplåt\w*)/i.test(name) ? 'Bakning' : '';
    return {namn:name.slice(0,140),kategori:cat};
  }
  function forslagFranLank() {
    var input=$('tb-lank'), f=urlForslag(input.value.trim()), el=$('tb-import-status');
    if(!f) { el.textContent='Ingen produkttext kunde läsas ur länken. Fyll i uppgifterna själv; vissa länkar innehåller bara ett artikelnummer.'; return; }
    var applied=[];
    ['namn','kategori'].forEach(function(key){
      var box=$('tb-'+key), value=f[key];
      if(value && (!box.value.trim() || (forslagna[key] && box.value===forslagna[key]))) {
        box.value=value; forslagna[key]=value; applied.push(key==='namn'?'namn':'kategori');
      }
    });
    el.textContent=(applied.length ? 'Förslag från länkens text: '+applied.join(' och ')+'. ' : 'Befintliga fält behölls. ') +
      'Kontrollera uppgifterna. Bild, beskrivning och passform kan inte hämtas ur själva länken och fylls i manuellt. Inget sparas automatiskt.';
  }
  $('tb-import').addEventListener('click',forslagFranLank);
  $('tb-lank').addEventListener('paste',function(){ setTimeout(forslagFranLank,0); });
  $('tb-lank').addEventListener('change',forslagFranLank);
  function draw() {
    var target=$('tb-lista'); target.replaceChildren();
    if (!data || !data.tillbehor.length) { target.textContent='Inga tillbehör ännu.'; return; }
    data.tillbehor.forEach(function (p) {
      var row=document.createElement('div'); row.className='rad';
      var title=document.createElement('b'); title.textContent=p.namn+' · '+(p.status==='aktiv'?'🟢 Aktiv':'🟡 Utkast'); row.appendChild(title);
      var meta=document.createElement('div'); meta.className='mini'; meta.textContent=[p.kategori,p.passar,p.lank].filter(Boolean).join(' · '); row.appendChild(meta);
      var proposal=aiData[p.id];
      if (!p.bild && matchar(p,proposal)) {
        var box=document.createElement('div'); box.className='mini';
        var image=document.createElement('img'); image.className='tumme'; image.alt='AI-genererat bildförslag';
        image.src='https://raw.githubusercontent.com/Tokke2/recept/main/'+proposal.bild;
        box.appendChild(image); box.appendChild(document.createTextNode('AI-förslag – illustration, kan avvika från produkten.'));
        row.appendChild(box);
      }
      var actions=document.createElement('div'); actions.className='ikonrad';
      if (!p.bild && matchar(p,proposal)) {
        var use=document.createElement('button'); use.type='button'; use.textContent='🖼️ Använd AI-bilden';
        use.addEventListener('click',async function(){
          if(busy || !confirm('Använd den här AI-illustrationen? Den kan skilja sig från den riktiga produkten.')) return;
          busy=true; use.disabled=true;
          try {
            var current=await latest(), item=current.tillbehor.find(function(v){return v.id===p.id;});
            if(!item || item.bild || !matchar(item,proposal)) throw Error('Produkten eller bilden har ändrats. Ladda om och granska igen.');
            item.bild=proposal.bild; item.bildtyp='ai';
            var r=await S.save(file,JSON.stringify(current,null,1)+'\n','🎨 Admin: godkänt bildförslag');
            if(!r.ok) throw Error(r.error || 'Kunde inte spara.');
            data=current; draw(); status('✅ AI-illustrationen är vald. Den märks på den publika sidan.',true);
          } catch(e){status('❌ '+e.message,false);} finally {busy=false;use.disabled=false;}
        }); actions.appendChild(use);
      }
      var edit=document.createElement('button'); edit.type='button'; edit.textContent='✏️ Ändra'; edit.addEventListener('click',function(){
        chosen=new Set(Array.isArray(p.recept)?p.recept.filter(safeRecipe):[]); baseline=new Set(chosen); $('tb-recept-sok').value=''; drawRecipes();
        forslagna={}; $('tb-import-status').textContent=''; $('tb-id').value=p.id; fields.forEach(function(f){$('tb-'+f).value=p[f] || (f==='status'?'utkast':'');});
        $('tb-spara').textContent='💾 Spara ändringar'; $('tb-namn').focus();
      }); actions.appendChild(edit);
      var del=document.createElement('button'); del.type='button'; del.textContent='🗑️ Ta bort'; del.addEventListener('click',async function(){
        if (busy || !confirm('Ta bort '+p.namn+'?')) return;
        busy=true; del.disabled=true;
        try {
          var d=await latest(), index=d.tillbehor.findIndex(function(v){return v.id===p.id;});
          if(index<0) throw Error('Tillbehöret finns inte längre. Ladda om sidan.');
          d.tillbehor.splice(index,1); var r=await S.save(file,JSON.stringify(d,null,1)+'\n','🍴 Admin: tillbehör borttaget');
          if(!r.ok) throw Error(r.error || 'Kunde inte spara.');
          data=d; draw(); if($('tb-id').value===p.id) reset(); status('✅ Tillbehöret är borttaget. Publiceringen kan ta en stund.',true);
        } catch(e){status('❌ '+e.message,false);} finally {busy=false;del.disabled=false;}
      }); actions.appendChild(del); row.appendChild(actions); target.appendChild(row);
    });
  }
  $('tb-avbryt').addEventListener('click',function(){reset(); status('',true);});
  $('tb-form').addEventListener('submit',async function(e){
    e.preventDefault(); if(busy) return;
    var p={}; fields.forEach(function(f){p[f]=$('tb-'+f).value.trim();});
    if (!p.namn || !safeHttps(p.lank)) return status('Ange namn och en giltig köplänk med https.',false);
    if (p.bild && !safeHttps(p.bild) && !robotBild(p.bild)) return status('Bildlänken måste vara en giltig https-adress eller ett bildförslag från roboten.',false);
    if (['utkast','aktiv'].indexOf(p.status)<0) return status('Välj giltig status.',false);
    busy=true; $('tb-spara').disabled=true; status('Hämtar senaste listan och sparar…',true);
    try {
      var d=await latest(), id=$('tb-id').value, bildBehoverNyGranskning=false;
      if(id) {
        var index=d.tillbehor.findIndex(function(v){return v.id===id;});
        if(index<0) throw Error('Tillbehöret finns inte längre. Ladda om sidan.');
        var bef=d.tillbehor[index];
        if (robotBild(bef.bild) && p.bild===bef.bild && ['namn','kategori','beskrivning'].some(function(k){return String(bef[k]||'')!==p[k];})) {
          p.bild=''; bildBehoverNyGranskning=true;
        }
        p=Object.assign({},bef,p,{id:id}); d.tillbehor[index]=p;
      } else {
        p.id='tb-'+Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,10); d.tillbehor.push(p);
      }
      if (recipes) {
        /* Applicera bara ägarens ändringar mot den färska GitHub-versionen.
           Länkar som tillkommit på annat håll eller inte finns i index bevaras. */
        var current=new Set(Array.isArray(p.recept) ? p.recept : []);
        recipes.forEach(function(r){
          if(chosen.has(r.fil) && !baseline.has(r.fil)) current.add(r.fil);
          if(!chosen.has(r.fil) && baseline.has(r.fil)) current.delete(r.fil);
        });
        if(current.size || Array.isArray(p.recept)) p.recept=Array.from(current);
      }
      if (robotBild(p.bild)) p.bildtyp='ai'; else delete p.bildtyp;
      var result=await S.save(file,JSON.stringify(d,null,1)+'\n','🍴 Admin: tillbehör '+p.namn);
      if(!result.ok) throw Error(result.error || 'Kunde inte spara.');
      data=d; reset(); draw(); status(bildBehoverNyGranskning ? '✅ Sparat. AI-bilden togs bort eftersom uppgifterna ändrades; granska ett nytt bildförslag när det är klart.' : '✅ Sparat! Aktiva tillbehör visas när sidan publicerats.',true);
    } catch(err){status('❌ '+(err.message || err),false);} finally {busy=false; $('tb-spara').disabled=false;}
  });
  Promise.all([latest(),lasBilder()]).then(function(res){data=res[0]; draw();}).catch(function(){ $('tb-lista').textContent='Kunde inte läsa listan från GitHub. Ladda om sidan och försök igen.'; });
})();
