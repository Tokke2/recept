#!/usr/bin/env python3
# ============================================================
# tests/test_lankknapp_frallor40_2026-12-23.py
# – 🔄 "Uppdatera från länken"-knappen i ingrediens-redigeraren
#   (grå/disabled tills länk klistrats in → orange; Axfood-API
#   för Willys/Hemköp + Open Food Facts-reserv för övriga)
# – 🥯 Frallor: 40 g yoghurt + 350 g vatten (ägarens siffror)
# Kör: python3 tests/test_lankknapp_frallor40_2026-12-23.py
# ============================================================
import json
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_lankknapp_frallor40_2026-12-23.py')

# ---------- 1) Uppdatera-knappen i ingredienser.html ----------
s = open('ingredienser.html', encoding='utf-8').read()
krav('knappen finns i redigeringsdialogen (ei-upd)', 'id="ei-upd"' in s)
krav('grå + disabled från start (#ecf0f1/#95a5a6 + disabled-attribut)',
     'id="ei-upd" disabled' in s and '#95a5a6' in s)
krav('grå → orange när länk klistrats in (eiUpdLage + regex-check av länk)',
     'function eiUpdLage' in s and 'https?' in s and "eiUpd.disabled = !ok" in s)
krav('e-orange läge (#e67e22) vid giltig länk', "'#e67e22'" in s)
krav('input-lyssnare på ei-lank (aktiveras vid klistra in)',
     "bg.querySelector('#ei-lank').addEventListener('input', eiUpdLage)" in s)
krav('updFranLanken finns (hämtar infon från länken)', 'async function updFranLanken' in s)
krav('Willys/Hemköp: samma Axfood-API som roboten (/axfood/rest/p/ + _ST/_KG/_EA-kod)',
     '/axfood/rest/p/' in s and 'ST|KG|EA' in s)
krav('Axfood-parning: comparePrice + nutrientHeaders (basis 100)',
     'comparePriceUnit' in s and 'nutrientHeaders' in s and 'nutrientBasisQuantity' in s)
krav('fyller alla EU-fält (kcal/prot/kolh/fett/matat/socker/fiber/salt)',
     all(x in s for x in ("'ei-kcal'", "'ei-prot'", "'ei-kolh'", "'ei-fett'", "'ei-matat'", "'ei-socker'", "'ei-fiber'", "'ei-salt'")))
krav('OFF-reserv (search.openfoodfacts.org) för ICA/andra butiker',
     'search.openfoodfacts.org' in s and 'Open Food Facts: ' in s)
krav('reserv-text om CORS (spara → roboten fyller i)',
     'importroboten hämtar pris & näring automatiskt' in s)
krav('resultatspan + knapp-återställning (ei-updres, updLage)',
     'id="ei-updres"' in s and 'if (updLage) updLage()' in s)

# ---------- 2) frallor: 350 g vatten + 40 g yoghurt ----------
f = open('recept/brod/snabba-frallor-bakmaskin.html', encoding='utf-8').read()
krav('tabell: vatten 350 g', '<td>💧 Vatten</td><td>350 g</td>' in f)
krav('tabell: yoghurt 40 g', 'yoghurt 10%</td><td>40 g</td>' in f)
krav('JSON-LD: 350 g Vatten + 40 g yoghurt', '"350 g Vatten"' in f and '"40 g Turkisk yoghurt 10%"' in f)
krav('600 g mjöl + kryddor kvar', '<td>Vetemjöl</td><td>600 g</td>' in f and
     '<td>Brödkrydda (valfritt)</td><td>4 g (2 tsk)</td>' in f)

# ---------- 3) sw ----------
sw = open('sw.js', encoding='utf-8').read()
import re
krav('service worker bumpad (>= v301)', bool(re.search(r'maskinkok-v(30[1-9]|[3-9][0-9][0-9])', sw)))

print()
if FEL:
    print('❌ %d fel i test_lankknapp_frallor40_2026-12-23.py' % FEL)
    sys.exit(1)
print('✅ test_lankknapp_frallor40_2026-12-23.py – länkknapp + frallor komplett')
