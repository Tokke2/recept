#!/usr/bin/env python3
# ============================================================
# tests/test_food_sections.py – 🗂️ receptsektionerna & index
# Krav 25–29: baconmuffins under recept/bakning/ (gamla adressen =
# omdirigering, inte i index/sitemap), ris under recept/tillbehor/
# med båda ananaskaka-länkarna rätta, index 40 aktiva recept,
# sitemap 56 adresser, omslagsbild till ALLA recept.
# Kör: python3 tests/test_food_sections.py
# ============================================================
import glob
import json
import os
import re
import sys
import urllib.parse

FEL = 0


def krav(namn, ok):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn)
    if not ok:
        FEL += 1


print('test_food_sections.py')

# ── krav 25: baconmuffins kanoniskt under recept/bakning/ ──
NY_BACON = 'recept/bakning/baconmuffins-med-turkisk-yoghurt.html'
GAM_BACON = 'recept/saft/baconmuffins-med-turkisk-yoghurt.html'
krav('baconmuffins finns på recept/bakning/', os.path.exists(NY_BACON))
h = open(NY_BACON, encoding='utf-8') if os.path.exists(NY_BACON) else []
html_b = open(NY_BACON, encoding='utf-8').read() if os.path.exists(NY_BACON) else ''
krav('baconmuffins har kategori=bakning',
     'name="recept:kategori" content="bakning"' in html_b)
krav('baconmuffins PLATS-kommentar pekar på bakning',
     'PLATS: /recept/bakning/baconmuffins-med-turkisk-yoghurt.html' in html_b)

# ── krav 26: gamla adressen = omdirigering, inte i index/sitemap ──
stub = open(GAM_BACON, encoding='utf-8').read() if os.path.exists(GAM_BACON) else ''
krav('gamla baconmuffins-adressen är en stub/omdirigering',
     'STUB - receptet har flyttat' in stub and 'bakning/baconmuffins' in stub)
idx = json.load(open('json/recept-index.json', encoding='utf-8'))
filer = [r['fil'] for r in idx['recept']]
krav('gamla baconmuffins-adressen finns INTE i index',
     'saft/baconmuffins-med-turkisk-yoghurt.html' not in filer)
sm = open('sitemap.xml', encoding='utf-8').read()
krav('gamla baconmuffins-adressen finns INTE i sitemap',
     'saft/baconmuffins' not in sm)
krav('nya baconmuffins-adressen finns i sitemap',
     'recept/bakning/baconmuffins-med-turkisk-yoghurt.html' in sm)

# ── krav 28: ris under recept/tillbehor/ + ananaskaka-länkarna ──
RIS = 'recept/tillbehor/kokt-ris-i-riskokare-500-g-ris-1000-g-vatten.html'
krav('risreceptet finns under recept/tillbehor/', os.path.exists(RIS))
GAM_RIS = 'recept/varmratt/kokt-ris-i-riskokare-500-g-ris-1000-g-vatten.html'
gam_ris = open(GAM_RIS, encoding='utf-8').read() if os.path.exists(GAM_RIS) else ''
krav('gamla ris-adressen är en stub/omdirigering (som baconmuffins)',
     'STUB - receptet har flyttat' in gam_ris and 'tillbehor/kokt-ris' in gam_ris)
hr = open(RIS, encoding='utf-8').read()
krav('risreceptet har kategori=tillbehor',
     'name="recept:kategori" content="tillbehor"' in hr)
ananaskaka = re.findall(r'href="[^"]*ananaskaka[^"]*"', hr)
krav('risreceptet har två ananaskaka-länkar', len(ananaskaka) == 2)
krav('båda ananaskaka-länkarna → ../efterratt/ananaskaka-med-svartvinbarssylt-i-riskokare.html (ananaskakan bor i efterratt/ sedan flytten)',
     len(ananaskaka) == 2 and all('../efterratt/ananaskaka-med-svartvinbarssylt-i-riskokare.html' in a for a in ananaskaka))
krav('trasiga "ananaskaka.html"-länkar borta', 'href="ananaskaka.html"' not in hr)

# maträttskopplingen (admin kan koppla riset till rätt del)
mj = json.load(open('json/matratter.json', encoding='utf-8'))
delar = {d['fil'] for r in mj['ratter'] for d in r['delar']}
krav('maträtten pekar riset på tillbehor-sökvägen',
     'tillbehor/kokt-ris-i-riskokare-500-g-ris-1000-g-vatten.html' in delar)
ratt = open('ratter/ris-med-flaskytterfille.html', encoding='utf-8').read()
krav('ratter-sidans ratt:delar-meta pekar på tillbehor-sökvägen',
     'tillbehor/kokt-ris-i-riskokare-500-g-ris-1000-g-vatten.html' in ratt)

# ── krav 28: index & sitemap följer receptfilerna (robotarnas antal – inga fasta tal) ──
aktiva = []
for f in sorted(glob.glob('recept/*.html') + glob.glob('recept/*/*.html')):
    if os.path.basename(f).upper().startswith('MALL'):
        continue
    if 'STUB - receptet har flyttat' not in open(f, encoding='utf-8').read(400):
        aktiva.append(f.split('/', 1)[1] if '/' in f else f)
krav('recept-index innehåller exakt de %d aktiva recepten' % len(aktiva),
     sorted(filer) == sorted(aktiva))
krav('index pekar baconmuffins på bakning',
     'bakning/baconmuffins-med-turkisk-yoghurt.html' in filer)
krav('index pekar riset på tillbehor',
     'tillbehor/kokt-ris-i-riskokare-500-g-ris-1000-g-vatten.html' in filer)
sm_rec = sum(1 for u in re.findall(r'<loc>([^<]+)</loc>', sm) if '/recept/recept/' in u)
krav('sitemap har en recept-post per aktivt recept (%d)' % sm_rec,
     sm_rec == len(aktiva))

# ── krav 29: omslagsbild till ALLA recept (samma filnamn i images/recept/) ──
saknar = [f for f in filer
          if not os.path.exists('images/recept/%s.jpg' % os.path.splitext(os.path.basename(f))[0])]
krav('alla %d aktiva recept har omslagsbild i images/recept/ (saknas: %s)' % (len(filer), saknar),
     not saknar)
mj_ids = [r['id'] for r in mj['ratter']]
saknar_m = [i for i in mj_ids if not os.path.exists('images/recept/%s.jpg' % i)]
krav('alla maträtter har omslagsbild', not saknar_m)

# og:bilder – inga trasiga referenser på receptsidorna
trasiga = []
for f in filer:
    p = os.path.join('recept', f)
    hh = open(p, encoding='utf-8').read()
    o = re.search(r'property="og:image" content="([^"]+)"', hh)
    if not o:
        continue
    lok = o.group(1).replace('https://tokke2.github.io/recept/', '').lstrip('/')
    if not os.path.exists(urllib.parse.unquote(lok)):
        trasiga.append(f)
krav('inga trasiga og:bilder på receptsidorna (%s)' % trasiga, not trasiga)

# ── 🩹 og-robot self-heal (förslag 7, 2026-12-15) ──
og = open('.github/workflows/ogbilder.py', encoding='utf-8').read()
krav('og-roboten har self-heal (döda pekare pekas om på aktuell bild)',
     'SELF-HEAL' in og and '_lokalt' in og)
krav('self-heal genererar bilden om den själv saknas',
     og.count('bygg(titel, ut)') >= 2)
krav('og-URL:er byggs med quote() (mellanslag → %20, giltig URL)',
     'quote(slug)' in og)
krav('og-roboten rapporterar självläkta pekare',
     'självläkta pekare' in og)

# ── 📸 FOTO-FÖRST og-kort (förslag 13, 2026-12-15) ──
krav('og-roboten bygger FOTO-kort ur receptets omslagsbild (ImageOps.fit 1200x630)',
     'def foto_kort' in og and 'ImageOps.fit' in og and '(1200, 630)' in og)
krav('liten logga i hörnet på foto-korten (emblem-paste nere höger)',
     "resize((140, 140))" in og and '1200 - 140 - 24' in og)
krav('titel-kortet finns kvar som reserv när omslagsbilden saknas',
     'bygg(titel, ut)' in og and "else:\n                bygg(titel, ut)" in og.replace('bygg(titel, ut)', 'bygg(titel, ut)', 1))
try:
    from PIL import Image as _PImage
    import glob as _glob
    _ex = sorted(_glob.glob('images/og/*.jpg'))
    _im = _PImage.open(_ex[0])
    krav('og-korten är riktiga 1200x630-JPEG (%d st)' % len(_ex),
         _im.size == (1200, 630) and len(_ex) >= 20)
except Exception as _e:   # 🛠️ PIL saknas i miljön (pip install pillow) eller trasiga kort
    krav('og-korten är riktiga 1200x630-JPEG (FEL: %s)' % _e, False)

print()
if FEL:
    print('❌ %d fel i test_food_sections.py' % FEL)
    sys.exit(1)
print('✅ test_food_sections.py – alla krav passerade')
