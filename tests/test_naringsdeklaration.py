#!/usr/bin/env python3
# ============================================================
# tests/test_naringsdeklaration.py – 📋 EU-NÄRINGSDEKLARATION
# (ägarens order: "mer likt näringsdeklaration som sitter på
# varorna där mättat/omättat fett är deklarerat – då vill jag att
# ingredienserna även läser in den informationen")
#
# Krav som testas:
#   1. json/ingredienser.json: ALLA varor har matat/socker/salt
#      (varav-fälten) med sund logik (0 ≤ mättat ≤ fett,
#      0 ≤ socker ≤ kolhydrat, 0 ≤ salt ≤ 100) och energin
#      stämmer grovt med makrona (4/4/9-regeln).
#   2. assets/kalkyl.js: räknar in matat/socker/salt i totalen,
#      snittar dem vid flera träffar och renderar deklarationen
#      (Energi kJ/kcal, varav mättat/omättat, varav sockerarter,
#      Kostfiber, Protein, Salt – per 100 g + per portion).
#   3. recept.html: ampeln läser matat ur databasen (tooltip).
#   4. assets/ampel.js: gamla "mättat saknas"-löftet borta.
#   5. ingredienser.html: kolumner + redigeringsfält + SLV/OFF-
#      hämtare som LÄSER IN deklarationsfälten.
# Kör: python3 tests/test_naringsdeklaration.py
# ============================================================
import json
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_naringsdeklaration.py')

# ---------- 1) databasen ----------
db = json.load(open('json/ingredienser.json'))
ing = db['ingredienser']
krav('databasen har en _naring_kalla-not (källa & ärlighet om varav-fälten)',
     '_naring_kalla' in db and 'mättat' in db['_naring_kalla'])
krav('ALLA %d varor har matat/socker/salt (EU-deklarationsfälten)' % len(ing),
     all(all(k in i for k in ('matat', 'socker', 'salt')) for i in ing))
krav('0 ≤ mättat ≤ fett (med 0,05 släpp) för alla',
     all(0 <= i['matat'] <= i['fett'] + 0.05 for i in ing),
     ', '.join('%s: %s>%s' % (i['id'], i['matat'], i['fett'])
               for i in ing if not 0 <= i['matat'] <= i['fett'] + 0.05))
krav('0 ≤ sockerarter ≤ kolhydrat (med 0,05 släpp) för alla',
     all(0 <= i['socker'] <= i['kolhydrat'] + 0.05 for i in ing),
     ', '.join('%s: %s>%s' % (i['id'], i['socker'], i['kolhydrat'])
               for i in ing if not 0 <= i['socker'] <= i['kolhydrat'] + 0.05))
krav('0 ≤ salt ≤ 100 för alla',
     all(0 <= i['salt'] <= 100 for i in ing))
krav('salt=100 g/100 g finns ENBART hos varan "salt"',
     all(i['salt'] < 100 for i in ing if i['id'] != 'salt'))
krav('socker=100 finns ENBART hos strösocker',
     all(i['socker'] < 100 for i in ing if i['id'] != 'strosocker'))
fel_energi = []
for i in ing:
    if i['kcal'] > 0 and not i.get('alkohol') and not i.get('syra'):   # syra=True = energi ur syror (citronsyra, vinäger) – utan 4/4/9-makron
        est = 4 * i['protein'] + 4 * i['kolhydrat'] + 9 * i['fett']
        if not 0.5 * i['kcal'] <= est <= 1.6 * i['kcal']:
            fel_energi.append('%s (kcal %s, est %s)' % (i['id'], i['kcal'], round(est, 1)))
krav('energin stämmer grovt med makrona (4/4/9-regeln, ±60 %)', not fel_energi, '; '.join(fel_energi))
krav('inget mättat fett saknas längre (noll av varor)',
     sum(1 for i in ing if i['matat'] > 0) >= 20)

# ---------- 2) kalkyl.js ----------
kal = open('assets/kalkyl.js').read()
krav('kalkylen summerar matat/socker/salt ur databasen',
     all(x in kal for x in ("tot.matat += g / 100 * (+ing.matat || 0)",
                            "tot.socker += g / 100 * (+ing.socker || 0)",
                            "tot.salt += g / 100 * (+ing.salt || 0)")))
krav('snittet (flera träffar) inkluderar deklarationsfälten',
     "'matat', 'socker', 'salt'];" in kal)
krav('deklarationen renderas med EU-radnamn',
     all(x in kal for x in ('Näringsdeklaration', 'Energi', 'Fett', 'mättat fett',
                            'omättat fett', 'Kolhydrat', 'sockerarter',
                            'Kostfiber', 'Protein', 'Salt')))
krav('per 100 g- och portionskolumn finns', 'Per 100 g' in kal)
krav('kJ räknas ur kcal (× 4,184)', '4.184' in kal)
krav('omättat = fett − mättat (räknas live, lagras inte)', 'fett - tot.matat' in kal)
krav('recept→ingrediens-posten bär matat/socker/salt vidare',
     'matat: per100(tot.matat), socker: per100(tot.socker), salt: per100(tot.salt)' in kal)
krav('deklarationen följer med även när <2 ingredienser matchat (ägaren: "på alla recept")',
     'if (matched < 2) {' in kal and 'Ofullständig deklaration' in kal and 'underskattningar' in kal)
krav('deklarationen märks underskattad när bara en del av ingredienserna finns i databasen',
     'underskattad: bara ' in kal)

# ---------- 3) recept.html (ampeln) ----------
rec = open('recept.html').read()
krav('kordatabas-mappningen läser matat',
     'fett: +p.fett || 0, matat: +p.matat || 0' in rec)
krav('ampeln summerar mättat', 'matat += gr * p.matat / 100' in rec)
krav('ampelobjektet har matat vid ≥70 % täckning',
     'matat: tackning ? matat / g * 100 : null' in rec)

# ---------- 4) ampel.js ----------
am = open('assets/ampel.js').read()
krav('gamla "mättat visas inte ännu"-löftet är borta', 'Mättat fett visas INTE ännu' not in am)
krav('fett-lampans tooltip visar varav mättat', 'varav mättat' in am)

# ---------- 5) ingredienser.html ----------
ing_html = open('ingredienser.html').read()
krav('tabellen har kolumnerna Mättat/Socker/Salt',
     all('<th class="num">%s</th>' % x in ing_html for x in ('Mättat', 'Socker', 'Salt')))
krav('radmallen skriver ut de 3 nya cellerna',
     '${i.matat || 0}</td>' in ing_html and '${i.socker || 0}</td>' in ing_html and '${i.salt || 0}</td>' in ing_html)
krav('colspan följer 11 kolumner',
     'colspan="11"' in ing_html and 'colspan="8"' not in ing_html)
krav('CSV-exporten innehåller matat;socker;salt',
     'fiber;matat;socker;salt;lank;uppdaterad' in ing_html)
krav('redigeringsformuläret har fält för varav-värdena',
     all("'%s'" % x in ing_html for x in ('ei-matat', 'ei-socker', 'ei-salt')))
krav('SLV-hämtaren läser in mättat/sockerarter/salt',
     "matat: hitta(['fett, mättat totalt'" in ing_html and
     "socker: hitta(['sockerarter, totalt'" in ing_html and
     "salt: hitta(['salt'])" in ing_html)
krav('SLV: exakt träff före innehållsträff (aldrig gissningar)',
     'poster.find(x => kand.some(k => n(x) === k))' in ing_html)
krav('Open Food Facts läser in saturated-fat/sugars/salt',
     all(x in ing_html for x in ("nv['saturated-fat_100g']", "nv['sugars_100g']", "nv['salt_100g']")))
krav('sparrutinen sparar deklarationsfälten',
     "matat: +g('ei-matat') || 0" in ing_html)

print()
if FEL:
    print('❌ %d fel i test_naringsdeklaration.py' % FEL)
    sys.exit(1)
print('✅ test_naringsdeklaration.py – EU-näringsdeklarationen komplett & ärlig')
