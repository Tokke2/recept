/* Admin: läs alltid färskt från GitHub före ändring så att Pages-fördröjning
   inte skriver över tidigare sparade tillbehör. S.save sköter PIN och sparning. */
(function () {
  'use strict';
  var S = window.__MK_SPARA, file = 'json/tillbehor.json', data = null, busy = false;
  var $ = function (id) { return document.getElementById(id); };
  var fields = ['namn','kategori','passar','beskrivning','bild','lank','status'];
  function status(text, ok) { $('tb-statusrad').textContent=text; $('tb-statusrad').className='status '+(ok?'ok':'fel'); }
  function safeHttps(s) { try { var u=new URL(s); return u.protocol==='https:' && !u.username && !u.password; } catch(e) {return false;} }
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
  function reset() { $('tb-form').reset(); $('tb-id').value=''; $('tb-spara').textContent='💾 Spara tillbehör'; }
  function draw() {
    var target=$('tb-lista'); target.replaceChildren();
    if (!data || !data.tillbehor.length) { target.textContent='Inga tillbehör ännu.'; return; }
    data.tillbehor.forEach(function (p) {
      var row=document.createElement('div'); row.className='rad';
      var title=document.createElement('b'); title.textContent=p.namn+' · '+(p.status==='aktiv'?'🟢 Aktiv':'🟡 Utkast'); row.appendChild(title);
      var meta=document.createElement('div'); meta.className='mini'; meta.textContent=[p.kategori,p.passar,p.lank].filter(Boolean).join(' · '); row.appendChild(meta);
      var actions=document.createElement('div'); actions.className='ikonrad';
      var edit=document.createElement('button'); edit.type='button'; edit.textContent='✏️ Ändra'; edit.addEventListener('click',function(){
        $('tb-id').value=p.id; fields.forEach(function(f){$('tb-'+f).value=p[f] || (f==='status'?'utkast':'');});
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
    if (p.bild && !safeHttps(p.bild)) return status('Bildlänken måste vara en giltig https-adress.',false);
    if (['utkast','aktiv'].indexOf(p.status)<0) return status('Välj giltig status.',false);
    busy=true; $('tb-spara').disabled=true; status('Hämtar senaste listan och sparar…',true);
    try {
      var d=await latest(), id=$('tb-id').value;
      if(id) {
        var index=d.tillbehor.findIndex(function(v){return v.id===id;});
        if(index<0) throw Error('Tillbehöret finns inte längre. Ladda om sidan.');
        p=Object.assign({},d.tillbehor[index],p,{id:id}); d.tillbehor[index]=p;
      } else {
        p.id='tb-'+Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,10); d.tillbehor.push(p);
      }
      var result=await S.save(file,JSON.stringify(d,null,1)+'\n','🍴 Admin: tillbehör '+p.namn);
      if(!result.ok) throw Error(result.error || 'Kunde inte spara.');
      data=d; reset(); draw(); status('✅ Sparat! Aktiva tillbehör visas när sidan publicerats.',true);
    } catch(err){status('❌ '+(err.message || err),false);} finally {busy=false; $('tb-spara').disabled=false;}
  });
  latest().then(function(d){data=d; draw();}).catch(function(){ $('tb-lista').textContent='Kunde inte läsa listan från GitHub. Ladda om sidan och försök igen.'; });
})();
