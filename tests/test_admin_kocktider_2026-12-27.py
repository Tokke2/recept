#!/usr/bin/env python3
# ============================================================
# tests/test_admin_kocktider_2026-12-27.py
# ÄGARENS ORDER 2026-12-27:
#   "Ej kunna ange tid på steg 1, endast admin ska kunna göra
#    det, ska endast visas om det finns"
#   "Annars stå att det ej är testat än"
# · kockläget: INGEN tidinmatning (cmKockTid borta) – STEG 1 visar
#   read-only "⏱️ Testad tid: X min" eller "🧪 Ej testad än"
# · maskinstegen: grön "⏱️ Testad tid: X min ▶"-chip NÄR tiden
#   finns i adminpanelens json/kocktider.json, annars "🧪 Ej testad än"
# · adminpanelen (bw-admin): NY ⏱️-flik – recept väljs ur indexet,
#   maskinerna läses ur recept:maskiner/maskinalt, minuter sparas
#   via S.save → json/kocktider.json (enda sättet att sätta tid)
# · recept.js läser kocktider.json (window.__MK_ROT-säker väg);
#   gamla localStorage-tider läses endast som reserv, skrivs ALDRIG
# · jsdom-beteende: mockad kocktider-DB → "Testad tid: 3 min" i
#   KLAIF-steget + ▶ data-sec=180; annars "Ej testad än"
# Kör: python3 tests/test_admin_kocktider_2026-12-27.py
# ============================================================
import json
import re
import subprocess
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_admin_kocktider_2026-12-27.py')

rj = open('assets/recept.js', encoding='utf-8').read()

# ---------- kockläget: ingen inmatning, read-only status ----------
krav('kockläget: INGET tidfält (.cmKockTid borta helt)',
     'cmKockTid' not in rj and 'sparaKockTid' not in rj)
krav('kockläget: "⏱️ Testad tid för <maskin>: X min" (read-only) när tiden finns',
     '⏱️ Testad tid för <b>' in rj)
krav('kockläget: "🧪 Ej testad än – tiden sätts i adminpanelen" annars (STEG 1)',
     '🧪 Ej testad än – tiden sätts i adminpanelen när du provlagat receptet' in rj)
krav('maskinsteg: "🧪 Ej testad än (programmets tid kan behöva justeras)" utan tid',
     'class="cmEjTestad"' in rj and 'Ej testad än (programmets tid kan behöva justeras)' in rj)
krav('maskinsteg: grön "⏱️ Testad tid: X min ▶"-chip NÄR tiden finns (cmEgenTid + cmTid)',
     "⏱️ <b>Testad tid: ' + egen2 + ' min</b>" in rj and "data-sec=\"' + (egen2 * 60)" in rj)

# ---------- adminpanelens ⏱️-flik ----------
adm = open('bw-admin/index.html', encoding='utf-8').read()
krav('adminpanelen: ⏱️-flik finns (data-flik="tider" + panel-tider)',
     'data-flik="tider"' in adm and 'id="panel-tider"' in adm)
krav('adminpanelen: recept väljs ur json/recept-index.json',
     'json/recept-index.json' in adm)
krav('adminpanelen: maskinerna läses ur recept:maskiner + recept:maskinalt',
     "'recept:maskiner', 'recept:maskinalt'" in adm)
krav('adminpanelen: sparning via S.save → json/kocktider.json (enda vägen in)',
     "S.save(KT_FIL" in adm and "'json/kocktider.json'" in adm)
krav('adminpanelen: tomt/0 = ej testad (raden tas bort ur DB)',
     'else delete egna[k];' in adm)
krav('adminpanelen: lista + ta bort hela receptets tider (data-tidbort)',
     'ktVisaLista' in adm and 'data-tidbort' in adm)

# ---------- json/kocktider.json (robotägd/ägarägd struktur) ----------
try:
    d = json.load(open('json/kocktider.json', encoding='utf-8'))
    krav('json/kocktider.json: giltig med _plats + tider', '_plats' in d and 'tider' in d)
except Exception as e:
    krav('json/kocktider.json: giltig med _plats + tider', False, str(e))
krav('recept.js: läser json/kocktider.json med __MK_ROT-säker väg',
     "(window.__MK_ROT || '../') + 'json/kocktider.json" in rj)
krav('recept.js: admin-DB vinner över gamla localStorage-tider (läses endast som reserv)',
     'KOCKTIDER[k] > 0 && KOCKTIDER[k] <= 1440' in rj
     and rj.index('KOCKTIDER[k] > 0') < rj.index("localStorage.getItem(kockTidNyckel(mnamn))"))

# ---------- matchning: städd rubrik (⚙️ KLAIF = KLAIF) ----------
krav('kockTidForSteg städar rubriken först (stegRubrikMaskin → maskinNyckel)',
     'maskinNyckel(stegRubrikMaskin(maskinStr))' in rj
     and ".replace(/\\s*·[\\s\\S]*$/, '').replace(/^[^:]+:\\s*/, '')" in rj)

# ---------- jsdom-beteende ----------
rn = subprocess.run(['node', '.jsdomtest/test_kock_beteende.js'],
                    capture_output=True, text=True, timeout=180)
print(rn.stdout.strip())
krav('jsdom: ingen inmatning + admin-tid + "Ej testad än" gröna', rn.returncode == 0,
     (rn.stderr or rn.stdout)[-300:])

# ---------- sw ----------
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v318)', bool(re.search(r'maskinkok-v(318|31[9]|3[2-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_admin_kocktider_2026-12-27.py' % FEL)
    sys.exit(1)
print('✅ testade tider: ENDAST adminpanelen sätter dem – kockläget visar bara "Testad tid" eller "Ej testad än"')
