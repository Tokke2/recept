/* Publik katalog – produkterna hanteras endast i adminpanelen. */
(function () {
  'use strict';
  var list = [], grid = document.getElementById('items'), state = document.getElementById('state');
  var search = document.getElementById('search'), category = document.getElementById('category');
  function url(value, image) {
    if (image && /^images\/[a-z0-9_./-]+$/i.test(value || '') && !String(value).split('/').includes('..')) return value;
    try { var u = new URL(value); return u.protocol === 'https:' && !u.username && !u.password ? u.href : ''; } catch (e) { return ''; }
  }
  function element(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  function render() {
    var term = search.value.trim().toLocaleLowerCase('sv');
    var found = list.filter(function (p) {
      return (!category.value || p.kategori === category.value) &&
        (!term || [p.namn,p.beskrivning,p.kategori,p.passar].join(' ').toLocaleLowerCase('sv').indexOf(term) !== -1);
    });
    grid.replaceChildren();
    state.textContent = found.length ? '' : (list.length ? 'Inga tillbehör matchar sökningen.' : 'Inga tillbehör publicerade ännu. Kom gärna tillbaka senare.');
    found.forEach(function (p) {
      var box = element('article','item'), image = url(p.bild, true), link = url(p.lank, false);
      if (image) {
        var img = element('img'); img.src = image; img.alt = (p.bildtyp === 'ai' ? 'AI-illustration av ' : '') + p.namn; img.loading = 'lazy';
        if (typeof p.id === 'string' && p.id) {
          var imageLink = element('a'); imageLink.href = 'tillbehor-detalj.html?id=' + encodeURIComponent(p.id);
          imageLink.setAttribute('aria-label','Visa ' + p.namn); imageLink.appendChild(img); box.appendChild(imageLink);
        } else box.appendChild(img);
        if (p.bildtyp === 'ai') box.appendChild(element('div','ai-note','AI-illustration – kan skilja sig från produkten.'));
      }
      var body = element('div','body');
      if (p.kategori) body.appendChild(element('div','type',p.kategori));
      var heading = element('h2');
      if (typeof p.id === 'string' && p.id) {
        var detail = element('a','detail-link',p.namn);
        detail.href = 'tillbehor-detalj.html?id=' + encodeURIComponent(p.id);
        heading.appendChild(detail);
      } else heading.textContent = p.namn;
      body.appendChild(heading);
      if (typeof p.id === 'string' && p.id) {
        var more = element('a','more','Visa tillbehör och recept →');
        more.href = 'tillbehor-detalj.html?id=' + encodeURIComponent(p.id); body.appendChild(more);
      }
      if (p.beskrivning) body.appendChild(element('p','',p.beskrivning));
      if (p.passar) body.appendChild(element('p','compat','Passar: ' + p.passar + ' · Kontrollera alltid modell och mått före köp.'));
      if (link) { var a = element('a','buy','Till butiken (betald länk)'); a.href = link; a.target = '_blank'; a.rel = 'sponsored noopener noreferrer'; body.appendChild(a); }
      box.appendChild(body); grid.appendChild(box);
    });
  }
  search.addEventListener('input',render); category.addEventListener('change',render);
  fetch('json/tillbehor.json', {cache:'no-store'}).then(function (r) { if (!r.ok) throw Error(); return r.json(); }).then(function (d) {
    list = (Array.isArray(d.tillbehor) ? d.tillbehor : []).filter(function (p) { return p && p.status === 'aktiv' && typeof p.namn === 'string' && p.namn.trim(); });
    Array.from(new Set(list.map(function (p) { return p.kategori; }).filter(Boolean))).sort(function(a,b){return a.localeCompare(b,'sv');}).forEach(function (c) { var o = element('option','',c); o.value=c; category.appendChild(o); });
    render();
  }).catch(function () { state.textContent = 'Kunde inte hämta tillbehören. Försök igen när du är ansluten.'; });
})();
