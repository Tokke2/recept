#!/usr/bin/env python3
# ============================================================
# tests/test_kock_scroll_2026-12-26.py
# – ÄGARENS ORDER 2026-12-26 (två iPhone-skärmdumpar):
# 1. "Osynlig ruta i nedre högra hörnet" → app.js FAB-menyn kollapsar
#    när den är stängd (fab-item max-height:0 – inget osynligt block)
# 2. "Vänster hörn döljs tema knapp av settingsknapp" → egna höjder
#    för ↑/tema/syn-knapparna (!important) + över dockan i app-läge
# 3. "Steg ska visas mindre. Anpassa text för skärm, ej lös sida,
#    endast scroll ner upp, ej sida" → kockläget i SCROLL-LÄGE: alla
#    steg i en scrollbar lista med kompakt text (clamp 1,02–1,4 rem),
#    ingen sidbläddring (ingen ←/→/prickar/svep), tryck = markera
# 4. "Checklista för ingredienser man mätt upp" → kryssrutor i
#    ingrediens-steget (mk-cock-avb-lagret, räknare n/N, synkas med
#    🧾-panelen + röstbockningen)
# 5. "Val av maskiner man har är steg 1" → "🔧 STEG 1:" etikett
# 6. "Kategoriroboten ska läsa av hela receptet och lägga recepten
#    rätt" → auto_flytt() läser HELA receptet med HELA ORD (sockerkaka
#    ≠ saft!) + proteinsockerkaka flyttad saft/ → bakning/ med stub
# 7. "Länk till adminpanelen här, ej på sidan" → index.html-länken
#    bort; 🔒 Admin-tab i APP-DOCKAN (bottenlage) i stället
# Kör: python3 tests/test_kock_scroll_2026-12-26.py
# ============================================================
import os
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_kock_scroll_2026-12-26.py')

# ---------- 7) admin-länken: bort från sidan, in i dockan ----------
idx_html = open('index.html', encoding='utf-8').read()
krav('index.html: ingen Adminpanel-länk längre (ej på sidan)', 'bw-admin/' not in idx_html)
st = open('assets/site.js', encoding='utf-8').read()
krav('site.js: 🔒 Admin-tab i APP-DOCKAN (endast bottenlage)', 'adm.href = root + \'bw-admin/\'' in st and 'if (bottenlage) {' in st and "🔒 <span>Admin</span>" in st)
krav('dockan även på receptsidor i app-läge (ägarens skärmdump)',
     'var bottenlage = isApp && !isRattPage;' in st)

# ---------- 1) FAB: osynlig rutan kollapsar ----------
app = open('assets/app.js', encoding='utf-8').read()
krav('FAB stängd: fab-item max-height:0 + overflow:hidden (ingen osynlig ruta)',
     'max-height:0;overflow:hidden' in app)
krav('FAB öppen: max-height:60px (kollaps-animation)',
     '#mk-fab.open .fab-item{opacity:1;transform:none;pointer-events:auto;max-height:60px;}' in app)
krav('FAB lyfts över dockan i app-läge', 'body.mk-has-bottomnav #mk-fab{bottom:84px!important;}' in app)

# ---------- 2) knappstacken vänster ----------
krav('tema-knappen: egen höjd (bottom:70px!important)', '.mk-tema-knapp{bottom:70px!important;}' in st)
krav('syn-knappen: egen höjd (bottom:126px!important)', '#mk-syn-knapp{bottom:126px!important;}' in st)
krav('app-läge: stacken lyfts över dockan (tema 134 / syn 190 / topp 86)',
     'body.mk-has-bottomnav .mk-tema-knapp{bottom:134px!important;}' in st and
     'body.mk-has-bottomnav #mk-syn-knapp{bottom:190px!important;}' in st and
     'body.mk-has-bottomnav #mk-top{bottom:86px!important;}' in st)

# ---------- 3+4+5) kockläget: scroll-läge ----------
rj = open('assets/recept.js', encoding='utf-8').read()
krav('scroll-läge: #cmLista med ALLA steg som kort (.cmKort per steps-index)',
     "querySelectorAll" not in '' and "id=\"cmLista\"" in rj and "steps.map(function (st2, i2)" in rj and "class=\"cmKort" in rj)
krav('stegen visas MINDRE (clamp 1,02–1,4 rem i stället för 1,5–2,5)',
     "clamp(1.02rem,2.9vw,1.4rem)" in rj and "clamp(1.5rem,4.5vw,2.5rem)" not in rj)
krav('ingen sidbläddring: ←/→-knappar + prickar + svep borta',
     "querySelector('#cmPrev')" not in rj and "querySelector('#cmNext')" not in rj
     and 'querySelectorAll(\'.cmDot\')' not in rj and 'overlay.__mkSwipe' not in rj)
krav('endast scroll ner/upp: #cmLista overflow-y:auto + scroll-restore vid omrendering',
     "id=\"cmLista\" style=\"flex:1;overflow-y:auto" in rj and 'var scY = 0;' in rj and 'scN.scrollTop = scY' in rj)
krav('tryck på steg = markera (kortklick → idx + paintAktiv)', "closest('.cmKort')" in rj and 'function paintAktiv' in rj)
krav('navigering utan sidbyte: next/prev → paintAktiv(true)',
     'function next() { if (idx < steps.length - 1) { steps[idx].done = true; idx++; save(); paintAktiv(true); } }' in rj)
krav('✅ Klart!-knappen bevarar lagat-logiken', "id=\"cmKlar\"" in rj and 'saved.cooked = (saved.cooked || 0) + 1' in rj)
krav('🔊 Läs upp läser AKTIVT steg live', 'speak(steps[idx].plain)' in rj)
krav('progress + "Steg X av Y" uppdateras utan omrendering',
     'id="cmProgIn"' in rj and 'id="cmStegLbl"' in rj and "lbl.textContent = 'Steg ' + (idx + 1)" in rj)
krav('checklista: kryssrutor "mätt upp" i ingrediens-steget',
     'class="cmMatt" data-namn=' in rj and '☑️ Bocka av det du mätt upp' in rj)
krav('checklistan synkas med 🧾-panelen + röstbockningen (samma lager mk-cock-avb)',
     'function syncMatt' in rj and ".cmMatt, .cmIngBox" in rj and 'sattAvbock(mattNyckel(ig.namn), true)' in rj and 'sattAvbock(mattNyckel(ing.namn), box.checked)' in rj)
krav('räknare n/N mätt upp (cmMattRak)', 'cmMattRak' in rj)
krav('maskinvalet = STEG 1', '<b>🔧 STEG 1:</b> Vilken maskin eller vilka maskiner använder du?' in rj)

# ---------- 6) kategoriroboten läser hela receptet ----------
ks = open('.github/workflows/kategori-sort.py', encoding='utf-8').read()
krav('robot: _fulltext (slänger script/style + taggar)', 'def _fulltext' in ks)
krav('robot: HELA ORD-matchning (\\b – sockerkaka ≠ saft)', 'def _hela_ord' in ks and "re.escape(ord_)" in ks)
krav('robot: auto_flytt() före flytt() (läsa av hela receptet → lägga rätt)',
     'def auto_flytt' in ks and 'auto_flytt()          # 🏷️ läs hela recepten först' in ks)
krav('robot: flyttar bara när nuvarande kategori har NOLL viktad poäng (aldrig på gissning)',
     'poang.get(kat_mapp, 0.0) == 0 and poang[basta] >= 1.0' in ks and 'rel not in FLYTT_TABELL' in ks)
krav('proteinsockerkaka i flytt-tabellen → bakning',
     "'saft/proteinsockerkaka.html': ('bakning', 'sockerkaka = bakning & fika')" in ks)
krav('varnings-heuristiken läser fulltext viktat med identitetsregeln',
     'gissat = (_basta if _bp.get(_basta, 0.0) >= 1.0' in ks)
krav('flyttad: recept/bakning/proteinsockerkaka.html finns',
     os.path.exists('recept/bakning/proteinsockerkaka.html'))
stub = open('recept/saft/proteinsockerkaka.html', encoding='utf-8').read()
krav('gamlas adressen = stub vidarebefordran', 'STUB - receptet har flyttat' in stub[:400])
krav('og-bilden flyttad med (bakning--proteinsockerkaka.jpg)',
     os.path.exists('images/og/bakning--proteinsockerkaka.jpg') and
     not os.path.exists('images/og/saft--proteinsockerkaka.jpg'))
r2 = open('recept/bakning/proteinsockerkaka.html', encoding='utf-8').read()
krav('receptet: kategori-meta = bakning', 'name="recept:kategori" content="bakning"' in r2)
krav('gamlas receptlänkar uppdaterade (referensrättning) – stublänk pekar på nya vägen',
     'bakning/proteinsockerkaka.html' in stub)

# ---------- 8) sw ----------
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v310)', bool(re.search(r'maskinkok-v(310|3[1-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_kock_scroll_2026-12-26.py' % FEL)
    sys.exit(1)
print('✅ test_kock_scroll_2026-12-26.py – scroll-läge + checklista + dock-admin + kategorirobot komplett')
