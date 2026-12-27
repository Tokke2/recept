#!/usr/bin/env python3
# ============================================================
# tests/test_forslag_runda_2026-12-26.py
# – ÄGARENS SVAR PÅ FÖRSLAGEN (2026-12-26): "1,2,3,6 utbytbar
#   mot bikarbonat jämför"
# 1. FAQ-siffrorna synkas automatiskt: seo-robot.py skriver alltid
#    rätt "N maskiner"/"N recept" i index.html (42 recept · 18 maskiner)
# 2. canonical på alla recept: seo-robot.py injicerar
#    <link rel="canonical"> i sitt robotägta block
# 3. maskinmatch: "protein"-typ av näringsord räknar ALDRIG som
#    programtips + glass-/drink-maskiner (GreenPan Frost) föreslås
#    bara till glass/efterrätt/saft/ovrigt-kategorier
# 6. sockerkakan: ensamma steget "5 g bakpulver" borta; bakpulver är
#    UTBYTBAR mot bikarbonat med jämförelse (5 g ≈ 4 g, syran
#    inbyggd resp. ur yoghurt+citron) + "(eller 5 g bakpulver)" i
#    båda bikarbonatstegen
# Kör: python3 tests/test_forslag_runda_2026-12-26.py
# ============================================================
import os
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_forslag_runda_2026-12-26.py')

seo = open('.github/workflows/seo-robot.py', encoding='utf-8').read()
idx = open('index.html', encoding='utf-8').read()

# ---------- 1) FAQ-siffrorna synkas ----------
krav('seo-robot: synka_index_raknare finns och körs i kör()', 'def synka_index_raknare' in seo and 'raknare = synka_index_raknare(n_rec, n_mask)' in seo)
krav('seo-robot: regex mot "N maskiner" och "N recept"',
     "r'\\d+( maskiner\\b)'" in seo and "r'\\d+( recept\\b)'" in seo)
krav('index.html: "42 recept" – inga gamla "44 recept" kvar',
     '44 recept' not in idx and '42 recept' in idx)
krav('index.html: "18 maskiner" kvar (rätt antal)', '18 maskiner' in idx)

# ---------- 2) canonical ----------
krav('seo-robot: injecera_schema sätter canonical i robotägta blocket',
     "'rel=\"canonical\"' not in s" in seo.replace("'", '"') or "not in s" in seo and 'rel="canonical"' in seo)
kak = open('recept/bakning/proteinsockerkaka.html', encoding='utf-8').read()
krav('proteinsockerkaka: canonical finns', 'rel="canonical"' in kak and 'bakning/proteinsockerkaka.html' in kak)
kanon_ok = saknar = 0
for rot_d, _, filer in os.walk('recept'):
    for f in filer:
        if f.endswith('.html'):
            inneh = open(os.path.join(rot_d, f), encoding='utf-8').read()
            if 'STUB - receptet har flyttat' in inneh[:400]:
                continue   # stub-sidor (vidarebefordran) räknas inte som recept
            if 'rel="canonical"' in inneh:
                kanon_ok += 1
            else:
                saknar += 1
krav('canonical på samtliga aktiva recept (noll saknar, minst 42 st)',
     saknar == 0 and kanon_ok >= 42, '%d ok, %d saknar' % (kanon_ok, saknar))

# ---------- 3) maskinmatch: näringsord + glassguard ----------
mm = open('assets/maskinmatch.js', encoding='utf-8').read()
krav('maskinmatch: EJ_PROG_ORD (protein räknar aldrig som programtips)',
     'var EJ_PROG_ORD' in mm and "'protein'" in mm and 'EJ_PROG_ORD.indexOf(k) !== -1) return;' in mm)
krav('maskinmatch: glass-/drink-guard mot recept:kategori',
     'var GLASS_TYPER' in mm and 'var GLASS_KAT' in mm and "meta('kategori')" in mm and
     'GLASS_KAT.indexOf(glaskat) === -1) return;' in mm)
krav('guard: kategorimetan saknas = ingen gissning (guard gäller ej)',
     "&& glaskat &&" in mm)

# ---------- 6) sockerkakan: utbytbar mot bikarbonat + jämför ----------
krav('ensama steget "5 g bakpulver" borta (HTML + JSON-LD)',
     '<li>5 g bakpulver</li>' not in kak and '"text": "5 g bakpulver"' not in kak)
krav('utbytbar-notering: 5 g bakpulver ≈ 4 g bikarbonat (jämför)',
     'mk-varaalt' in kak and '5 g bakpulver ≈ 4 g bikarbonat' in kak)
krav('noteringen är no-print + städas ur kockläget (UI_SKRAP tar .no-print)',
     'mk-varaalt no-print' in kak)
krav('båda bikarbonatstegen: "(eller 5 g bakpulver)"',
     'jämnt över hela ytan (eller 5 g bakpulver)' in kak and
     'med en slickepott (eller 5 g bakpulver)' in kak)
krav('JSON-LD stegtexter följt med (robotens dynamiska schema)',
     '(eller 5 g bakpulver)' in kak.split('"@context"')[1] if '"@context"' in kak else False)

# ---------- 8) sw ----------
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v312)', bool(re.search(r'maskinkok-v(312|31[3-9]|3[2-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_forslag_runda_2026-12-26.py' % FEL)
    sys.exit(1)
print('✅ test_forslag_runda_2026-12-26.py – FAQ-siffror, canonical, glassguard + utbytbar bikarbonat komplett')
