/* PLATS: /assets/bakpulver.js  (laddas av site.js på RECEPTSIDOR)
   ============================================================
   🧁 BAKPULVER → BIKARBONAT + CITRONSYRA (användarens beställning:
   "alla recept där bakpulver används ska få en omvandling till
   bikarbonat + citronsyra (citronsyra vid behov), likadant som
   jästen har" – ENDAST GRAM).

   · RÅDGIVANDE HJÄLP – ändrar ALDRIG receptets mängder (krav 16).
     Ingen växelknapp som jästhjälpen har: bakpulverraden skrivs
     ALDRIG över, bara en diskret "≈ X g bikarbonat" visas.
   · ENDAST GRAM (användarens regel): alla omräkningar visas i
     gram. Skedmått som står i receptet gram-omvandlas med de
     dokumenterade riktvärdena – ALDRIG påsstorlek/paket ("påse",
     "paket", "pkt" lämnas helt oöversatta, krav 11).
   · Riktvärden (ungefärliga, märks alltid så):
       1 tsk bakpulver ≈ 4 g   · 1 msk ≈ 12 g   · 1 krm ≈ 0,8 g
       1 tsk bikarbonat ≈ 6 g  → 1 tsk bakpulver (4 g) ≈ 3 g bikarbonat
     Faktor: bikarbonat ≈ 3/4 av bakpulverets vikt.
   · CITRONSYRA VID BEHOV (krav 12–15): bikarbonat behöver syra
     för att jäsa. Receptet innehåller sura ingredienser (yoghurt,
     fil, citron, vinäger …) → hjälpen PÅPEKAR det men drar INTE
     slutsatsen att syran räcker utifrån namn ensam (krav 15) –
     alltid "kontrollera / citronsyra vid behov". Ungefärlig
     standardblandning: citronsyra ≈ 3/4 av bikarbonatets vikt
     (stökiometri 3 NaHCO3 : 1 C6H8O7), 50/50 i volym (Samarin).
   · Panel #mk-bakp efter ingredienskortet + diskreta radtips
     (.mk-bakpalt) på bakpulverraderna + stegtips i "Gör så här" +
     kockläges-hjälparen window.__MK_BAKP_ALT (recept.js anropar).
   · Ingenting sparas i filen: buildCleanHtml (redigera.js) städar
     #mk-bakp + .mk-bakpalt ur sparade filer.
   · Visar bara omvandling när mängden går att läsa (gram eller
     skedmått) – inga påhittade siffror (ärlighetsprincipen).
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_BAKP_LOADED) return;
  window.__MK_BAKP_LOADED = true;

  var isRecipePage = (window.__MK_IS_RECIPE !== undefined ? window.__MK_IS_RECIPE : !!document.querySelector('meta[name="recept:namn"]'));
  if (!isRecipePage) return;

  var BAKP_RE = /bakpulver/i;
  /* ej bakpulver: bikarbonatrader själva, bakpulver i andra sammanhang */
  var EJ_RE = /bikarbonat|natriumbikarbonat|natriumhydrogkarbonat/i;
  /* sura ingredienser som TALAR FÖR att syra redan finns – men
     ingrediensnamn ensamma bevisar det INTE (krav 15) */
  var SYRA_RE = /yoghurt|yogurt|youghurt|filmjölk|filmjolk|\bfil\b|kefir|gräddfil|graddfil|creme ?fraiche|crème ?fraîche|surmjölk|surmjolk|kärnmjölk|karnmjolk|citron|lime|vinäger|vinager|ättika|attika|lingon|citronsyra/i;
  /* 🥄 skedmått → gram (ungefärliga riktvärden, aldrig påsgissning) */
  var SKED_G = { tsk: 4, msk: 12, krm: 0.8 };
  /* ⚖️ bakpulver → bikarbonat: 4 g → 3 g (faktor 3/4); citronsyra ≈ 3/4 av bikarbonatet */
  var FAKTOR_BIK = 0.75, FAKTOR_SYRA = 0.75;

  /* 🧪 TESTHOOK: ren matematik för tests/test_bakpulver.js (ingen DOM behövs) */
  window.__MK_BAKP_TEST = { gramAv: gramAv, fmtG: fmtG, FAKTOR_BIK: FAKTOR_BIK, FAKTOR_SYRA: FAKTOR_SYRA, SKED_G: SKED_G };

  function ingTable() {
    var t = document.querySelector('.mk-ing2');
    if (t) return t;
    var cards = document.querySelectorAll('.card');
    for (var i = 0; i < cards.length; i++) {
      var h = cards[i].querySelector('h2');
      if (h && /ingrediens/i.test(h.textContent)) return cards[i].querySelector('table');
    }
    return null;
  }
  function rowName(tr) {
    var td = tr.querySelector('td');
    if (!td) return '';
    var c = td.cloneNode(true);
    c.querySelectorAll('.mg, .mk-rowbtn, .mk-saknas, .mk-prodlank, .drop, .no-print').forEach(function (x) { x.remove(); });
    return c.textContent.replace(/[✕✖]/g, '').trim();
  }
  function qtyCell(tr) { return tr.querySelector('.mg') || tr.querySelectorAll('td')[1] || null; }

  /* Gram UR raden – endast läsbara mängder, inga gissningar:
     "8 g" direkt, eller "2 tsk"/"½ msk" via de dokumenterade
     riktvärdena. "1 påse" → 0 (oöversatt, krav 11). */
  function gramAv(text) {
    text = String(text || '');
    var m = text.match(/([\d.,]+)\s*g\b/i);
    if (m) return parseFloat(m[1].replace(/\s/g, '').replace(',', '.'));
    m = text.match(/([\d.,\/½¼¾]+)\s*(tsk|msk|krm)\b/i);
    if (m) {
      var n = m[1].replace(',', '.');
      var tal = n === '½' ? 0.5 : n === '¼' ? 0.25 : n === '¾' ? 0.75 : parseFloat(evalBrak(n));
      if (!isFinite(tal)) return 0;
      return tal * SKED_G[m[2].toLowerCase()];
    }
    return 0;
  }
  function evalBrak(s) {
    if (s.indexOf('/') === -1) return parseFloat(s);
    var d = s.split('/');
    return (+d[0].replace(',', '.')) / (+d[1].replace(',', '.'));
  }
  function fmtG(n) {
    var r = Math.round(n);
    if (r < 1 && n > 0) r = 1;
    return r + ' g';
  }

  /* Alla äkta bakpulverrader som går att läsa */
  function bakpRader() {
    var tbl = ingTable();
    if (!tbl) return [];
    var ut = [];
    tbl.querySelectorAll('tr').forEach(function (tr) {
      if (tr.classList.contains('total')) return;
      var namn = rowName(tr);
      if (!namn || !BAKP_RE.test(namn) || EJ_RE.test(namn)) return;
      var qc = qtyCell(tr);
      if (!qc) return;
      var g = gramAv(qc.textContent);
      if (!g) return;                                   /* "1 påse" m.m. → avstå, inga gissningar */
      ut.push({ tr: tr, namn: namn, g: g });
    });
    return ut;
  }

  /* Sura ingredienser i hela tabellen? (uppgift, inte garanti) */
  function syraITabellen() {
    var tbl = ingTable();
    return tbl ? SYRA_RE.test(tbl.textContent) : false;
  }

  /* 🏷️ DISKRET RADTIPS på bakpulverraden – " (≈ 3 g bikarbonat)".
     Rådgivande: radens mängd ändras ALDRIG (krav 16). */
  function radTips(rader) {
    rader.forEach(function (rad) {
      var qc = qtyCell(rad.tr);
      if (!qc || qc.querySelector('.mk-bakpalt')) return;
      var s = document.createElement('span');
      s.className = 'mk-bakpalt';
      s.textContent = ' (≈ ' + fmtG(rad.g * FAKTOR_BIK) + ' bikarbonat)';
      s.title = 'Ungefärlig omvandling – 1 tsk bakpulver ≈ 4 g ≈ 3 g bikarbonat. Behöver syra: se hjälpen under ingredienserna. Receptets mängd ändras inte.';
      s.style.cssText = 'color:#5f6e70;font-weight:400;font-size:.88em;white-space:nowrap;';
      qc.appendChild(s);
    });
  }

  /* 🛠️ Panelen skapas på AKTUELLT kort – kalkyl-roboten (och mängdmenyer)
     bygger om ingrediens-tabellen asynkront (.mk-ing2), och sker det
     efteråt följde panelen med den gamla tabellen i sopornas. ensure()
     är SJÄLVLÄKANDE: ser den att panelen inte hänger på rätt tabell
     skapas den om (jfr jästhjälpen, som alltid syns). */
  function skapaBox(card) {
    var box = document.createElement('div');
    box.id = 'mk-bakp';
    box.className = 'no-print';
    box.style.cssText = 'margin-top:10px;padding:12px 16px;background:linear-gradient(135deg,#fdf6ee,#f4fbf6);' +
      'border:1.5px solid #ead9c2;border-radius:12px;font-size:.88rem;';
    card.appendChild(box);
    return box;
  }

  function ensure() {
    var tbl = ingTable();
    if (!tbl) return;
    var rader = bakpRader();
    var card = tbl.closest('.card') || tbl.parentNode;
    var box = document.getElementById('mk-bakp');
    if (!rader.length) {                     /* inget bakpulver just nu */
      if (box) box.style.display = 'none';
      return;
    }
    if (box && box.parentNode !== card) {    /* gamla tabellen byttes ut */
      box.remove();
      box = null;
    }
    if (!box) box = skapaBox(card);
    mala(box, rader);
    radTips(rader);
    stegTips();
  }

  function bygg() { ensure(); }              /* bakåtkompatibelt namn */

  /* Skriver om panelen ENDAST när innehållet ändrats (signatur) –
     vår egen uppdatering får aldrig trigga observatören i nytt jobb. */
  function mala(box, rader) {
    var g = rader.reduce(function (s, x) { return s + gramAv(qcText(x.tr)); }, 0);
    if (!g) { box.style.display = 'none'; return; }
    box.style.display = '';
    var bik = g * FAKTOR_BIK;
    var syra = bik * FAKTOR_SYRA;
    var harSyra = syraITabellen();
    var sig = fmtG(g) + '|' + fmtG(bik) + '|' + (harSyra ? 's' : 'n');
    if (box.dataset.sig === sig) return;     /* inget ändrat → inga skrivningar */
    box.dataset.sig = sig;
    var syraRad = harSyra
      ? '🤍 Receptet innehåller <b>sura ingredienser</b> (t.ex. yoghurt/citron/vinägersläkt) – det talar för att syran redan finns, men <b>ingrediensnamn ensamma bevisar inte att syran räcker</b> – kontrollera mängden. <b>Citronsyra vid behov:</b> ≈ ' + fmtG(syra) + '.'
      : '⚠️ <b>Bikarbonat behöver syra för att jäsa.</b> Receptet saknar tydlig syra – <b>citronsyra vid behov: ≈ ' + fmtG(syra) + '</b> (lös i degvätskan).';
    box.innerHTML =
      '<b>🧁 Bakpulver → bikarbonat + citronsyra</b> <span style="color:#5f6e70;font-size:.8rem;">(ungefärligt · endast gram · rådgivande)</span>' +
      '<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:8px;">' +
        '<span>Receptet just nu: <b>' + fmtG(g) + ' bakpulver</b> ≈ <b style="color:#27ae60;">' + fmtG(bik) + ' bikarbonat</b>' +
        ' + citronsyra vid behov ≈ ' + fmtG(syra) + '</span>' +
      '</div>' +
      '<div style="margin-top:7px;font-size:.85rem;line-height:1.55;">' + syraRad + '</div>' +
      '<div style="margin-top:7px;font-size:.76rem;color:#5f6e70;line-height:1.5;">⚖️ Ungefärliga riktvärden: 1 tsk bakpulver ≈ 4 g · 1 tsk bikarbonat ≈ 6 g · 1 tsk citronsyra ≈ 5 g. Standardblandning 50/50 (Samarin-regeln). ' +
      'Hjälpen är <b>endast rådgivande</b> – receptets originalmängder ändras aldrig, och mängder som bara anges som "påse/paket" översätts inte.</div>';
  }

  function qcText(tr) { var qc = qtyCell(tr); return qc ? qc.textContent : ''; }

  /* 🧑‍🍳 KOCKLÄGETS HJÄLPARE (recept.js anropar): returnerar
     ' (≈ 3 g bikarbonat)' för bakpulverrader som går att läsa –
     ENDAST GRAM, och alltid märkt ungefärlig. */
  window.__MK_BAKP_ALT = function (namn, mangd) {
    namn = String(namn || ''); mangd = String(mangd || '');
    if (!BAKP_RE.test(namn) || EJ_RE.test(namn)) return '';
    if (/bikarbonat/i.test(mangd)) return '';          /* redan nämnd */
    var g = gramAv(mangd);
    if (!g) return '';
    return ' (≈ ' + fmtG(g * FAKTOR_BIK) + ' bikarbonat + citronsyra vid behov)';
  };

  /* 🏷️ STEGTIPS i "Gör så här" – li-rader med läsbar bakpulvermängd
     får samma diskreta tillägg. .mk-bakpalt städas ur sparade filer
     av buildCleanHtml – inget hamnar i receptfilen. */
  function stegTips() {
    document.querySelectorAll('.card ol li, .card ul li').forEach(function (li) {
      if (li.querySelector('.mk-bakpalt')) return;
      var t = li.textContent;
      if (!BAKP_RE.test(t) || EJ_RE.test(t)) return;
      var g = gramAv(t);
      if (!g) return;
      var s = document.createElement('span');
      s.className = 'mk-bakpalt';
      s.textContent = ' (≈ ' + fmtG(g * FAKTOR_BIK) + ' bikarbonat)';
      s.style.cssText = 'color:#5f6e70;font-weight:400;font-size:.88em;';
      li.appendChild(s);
    });
  }

  /* 🔁 SJÄLVLÄKNING: tabellen kan byggas om NÄR SOM HELST (kalkyl-roboten,
     mängdmenyer, språkroboten) – observatören ser till att panelen,
     radtipsen och stegtipsen alltid sitter på den rådande tabellen.
     ensure() skriver inget när allt redan står rätt → ingen loop. */
  var koKopplad = false, koVantar = 0;
  function observera() {
    if (koKopplad || typeof MutationObserver === 'undefined') return;
    var ko = new MutationObserver(function () {
      if (koVantar) return;
      koVantar = setTimeout(function () {
        koVantar = 0;
        try { ensure(); } catch (e) {}
      }, 250);
    });
    ko.observe(document.body, { childList: true, subtree: true });
    koKopplad = true;
  }
  var forsok = 0;
  var iv3 = setInterval(function () {
    forsok++;
    try { ensure(); } catch (e) {}
    var box = document.getElementById('mk-bakp');
    if (box && box.parentNode) { observera(); clearInterval(iv3); }
    else if (forsok > 20) { observera(); clearInterval(iv3); }
  }, 400);
  window.__MK_BAKP_REKALKYL = ensure;   /* andra moduler kan be om en rensning */
})();
