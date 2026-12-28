#!/usr/bin/env python3
# ============================================================
# tests/test_mobil_inkop_galleri_pris_2026-12-27.py
# ÄGARENS ORDER 2026-12-27 (tre delar):
# 1) "13,20,22" = förslag 13 (pris-varningsroboten), 20 (galleri-
#    roboten), 22 (inköpslista ur kockläget).
# 2) "osynliga chip vid plustecknet i mobilappen ska ej finnas"
#    → app.js bygger ALDRIG FAB-chipmenyn i appen (installerad
#      PWA); recept.js lägger inget kockläge-chip när receptnavet
#      äger knappen; receptnavet flyttas HÖGST UPP i app-läget
#      (det låg skuggat under appdockan – bugg).
# 3) "kolla över mobilapp, bättre layout luftighet" → dockans
#    padding/gap upp, mobilkortens padding/marginaler upp,
#    död #mk-topp-selector fixad → ⬆️ krockar inte längre.
# Kör: python3 tests/test_mobil_inkop_galleri_pris_2026-12-27.py
# ============================================================
import os
import re
import subprocess
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_mobil_inkop_galleri_pris_2026-12-27.py')

# ==================== förslag 22: inköpslista ur kockläget ====================
ink = open('assets/inkopslista.js', encoding='utf-8').read()
krav('inkopslista: publikt API (__MK_INKOP med laggTill/visa/skrivUt)',
     'window.__MK_INKOP = { laggTill: laggTill, visa: visaLista, skrivUt: skrivUt' in ink)
krav('inkopslista: laggTill sparar SKALAD mängd (fält m) + dedupe per namn',
     "l.unshift({ n: String(namn).slice(0, 60), m: mangd ? String(mangd).slice(0, 24)" in ink
     and "if (mangd) gammal.m = mangd;" in ink)
krav('inkopslista: mängden syns i listvyn', "(p.m ? '<span" in ink)

rj = open('assets/recept.js', encoding='utf-8').read()
krav('kockläget: "🛒 Lägg i inköpslistan" i Ställ fram allt-steget (.cmInkop)',
     'class="cmInkop"' in rj and '🛒 Lägg i inköpslistan' in rj)
krav('kockläget: knappen skickar ALLA råvaror med nuvarande skalning till listan',
     'ingList.forEach(function (ig) { if (window.__MK_INKOP.laggTill(ig.namn, ig.mangd)) n++; });' in rj)
krav('kockläget: klick på knappen markerar inte steget (stopPropagation)',
     'e.stopPropagation();' in rj.split("closest('.cmInkop')")[1][:200])

# jsdom-beteende (kockläget renderar knappen)
rn = subprocess.run(['node', '.jsdomtest/test_kock_beteende.js'], capture_output=True, text=True, timeout=120)
krav('jsdom: kockläget renderar .cmInkop + allt annat beteende', rn.returncode == 0,
     (rn.stderr or rn.stdout)[-300:])

# ==================== förslag 20: galleri-roboten ====================
gr = open('.github/workflows/galleri-robot.py', encoding='utf-8').read()
krav('galleri-robot: skannar images/recept + matchar mot receptfil',
     "glob.glob('images/recept/*.jpg')" in gr)
krav('galleri-robot: äger ENDAST _auto-poster (ägarens bilder rörs aldrig)',
     "'_auto': True" in gr and "b.get('_auto')" in gr)
r1 = subprocess.run(['python3', '.github/workflows/galleri-robot.py'], capture_output=True, text=True, timeout=120)
krav('galleri-robot: körning ok', r1.returncode == 0, r1.stderr[-200:])
krav('galleri-robot: idempotent (0 nya i andra körningen)', '· 0 nya sedan förra körningen' in r1.stdout, r1.stdout[-120:])
g = open('json/galleri.json', encoding='utf-8').read()
n_auto = g.count('"_auto": true')
krav('galleri.json: receptbilder inlagda (≥ 40 _auto-poster)', n_auto >= 40, str(n_auto))
krav('galleri.json: poster pekar på riktiga recept (recept/…-länkar)',
     '"recept": "recept/' in g)
krav('galleri.json: schema stämmer med galleri.html (src/text/recept)',
     all(k in g for k in ('"src": "images/recept/', '"text"')))

# RSS: steg8 läser galleri.json (de 5 senaste bilderna)
sj = open('.github/workflows/sjalvlakning.py', encoding='utf-8').read()
krav('steg8 rss: läser galleri-robotens _auto-poster → "🖼️ Ny bild"-poster',
     'GALLERI-ROBOTENS BILDER' in sj and "'_auto'" in sj and '🖼️ Ny bild' in sj)
krav('rss.xml: innehåller 5 galleribild-poster nu',
     open('rss.xml', encoding='utf-8').read().count('🖼️ Ny bild') == 5)
yml = open('.github/workflows/galleri.yml', encoding='utf-8').read()
krav('galleri.yml: push + cron + dispatch, committar bara galleri.json',
     'push' in yml and 'cron' in yml and 'workflow_dispatch' in yml and 'git add json/galleri.json' in yml)

# ==================== förslag 13: pris-varningsroboten ====================
pr = open('.github/workflows/pris-varningar.py', encoding='utf-8').read()
krav('pris-robot: läser prishistoriken (rör den ALDRIG)',
     'json/prishistorik.json' in pr and "'serier'" in pr)
krav('pris-robot: samma gram-logik som kalkyl.js (msk/tsk/dl + ägg 60 g)',
     "UNITS = {'g': 1, 'gram': 1, 'kg': 1000" in pr and 'return n * 60' in pr)
krav('pris-robot: flaggar recept ≥10 % kostnadsuppdrag/portion',
     'GRANS = 10.0' in pr and 'procent >= GRANS' in pr)
r2 = subprocess.run(['python3', '.github/workflows/pris-varningar.py'], capture_output=True, text=True, timeout=120)
krav('pris-robot: körning ok', r2.returncode == 0, r2.stderr[-200:])
pv = open('json/prisvarningar.json', encoding='utf-8').read()
krav('prisvarningar.json: robotägd med varningar + råvaror i rörelse',
     '"varningar"' in pv and '"ragor"' in pv and '"_plats"' in pv)
st = open('status.html', encoding='utf-8').read()
krav('status.html: 💰 Prisvarningar-sektionen läser json/prisvarningar.json',
     '💰 Prisvarningar' in st and 'json/prisvarningar.json' in st)
yml2 = open('.github/workflows/pris-varningar.yml', encoding='utf-8').read()
krav('pris-varningar.yml: push + cron + dispatch, committar bara prisvarningar.json',
     'cron' in yml2 and 'git add json/prisvarningar.json' in yml2)

# ==================== mobilappen: osynliga chip + luftighet ====================
app = open('assets/app.js', encoding='utf-8').read()
krav('app.js: FAB-chipmenyn byggs ALDRIG i appen (installerad PWA)',
     'if (arPwa) return;' in app and 'osynliga chip vid plustecknet' in app)
krav('recept.js: inget kockläge-chip när receptnavet äger knappen',
     'window.__MK_RECEPTNAV_LOADED || document.getElementById(\'mk-rnav\')' in rj)
rnv = open('assets/receptnav.js', encoding='utf-8').read()
krav('receptnav: verktygsraden HÖGST UPP i app-läget (låg skuggad under dockan)',
     'body.mk-has-bottomnav #mk-rnav{top:0;bottom:auto;' in rnv and 'padding-top:62px' in rnv)
sjs = open('assets/site.js', encoding='utf-8').read()
krav('site.js: död #mk-topp-selector fixad + dublettknappen borta – ⬆️ krockar inte längre',
     "b.id = 'mk-topp'" not in sjs and 'body.mk-has-bottomnav #mk-top{bottom:86px!important;}' in sjs)
krav('site.js: appdockan luftig (padding 9px, gap 3, flikar 8px, body 86px)',
     "'padding:9px 4px calc(9px + env(safe-area-inset-bottom,0px));overflow-x:visible;'" in sjs
     and 'gap:3px;' in sjs and 'body.mk-has-bottomnav{padding-bottom:86px!important;}' in sjs)
dc = open('assets/design.css', encoding='utf-8').read()
krav('design.css: mobil luftighet (body 15px, kort 16/14 + marginal 18px, radavstånd)',
     'body { padding: 15px !important;' in dc and 'padding: 16px 14px !important; margin-bottom: 18px !important;' in dc
     and 'ol li, ul li { margin-bottom: 4px; line-height: 1.6; }' in dc)

# ==================== sw ====================
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v316)', bool(re.search(r'maskinkok-v(31[6-9]|3[2-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_mobil_inkop_galleri_pris_2026-12-27.py' % FEL)
    sys.exit(1)
print('✅ mobilapp städad + förslag 13/20/22 komplett (galleri, prisvarningar, inköpslista ur kockläget)')
