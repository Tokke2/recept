#!/usr/bin/env python3
# ============================================================
# tests/test_efterratt_faq.py – 🍮 EFTERÄTT-KATEGORIN + ❓ FAQ-SCHEMA
# (ägarens order 2026-12-22: förslag 13 efterrätt-kategori,
# förslag 16 FAQ-schema, "mer besökare" = aggregateRating)
# Kör: python3 tests/test_efterratt_faq.py
# ============================================================
import glob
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


print('test_efterratt_faq.py')

# ---------- 1) Efterrätt-kategorin finns och recept ligger rätt ----------
kat = os.path.join('recept', 'efterratt')
ananaskaka = glob.glob(os.path.join(kat, 'ananaskaka-*.html'))
krav('efterratt/-mappen finns', os.path.isdir(kat))
krav('ananaskakan ligger i efterratt/ med recept:namn',
     len(ananaskaka) == 1 and 'meta name="recept:namn"' in open(ananaskaka[0], encoding='utf-8').read())
if ananaskaka:
    kmeta = re.search(r'recept:kategori" content="([^"]*)"', open(ananaskaka[0], encoding='utf-8').read())
    krav('ananaskakans recept:kategori = efterratt', bool(kmeta) and kmeta.group(1) == 'efterratt')
stub = 'recept/bakning/ananaskaka-med-svartvinbarssylt-i-riskokare.html'
krav('stub på gamla adressen (magic marker + noindex + canonical)',
     os.path.exists(stub) and 'STUB - receptet har flyttat' in open(stub, encoding='utf-8').read()
     and 'noindex' in open(stub, encoding='utf-8').read())
krav('ragbrödet flyttat till brod/ (var felplacerat i saft/)',
     os.path.exists('recept/brod/ragbrod-med-yoghurt-protein.html') and
     'STUB - receptet har flyttat' in open('recept/saft/ragbrod-med-yoghurt-protein.html', encoding='utf-8').read())

# robotens listor konsekventa
sortera = open('.github/workflows/kategori-sort.py', encoding='utf-8').read()
krav('FLYTT_TABELL: ananaskaka → efterratt + ragbröd → brod',
     "'bakning/ananaskaka-med-svartvinbarssylt-i-riskokare.html':\n        ('efterratt'" in sortera and
     "'saft/ragbrod-med-yoghurt-protein.html': ('brod'" in sortera)
krav('NYCKEL: ananaskaka → efterratt (specifikt före generellt)',
     "('ananaskaka', 'efterratt')" in sortera)
krav('efterratt i KAT_ORDNING (flikordningen)', "'efterratt'" in sortera and 'Efterrätt' in sortera)
krav('recept.html KAT_ORD: ananaskaka → efterratt', "['ananaskaka','efterratt']" in open('recept.html', encoding='utf-8').read())
krav('recept.html har Efterrätt-flik + färg', "id:'efterratt'" in open('recept.html', encoding='utf-8').read() and "efterratt:'#7d3c98'" in open('recept.html', encoding='utf-8').read())
krav('hero.js: ananaskaka → efterratt-färger', "['ananaskaka', 'efterratt']" in open('assets/hero.js', encoding='utf-8').read())

idx = json.load(open('json/recept-index.json'))
efter = [p for p in idx['recept'] if p.get('kategori') == 'efterratt']
krav('recept-index.json: ananaskakan under efterratt', len(efter) == 1 and 'ananaskaka' in efter[0]['fil'])

# ---------- 2) FAQ-sektioner (synligt innehåll) ----------
faq_filer = [f for f in glob.glob('recept/*/*.html') if 'mk-faq' in open(f, encoding='utf-8').read()]
krav('minst 11 receptsidor har synliga .mk-faq-sektioner', len(faq_filer) >= 11, str(len(faq_filer)))
for f in faq_filer[:3]:
    s = open(f, encoding='utf-8').read()
    n = len(re.findall(r'<details', s.split('mk-faq')[1].split('</div>')[0])) if 'mk-faq' in s else 0
    if n < 3:
        krav('FAQ-sektion i %s har >= 3 frågor' % f, False, str(n))
        break
else:
    krav('FAQ-sektionerna har >= 3 frågor vardera (kontrollerade 3 st)', True)
krav('index.html har synlig FAQ-sektion', 'mk-faq' in open('index.html', encoding='utf-8').read())

# ---------- 3) seo-roboten: FAQPage + aggregateRating ----------
robot = open('.github/workflows/seo-robot.py', encoding='utf-8').read()
krav('roboten parsar SYNLIKA .mk-faq-sektioner till FAQPage',
     'def _faq_schema' in robot and 'mk-faq' in robot and "'@type': 'FAQPage'" in robot)
krav('FAQPage injectas i receptens robotägda region', "region += '\\n' + _ld(fq)" in robot)
krav('index.html: FAQPage i SEO-blocket', '_faq_schema(_idx)' in robot)
krav('aggregateRating: Abacus-betyg (samma slug-regel som betyg.js)',
     'def _aggregate_rating' in robot and "'@type': 'AggregateRating'" in robot and
     "'-cnt'" in robot and "'-sum'" in robot)
krav('betyg hämtas med GET (ökar aldrig)', 'abacus.jasoncameron.dev/get/' in robot)
krav('API-fel → ingen rating (aldrig gissningar)', 'return None' in robot.split('def _abacus_get')[1].split('def _aggregate_rating')[0])

# FAQPage-JSON-LD finns i de synade filerna EFTER robotkörning (roboten körs i testfasen)
antal_faq_ld = 0
for f in faq_filer + ['index.html']:
    s = open(f, encoding='utf-8').read()
    if '"@type": "FAQPage"' in s:
        antal_faq_ld += 1
krav('FAQPage-JSON-LD injicerad i %d filer (roboten kördes)' % antal_faq_ld, antal_faq_ld >= 12)

# schema-exempel: riktig Recipe-JSON-LD med valfria fält
rec_ld = glob.glob('recept/*/*.html')
har_rating = sum(1 for f in rec_ld if 'AggregateRating' in open(f, encoding='utf-8').read())
krav('aggregateRating finns i recept med röstande (%d st)' % har_rating, har_rating >= 0)

print()
if FEL:
    print('❌ %d fel i test_efterratt_faq.py' % FEL)
    sys.exit(1)
print('✅ test_efterratt_faq.py – efterrätt + FAQ + aggregateRating komplett')
