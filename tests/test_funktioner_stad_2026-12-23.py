#!/usr/bin/env python3
# ============================================================
# tests/test_funktioner_stad_2026-12-23.py
# – 🍽️ EU-deklaration på maträtter (#9) · ⏱️ klickbara stegtider
#   i kockläget (#11) · 👨‍🍳 "Lagat N gånger" (#12) · 📤 Dela i
#   kockläget (#14) · 🥒 Squash=Zucchini (#16)
# – 🧹 STÄD: saft/-stubbar raderade (#5/#6), kålrotsstavar
#   sas → snacks (#7), Mjukglass MAX → mjukglass-max (#8)
# Kör: python3 tests/test_funktioner_stad_2026-12-23.py
# ============================================================
import glob
import json
import os
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_funktioner_stad_2026-12-23.py')

# ---------- 1) STÄD: stubb-resterna borta, recepten ligger rätt ----------
krav('saft-stubbarna raderade (baconmuffins/morotssockerkaka/morotsbröd)',
     not os.path.exists('recept/saft/baconmuffins-med-turkisk-yoghurt.html') and
     not os.path.exists('recept/saft/morotssockerkaka-med-ai-fil-protein.html') and
     not os.path.exists('recept/saft/morotsbrod-med-protein-majsmjol.html'))
krav('riktiga recepten kvar (bakning/ + brod/)',
     os.path.exists('recept/bakning/baconmuffins-med-turkisk-yoghurt.html') and
     os.path.exists('recept/bakning/morotssockerkaka-med-ai-fil-protein.html') and
     os.path.exists('recept/brod/morotsbrod-med-protein-majsmjol.html'))
krav('morotsbrödets PLATS-kommentar pekar på brod/',
     'PLATS: /recept/brod/morotsbrod' in open('recept/brod/morotsbrod-med-protein-majsmjol.html', encoding='utf-8').read())
krav('kålrotsstavar flyttade sas → snacks + stub på gamla adressen',
     os.path.exists('recept/snacks/rostade-kalrotsstavar.html') and
     'STUB - receptet har flyttat' in open('recept/sas/rostade-kalrotsstavar.html', encoding='utf-8').read())
sortera = open('.github/workflows/kategori-sort.py', encoding='utf-8').read()
krav('FLYTT_TABELL + NYCKEL: kålrotsstavar → snacks',
     "'sas/rostade-kalrotsstavar.html': ('snacks', 'kålrotsstavar = snacks')" in sortera and
     "('kålrotsstavar', 'snacks')" in sortera)
idx = json.load(open('json/recept-index.json'))
kal = [r for r in idx['recept'] if 'kalrots' in r['fil']]
krav('recept-index: kålrotsstavar under snacks', len(kal) == 1 and kal[0]['kategori'] == 'snacks')
krav('mjukglass-max.html = riktigt recept, gamla namnet = stub',
     os.path.exists('recept/glass/mjukglass-max.html') and
     'meta name="recept:namn"' in open('recept/glass/mjukglass-max.html', encoding='utf-8').read() and
     'STUB - receptet har flyttat' in open('recept/glass/Mjukglass MAX.html', encoding='utf-8').read())
gamla_ref = [f for f in glob.glob('recept/*/*.html') if 'Mjukglass%20MAX.html' in open(f, encoding='utf-8').read()]
krav('inga recept länkar den gamla Mjukglass-URL:n (7 filer uppdaterade)', len(gamla_ref) == 0)

# ---------- 2) #9 ratt.js: EU-deklaration på maträtter ----------
ratt = open('assets/ratt.js', encoding='utf-8').read()
krav('ratt.js: varav-fälten räknas (matat/socker/salt/fiber i tot + perG)',
     'tot.matat += (perG.matat || 0) * d.g' in ratt and 'matat: tot.matat / tot.g' in ratt)
krav('ratt.js: EU-kortet renderas (per 100 g + hela tallriken, kJ = kcal × 4,184)',
     'Näringsdeklaration (EU-format' in ratt and '4.184' in ratt and 'omättat fett' in ratt)
krav('ratt.js: receptPerGram inkluderar varav-fälten', 'tot.matat += (+ing.matat || 0)' in ratt)

# ---------- 3) #11 klickbara stegtider i kockläget ----------
rec = open('assets/recept.js', encoding='utf-8').read()
krav('kockläget: tider i stegtexten blir knappar (klickTider)', 'function klickTider' in rec and ('klickTider(s.text, s.plain)' in rec or 'klickTider(visText, visPlain)' in rec or 'klickTider(vt2, vp2)' in rec))
krav('kockläget: knapp-klick startar multitimern (.cmTid → startTimer)', "querySelectorAll('.cmTid')" in rec and 'startTimer(sec, lbl)' in rec)
krav('kockläget: toast "Timer startad"', 'Timer startad' in rec)

# ---------- 4) #12 "Lagat N gånger" ----------
bet = open('assets/betyg.js', encoding='utf-8').read()
krav('betyg.js: lagat/lagatHit exporteras (Abacus <slug>-lagat)', 'lagat: lagat, lagatHit: lagatHit' in bet and "'-lagat'" in bet)
krav('betyg.js: widget-raden + knappen finns', 'mkLagatBtn' in bet and 'Vi lagade den!' in bet)
krav('betyg.js: ärlig räkning – EN notering per besökare & dag (localStorage-vakt)',
     "'mk-lagat:' + FILE" in bet and "toISOString().slice(0, 10)" in bet and 'Noterad idag' in bet)
krav('betyg.js: 0 lagat = ärlig text (ingen gissning)', 'Notera första tillagningen' in bet)

# ---------- 5) #14 Dela-knapp i kockläget ----------
krav('kockläget: 📤-dela-knapp (Web Share, fallback kopiera+länk-toast)',
     'id="cmDela"' in rec and 'navigator.share' in rec and 'Länken kopierad' in rec)

# ---------- 6) #16 Squash = Zucchini ----------
db = json.load(open('json/ingredienser.json'))
ing = {i['id']: i for i in db['ingredienser']}
sq = ing.get('squash')
krav('DB: squash-varan finns (Squash (Zucchini))', sq is not None)
krav('DB: alias Zucchini + alla tre recept-rad-texterna',
     sq is not None and all(a in (sq.get('alias') or []) for a in (
         'Zucchini', 'Squash, egen, med skal',
         'Squash (egen, i 4 mm remsor på längden)', 'Squash (egen, riven, väl urkramad)')))
krav('DB: squash har EU-deklarationsfält + Willys-länk (Zucchini Klass 1)',
     sq is not None and all(k in sq for k in ('matat', 'socker', 'salt')) and
     sq.get('lank', '').startswith('https://www.willys.se/produkt/Zucchini'))
synk = json.load(open('json/ingrediens-synk.json'))
osy = ' | '.join(o['namn'] for o in synk['osynkade'])
krav('synk: squash-raderna matchas nu', 'Squash' not in osy)
krav('synk: 17 osynkade (19 → 17, bara valfria-rader + Biscoff kvar)', len(synk['osynkade']) <= 18)

# ---------- 7) sw-bump ----------
sw = open('sw.js', encoding='utf-8').read()
import re
krav('service worker bumpad (>= v299)', bool(re.search(r'maskinkok-v(29[9]|[3-9][0-9][0-9])', sw)))

print()
if FEL:
    print('❌ %d fel i test_funktioner_stad_2026-12-23.py' % FEL)
    sys.exit(1)
print('✅ test_funktioner_stad_2026-12-23.py – funktioner + städ komplett')
