/* Endast uttryckligen kopplade recept visas, aldrig gissad kompatibilitet. */
(function () {
  'use strict';
  var status = document.getElementById('detail-status'), content = document.getElementById('detail-content');
  var id = new URLSearchParams(location.search).get('id');
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  function safeUrl(value, image) {
    if (image && /^images\/[a-z0-9_./-]+$/i.test(value || '') && !String(value).split('/').includes('..')) return value;
    try { var u = new URL(value); return u.protocol === 'https:' && !u.username && !u.password ? u.href : ''; } catch (e) { return ''; }
  }
  function safeRecipe(path) { return typeof path === 'string' && /^[a-z0-9_/-]+\.html$/i.test(path) && !path.split('/').some(function (v) { return !v || v === '..'; }); }
  function name(s) { var t = document.createElement('textarea'); t.innerHTML = String(s || ''); return t.value; }
  function getJson(path) { return fetch(path, {cache:'no-store'}).then(function (r) { if (!r.ok) throw Error(); return r.json(); }); }
  if (!id) { status.textContent = 'Inget tillbehör har valts.'; return; }
  getJson('json/tillbehor.json').then(function (data) {
    var p = (Array.isArray(data.tillbehor) ? data.tillbehor : []).find(function (x) { return x && x.id === id && x.status === 'aktiv'; });
    if (!p || typeof p.namn !== 'string' || !p.namn.trim()) { status.textContent = 'Tillbehöret finns inte eller är inte publicerat.'; return; }
    status.textContent = ''; document.title = p.namn + ' | Mitt Maskinkök';
    var card = el('article','card detail'), visual = el('div'), info = el('div'), image = safeUrl(p.bild,true), buy = safeUrl(p.lank,false);
    if (image) {
      var img = el('img','photo'); img.src=image; img.alt=(p.bildtyp === 'ai' ? 'AI-illustration av ' : '')+p.namn; visual.appendChild(img);
      if (p.bildtyp === 'ai') visual.appendChild(el('p','ai-note','AI-illustration – kan skilja sig från produkten.'));
    } else visual.appendChild(el('div','placeholder','Ingen bild är publicerad ännu.'));
    if (p.kategori) info.appendChild(el('div','type',p.kategori));
    info.appendChild(el('h1','',p.namn));
    if (p.beskrivning) info.appendChild(el('p','',p.beskrivning));
    if (p.passar) info.appendChild(el('p','muted','Passar: '+p.passar+' · Kontrollera alltid modell och mått före köp.'));
    if (buy) { var a=el('a','buy','Till butiken (betald länk)'); a.href=buy; a.target='_blank'; a.rel='sponsored noopener noreferrer'; info.appendChild(a); }
    card.appendChild(visual); card.appendChild(info); content.appendChild(card);
    var recipes=el('section','card'); recipes.appendChild(el('h2','','Recept med tillbehöret'));
    var state=el('p','muted','Laddar recept…'); recipes.appendChild(state); content.appendChild(recipes);
    var paths = Array.isArray(p.recept) ? Array.from(new Set(p.recept.filter(safeRecipe))) : [];
    if (!paths.length) { state.textContent='Inga recept är kopplade till tillbehöret ännu.'; return; }
    getJson('json/recept-index.json').then(function (index) {
      if (!Array.isArray(index.recept)) throw Error();
      var byPath = new Map(index.recept.filter(function (r) { return r && safeRecipe(r.fil) && typeof r.namn === 'string'; }).map(function (r) { return [r.fil,r]; }));
      var matched = paths.map(function (path) { return byPath.get(path); }).filter(Boolean);
      if (!matched.length) { state.textContent='De kopplade recepten kunde inte hittas i receptlistan just nu.'; return; }
      state.remove(); var list=el('ul','recipes');
      matched.forEach(function (r) { var li=el('li'), a=el('a','',name(r.namn)); a.href='recept/'+r.fil; li.appendChild(a); list.appendChild(li); });
      recipes.appendChild(list);
      if (matched.length < paths.length) recipes.appendChild(el('p','muted','Alla kopplade recept kunde inte hittas i receptlistan just nu.'));
    }).catch(function () { state.textContent='Kunde inte hämta kopplade recept. Försök igen senare.'; });
  }).catch(function () { status.textContent='Kunde inte hämta tillbehöret. Försök igen när du är ansluten.'; });
})();
