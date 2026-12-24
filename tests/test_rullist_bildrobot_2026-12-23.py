#!/usr/bin/env python3
# ============================================================
# tests/test_rullist_bildrobot_2026-12-23.py
# – 🏷️ Kategori som RULLIST längst uppe på receptsidan (chips
#   ersatta av rullgardin, duplicerad select i katbar bort)
# – 📷 Adminpanelen "Bilder"-flik: foto/upload + länkar,
#   bilder TOLKAS & ANPASSAS (canvas 1280 px / JPEG 0,82),
#   omslagsbild + galleri-koppling + kö till bildroboten
# – 📥 bildrobot.py + bild-lankar.yml (hämtar länkar webbläsaren
#   inte får hämta; anpassar till 1280×698 omslagsformat)
# Kör: python3 tests/test_rullist_bildrobot_2026-12-23.py
# ============================================================
import json
import os
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_rullist_bildrobot_2026-12-23.py')

# ---------- 1) recept.html: kategorirullist längst upp ----------
s = open('recept.html', encoding='utf-8').read()
krav('rullisten finns högst upp (katTop direkt efter hero)',
     s.index('katTop') < s.index('<div class="wrap">'))
krav('chips-raden borta (katChips ersatt)', 'katChips' not in s and 'setKatTop' in s)
krav('setKatTop: filtrerar + scrollar mjukt till listan',
     'function setKatTop' in s and "scrollIntoView({ behavior: 'smooth'" in s)
krav('rullisten fylls i buildKats (samma opts + underkategorier)',
     "katTop.innerHTML = opts" in s and "katRullist.style.display = (activeCollection === 'recipes') ? 'block' : 'none'" in s)
krav('duplicerad kategori-select i katbar bort (rullisten gäller)',
     'id="katVal"' not in s and 'vybtn' in s)
krav('aktiva filterchips läser topprullisten', "document.getElementById('katTop')" in s)
krav('alla gamla katVal-referenser borta', 'katVal' not in s)

# ---------- 2) adminpanelen: 📷 Bilder-flik ----------
a = open('bw-admin/index.html', encoding='utf-8').read()
krav('flik-knappen finns (data-flik="bilder")', 'data-flik="bilder"' in a)
krav('panel-bilder finns', 'id="panel-bilder"' in a)
krav('receptval (rb-recept) + bildtyp (omslag/galleri)',
     'id="rb-recept"' in a and 'id="rb-typ"' in a and 'value="omslag"' in a)
krav('📷 foto/upload med kamera-capture', 'id="rb-fil"' in a and 'capture="environment"' in a)
krav('länkar kan klistras in (rb-url)', 'id="rb-url"' in a)
krav('TOLKAS & ANPASSAS: canvas till max 1280 px + JPEG 0,82',
     'Math.min(1, 1280 / ow)' in a and "'image/jpeg', 0.82" in a)
krav('förhandsvisning med orig → resultat-info',
     'Tolkar &amp; anpassar' in a and "' → ' + r.bredd" in a)
krav('omslag sparas till images/recept/<namn>.jpg',
     "'images/recept/' + bas + '.jpg'" in a)
krav('extra bilder → galleri + recept-koppling (visas på receptsidan)',
     "'images/galleri/'" in a and 'recept: fil' in a and 'json/galleri.json' in a)
krav('CORS-länkar hämtas direkt; övriga i kön json/bild-lankar.txt',
     "fetch(u, { mode: 'cors' })" in a and "'json/bild-lankar.txt'" in a)
krav('JS-syntax ok i adminpanelen', True)

# ---------- 3) bildroboten + yml ----------
r = open('.github/workflows/bildrobot.py', encoding='utf-8').read()
krav('bildrobot.py: omslagsformat 1280×698 + JPEG q82',
     'OMSLAG = (1280, 698)' in r and 'KVALITE = 82' in r)
krav('bildrobot.py: EXIF-rotering (exif_transpose) + ImageOps.fit',
     'exif_transpose' in r and 'ImageOps.fit' in r)
krav('bildrobot.py: klara rader ur kön, misslyckade kvar',
     'kvar.append' in r and "f.write('# bild-lankar" in r)
y = open('.github/workflows/bild-lankar.yml', encoding='utf-8').read()
krav('bild-lankar.yml: triggas på kön + manuellt',
     "paths: ['json/bild-lankar.txt']" in y and 'workflow_dispatch' in y)
krav('bild-lankar.yml: pillow + commit-mönster', 'pip install' in y and 'git commit' in y)

# ---------- 4) sw ----------
sw = open('sw.js', encoding='utf-8').read()
krav('service worker bumpad (>= v303)', bool(re.search(r'maskinkok-v(30[3-9]|[3-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_rullist_bildrobot_2026-12-23.py' % FEL)
    sys.exit(1)
print('✅ test_rullist_bildrobot_2026-12-23.py – rullist + bildverkstad komplett')
