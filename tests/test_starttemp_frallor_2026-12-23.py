#!/usr/bin/env python3
# ============================================================
# tests/test_starttemp_frallor_2026-12-23.py
# – 🌡️ Verifieringsdialogen: STARTGRADER + gradsänkning efter
#   X min (ägarens fråga "kunna ange startgrader, och om man
#   sänker grader efter x antal min och vilken grad") i
#   assets/maskinmatch.js (fält + diktering + spara-komposition)
# – 🥯 Snabba frallor: 600 g mjöl, vatten/yoghurt m.m. följer
#   med ×1,2, valfria rader Brödkrydda/Mald stjärnanis,
#   10 frallor à ca 105 g
# – 🌿 DB: brodkrydda + stjarnanis (Willys 2026-12-23 + LMV)
# Kör: python3 tests/test_starttemp_frallor_2026-12-23.py
# ============================================================
import json
import os
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


def norm(s):
    return (str(s).lower()
            .replace('(', ' ').replace(')', ' ')
            .replace('å', 'a').replace('ä', 'a').replace('ö', 'o')
            .strip())


print('test_starttemp_frallor_2026-12-23.py')

# ---------- 1) maskinmatch.js: startgrader + gradsänkning ----------
mm = open('assets/maskinmatch.js', encoding='utf-8').read()
krav('dialogen har Startgrader-fält (mt-starttemp)', 'mt-starttemp' in mm and 'Startgrader' in mm)
krav('dialogen har sänkningsfält (mt-sank-temp + mt-sank-min)', 'mt-sank-temp' in mm and 'mt-sank-min' in mm)
krav('spara: startgrader bakas in ("· 🌡️ start X°C")', "prog += ' · 🌡️ start '" in mm)
krav('spara: sänkning bakas in ("· ⬇️ Y°C efter Z min")', "' · ⬇️ '" in mm and "' efter '" in mm)
krav('diktering: "200 grader" → startgrader-fältet (>110°)', "lagt.push('🌡️ start '" in mm)
krav('diktering: "sänk till 180 efter 10 minuter" tolkas (två ordföljder)',
     'sänk|sank|ned|ner' in mm and 'efter\\s+(\\d+)\\s*(?:minuter|minut|min)' in mm)
krav('sänkning parsas FÖRE totaltiden (annars äts "10 minuter")',
     mm.index('mSank') < mm.index('var mM = kvar.match'))
krav('dikterings-hint nämner gradsänkning', 'sänk till 180 efter 10 minuter' in mm)
krav('innertemp (≤110°) fortfarande eget fält', "bg.querySelector('#mt-temp').value = String(gr)" in mm)

# ---------- 2) frallor: 600 g mjöl + följande + kryddor ----------
f = open('recept/brod/snabba-frallor-bakmaskin.html', encoding='utf-8').read()
krav('tabell: 600 g Vetemjöl', '<td>Vetemjöl</td><td>600 g</td>' in f)
krav('tabell: vatten 350 g + yoghurt 40 g (ägarens siffror 2026-12-23)',
     '<td>350 g</td>' in f and 'yoghurt 10%</td><td>40 g' in f)
krav('tabell: jäst/socker/olja följer med (24/12/12 g)',
     '<td>Rapsolja</td><td>24 g</td>' in f and '<td>Strösocker</td><td>12 g</td>' in f and
     '<td>Färsk jäst</td><td>12 g</td>' in f)
krav('valfria rader: Brödkrydda (4 g/2 tsk) + Mald stjärnanis (1 g/½ tsk)',
     '<td>Brödkrydda (valfritt)</td><td>4 g (2 tsk)</td>' in f and
     '<td>Mald stjärnanis (valfritt)</td><td>1 g (½ tsk)</td>' in f)
krav('steg 1: kryddorna nämns (eller-val)', 'brödkrydda <b>eller</b> mald stjärnanis' in f)
krav('10 frallor à ca 105 g (satsen 20 % större)', 'Dela i 10 bitar (ca 105 g styck' in f)
krav('krydd-tips (börja i det lilla, ej i vätskan)', 'Kryddor (valfritt)' in f and 'inte i vätskan' in f)
krav('meta: verifierad Tefal först och Clatronic som alternativ',
     'Steg 2: Tefal Pain &amp; Delices PF240E · 11. Jästa degar 1:09 h' in f and
     'Alternativ: Clatronic BBA 3774 · 8. Dough' in f)
krav('JSON-LD: recipeIngredient uppdaterad (600 g + kryddor)',
     '"600 g Vetemjöl"' in f and '"4 g (2 tsk) Brödkrydda (valfritt)"' in f and
     '"350 g Vatten"' in f)

# ---------- 3) DB: kryddposterna + alias-matchning ----------
db = json.load(open('json/ingredienser.json', encoding='utf-8'))
ing = {i['id']: i for i in db['ingredienser']}
bk, sa = ing.get('brodkrydda'), ing.get('stjarnanis')
krav('DB: brodkrydda + stjarnanis finns (89 varor)', bk is not None and sa is not None)
krav('DB: Willys-länkar (2026-12-23)',
     bk.get('lank', '').endswith('Brodkryddor-Malda-Pase-100695589_ST') and
     sa.get('lank', '').endswith('Stjarnanis-Pase-100297563_ST'))
krav('DB: EU-fält + pris (550/745 kr/kg)', bk.get('pris_kr_per_kg') == 550.0 and
     sa.get('pris_kr_per_kg') == 745.0 and all(k in bk for k in ('matat', 'socker', 'salt')))
krav('matchning: receptens radtexter träffar DB-posterna',
     norm('Brödkrydda (valfritt)') in [norm(x) for x in [bk['namn']] + bk.get('alias', [])] and
     norm('Mald stjärnanis (valfritt)') in [norm(x) for x in [sa['namn']] + sa.get('alias', [])])

# ---------- 4) sw-bump ----------
sw = open('sw.js', encoding='utf-8').read()
import re
krav('service worker bumpad (>= v300)', bool(re.search(r'maskinkok-v(300|[3-9][0-9][0-9])', sw)))

print()
if FEL:
    print('❌ %d fel i test_starttemp_frallor_2026-12-23.py' % FEL)
    sys.exit(1)
print('✅ test_starttemp_frallor_2026-12-23.py – startgrader + frallor komplett')
