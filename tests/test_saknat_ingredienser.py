#!/usr/bin/env python3
# ============================================================
# tests/test_saknat_ingredienser.py – 🛒 SAKNADE INGREDIENSER +
# 👁️ LÄNK-FÖRHANDSVISNING + ⚠️ SAKNAR-SORTERING + 🛠️ RECEPT-BYTE
# (ägarens order 2026-12-22: willys-sök på saknade ingredienser,
# A-fil/Philadelphia/rågmjöl/sötmandel-länkar, Vassle XL-näring,
# förhandsvisning vid ingrediens från länk, sortera på recept
# som saknar kopplade ingredienser, citronsyra i sylten,
# Fun Light i proteinshaken, janssons = varmrätt "bröd?")
# Kör: python3 tests/test_saknat_ingredienser.py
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


print('test_saknat_ingredienser.py')

# ---------- 1) Nya varor med kompletta EU-deklarationsfält ----------
db = json.load(open('json/ingredienser.json'))
ing = {i['id']: i for i in db['ingredienser']}
NYA_WILLYS = ['matyoghurt-10%', 'a-fil', 'philadelphia', 'ragmjol', 'bakpulver',
              'bacon-tarnat', 'fun-light-svartvinbar', 'strobrod', 'vaniljsocker']
krav('%d Willys-varor tillagda (A-fil, Philadelphia, rågmjöl, bakpulver, bacon …)' % len(NYA_WILLYS),
     all(x in ing for x in NYA_WILLYS))
NYA_OVRIGA = ['citronsyra', 'svartvinbar', 'apelsin', 'kanel', 'mjolk-1-5', 'svartpeppar',
              'paprikapulver', 'vitvinsvinager', 'palsternacka', 'vitloksklyftor',
              'makaroner-torra', 'kardemumma', 'senap', 'majonnas', 'tomatketchup',
              'inlagd-gurka', 'mild-yoghurt-3']
krav('%d övriga varor tillagda (citronsyra, svartvinbär, senap, majonnäs …)' % len(NYA_OVRIGA),
     all(x in ing for x in NYA_OVRIGA))
alla_nya = NYA_WILLYS + NYA_OVRIGA
krav('ALLA nya varor har matat/socker/salt (EU-deklaration)',
     all(all(k in ing[x] for k in ('matat', 'socker', 'salt', 'kcal', 'protein', 'kolhydrat', 'fett')) for x in alla_nya))
krav('Willys-varorna har riktiga butikslänkar',
     all(ing[x].get('lank', '').startswith('https://www.willys.se/produkt/') for x in NYA_WILLYS))
krav('Willys-varorna har jämförpris', all(ing[x].get('pris_kr_per_kg') for x in NYA_WILLYS))
krav('A-filen = etiketten (3 % fett, mättat 1,9, salt 0,09)',
     ing['a-fil']['fett'] == 3 and ing['a-fil']['matat'] == 1.9 and ing['a-fil']['salt'] == 0.09)
krav('Philadelphia = etiketten (226 kcal, mättat 14, salt 0,75)',
     ing['philadelphia']['kcal'] == 226 and ing['philadelphia']['matat'] == 14)
krav('Rågmjöl = etiketten (322 kcal, fiber 16, salt 0)',
     ing['ragmjol']['kcal'] == 322 and ing['ragmjol']['fiber'] == 16 and ing['ragmjol']['salt'] == 0)
krav('svartvinbär = LMV post 586 (68 kcal, fiber 5,8, socker 8,5) + egenodlad (inget pris)',
     ing['svartvinbar']['kcal'] == 68 and ing['svartvinbar']['fiber'] == 5.8 and 'pris_kr_per_kg' not in ing['svartvinbar'])
krav('citronsyra + vitvinsvinäger: energi ur syran → syra=True-flagga',
     ing['citronsyra'].get('syra') is True and ing['vitvinsvinager'].get('syra') is True)
krav('citronsyra har ägarens ÖoB-länk + Kryddhuset-pris (63,25 kr/kg)',
     'ob-eka.se' in ing['citronsyra'].get('lank', '') and ing['citronsyra']['pris_kr_per_kg'] == 63.25)
krav('sotmandel = mandel (alias "Mandel (hackad eller flagad)")',
     'Mandel (hackad eller flagad)' in (ing['sotmandel-hel'].get('alias') or []))
krav('kycklingfilé: receptets rad ("Kycklingfilé (hela filéer)") matchar via alias',
     'Kycklingfilé (hela filéer)' in (ing['kycklingfile'].get('alias') or []))

# ---------- 2) Vassle Mix&Match XL = riktiga etikettvärden ----------
vas = ing['vassle-mix-match-xl']
krav('Vassle XL: etikettnäring (386 kcal, protein 71,7 – INTE whey-80:s 410/77)',
     vas['kcal'] == 386 and vas['protein'] == 71.7 and vas['kolhydrat'] == 8.1 and vas['fett'] == 6.9)
krav('Vassle XL: källa = tyngre.se XL-etiketter (medel av 9 smaker)',
     'tyngre.se' in vas.get('kalla', '') and 'medel' in vas.get('kalla', ''))
krav('Vassle XL: skräp-varianter ("%RI"-rader) bortstädade', 'varianter' not in vas)
krav('Vassle XL: pris kvar 1999 kr/4,5 kg', vas.get('pris_kr_per_kg') == 444.22)

# ---------- 3) Recept-bytena ----------
sylt = open('recept/sylt/svartvinbarssylt-klassiskt-recept.html', encoding='utf-8').read()
krav('sylten: citronsaft → citronsyra (½ tsk) i rad, JSON-LD & steg',
     'citronsyra – valfritt' in sylt and '½ tsk citronsyra' in sylt and 'citronsaft' not in sylt.replace('citronsaftens', ''))
shake = open('recept/saft/recept_proteinshake_saft.html', encoding='utf-8').read()
krav('proteinshaken: saft → Fun Light svartvinbär sockerfri (namn, rader, steg, JSON-LD)',
     'Fun Light svartvinbär sockerfri' in shake and 'Saft / koncentrat' not in shake
     and 'Proteinshake med Fun Light' in shake)

# ---------- 4) Janssons = varmrätt (ägaren: "bröd?") ----------
krav('janssons ligger i varmratt/ med recept:namn',
     os.path.exists('recept/varmratt/janssons-frestelse-med-bacon-palsternacka.html') and
     'meta name="recept:namn"' in open('recept/varmratt/janssons-frestelse-med-bacon-palsternacka.html', encoding='utf-8').read())
stub = 'recept/brod/janssons-frestelse-med-bacon-palsternacka.html'
krav('stub på gamla bröd-adressen (noindex + canonical)',
     os.path.exists(stub) and 'noindex' in open(stub, encoding='utf-8').read())
sortera = open('.github/workflows/kategori-sort.py', encoding='utf-8').read()
krav('FLYTT_TABELL + NYCKEL: janssons → varmratt',
     "'brod/janssons-frestelse-med-bacon-palsternacka.html': ('varmratt', 'janssons frestelse = varmrätt')" in sortera and "('janssons', 'varmratt')" in sortera)
idx = json.load(open('json/recept-index.json'))
jr = [p for p in idx['recept'] if 'janssons' in p['fil']]
krav('recept-index.json: janssons under varmratt', len(jr) == 1 and jr[0]['kategori'] == 'varmratt')

# ---------- 5) synk: de nya varorna matchar receptraderna ----------
synk = json.load(open('json/ingrediens-synk.json'))
osy = ' | '.join(o['namn'] for o in synk['osynkade'])
for rad in ('Matyoghurt 10%', 'AI-fil naturell', 'Philadelphia naturell (färskost)',
            'Rågmjöl (fint eller grovt)', 'Bakpulver', 'svarta vinbär, rensade',
            'Mandel (hackad eller flagad)', 'Kanelstång (valfritt)', 'Saft / koncentrat',
            'Svartpeppar (mald)', 'Mjölk 1,5%', '🧈 Ströbröd', 'Bacon (skuren i strimlor)'):
    krav('osynkade saknar "%s" (matchar nu)' % rad, rad not in osy)
krav('osynkade listan krympte (55 → %d, kvar = valfria/egna-rader + Biscoff)' % len(synk['osynkade']),
     len(synk['osynkade']) <= 25)

# ---------- 6) recept.html: saknar-sortering + räkning + badge ----------
rec = open('recept.html', encoding='utf-8').read()
krav('sort-val "⚠️ Saknar ingredienser" finns', 'value="saknar"' in rec)
krav('beraknaMakron räknar osynkade rader (r.saknar)', 'r.saknar = saknar' in rec and "sort === 'saknar'" in rec)
krav('FRIA-rader (valfria/egna/dekoration) räknas inte som saknade', 'const FRIA = /valfri' in rec)
krav('kortet visar ⚠️-badge "saknas i databasen"', 'saknas i databasen' in rec)

# ---------- 7) ingredienser.html: förhandsvisning vid länk ----------
inh = open('ingredienser.html', encoding='utf-8').read()
krav('förhandsvisningsbox (#lankPreview) finns under länkfältet', 'id="lankPreview"' in inh)
krav('preview-funktion (butik + slugnamn + OFF-match)', 'function lankPreview' in inh and 'lankNamn' in inh and 'lankButik' in inh)
krav('preview: Open Food Facts-match (som i receptflödet)', 'search.openfoodfacts.org/search' in inh)
krav('preview triggas vid inklistring (input-debounce)', "addEventListener('input'" in inh)

print()
if FEL:
    print('❌ %d fel i test_saknat_ingredienser.py' % FEL)
    sys.exit(1)
print('✅ test_saknat_ingredienser.py – saknade ingredienser + förhandsvisning + saknar-sortering komplett')
