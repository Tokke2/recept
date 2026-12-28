#!/usr/bin/env python3
# ============================================================
# tests/test_kock_tid_per_maskin_2026-12-26.py
# – ÄGARENS ORDER 2026-12-26: "Kunna ange tid per maskin"
#   (svaret på frågan: "När man bakar/lagat" → i KOCKLÄGET).
# · ⏱️ inmatningsrader "Din tid per maskin" i 🔧 STEG 1-blocket
#   (båda grenarna: med och utan alternativmaskiner)
# · sparas per recept + maskin (mk-kocktid:<fil>:<maskin> i localStorage)
# · maskinstegen får grön "⏱️ Din tid: X min"-rad med ▶ Starta-timer
#   (cmTid data-sec = X*60) när egen tid är sparad
# · onchange → spara/toast/omrendering; tomt fält = programmets tid
# · sw → v311
# Kör: python3 tests/test_kock_tid_per_maskin_2026-12-26.py
# ============================================================
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_kock_tid_per_maskin_2026-12-26.py')
rj = open('assets/recept.js', encoding='utf-8').read()

# hjälparfunktioner
krav('kockTidNyckel: localStorage per recept + maskin (mk-kocktid:<fil>:<maskin>)',
     'function kockTidNyckel' in rj and "'mk-kocktid:' + fil + ':'" in rj)
krav('hamtaKockTid: sanerad (1–1440 min) + adminpanelens DB vinner (KOCKTIDER först)',
     'function hamtaKockTid' in rj and 'v > 0 && v <= 1440' in rj and 'KOCKTIDER[k] > 0 && KOCKTIDER[k] <= 1440' in rj)
krav('2026-12-27: sparaKockTid BORTTAGEN ur kockläget (tiden sätts endast i adminpanelen)',
     'function sparaKockTid' not in rj)
krav('receptMaskiner: ur ⚙️-rubrikerna + meta-maskinerna',
     'function receptMaskiner' in rj and 'steps.forEach' in rj and 'MK_META.prim.concat(MK_META.alt)' in rj)
krav('kockTidForSteg: matchar stegmaskinen (maskinNyckel mot STÄDD rubrik) mot sparad tid',
     'function kockTidForSteg' in rj and 'maskinNyckel(stegRubrikMaskin(maskinStr))' in rj
     and 'function stegRubrikMaskin' in rj)

# inmatningsraderna i STEG 1
# 🔄 2026-12-27 (ägarorder: "Ej kunna ange tid på steg 1, endast admin ska
#    kunna göra det, ska endast visas om det finns – annars stå att det ej
#    är testat än"): INGET fält i kockläget längre; tiden läses ur
#    adminpanelens json/kocktider.json (⏱️-fliken) + read-only statusrad
#    "⏱️ Testad tid: X min" eller "🧪 Ej testad än"
krav('2026-12-27: INGEN tidinmatning i kockläget (.cmKockTid borta)',
     'class="cmKockTid"' not in rj and 'sparaKockTid' not in rj)
krav('2026-12-27: adminpanelens DB läses (json/kocktider.json → KOCKTIDER)',
     'json/kocktider.json' in rj and 'var KOCKTIDER = {}' in rj)
krav('2026-12-27: STEG 1 read-only status (kockTidStatusRad, utan input)',
     'function kockTidStatusRad' in rj and '⏱️ Testad tid för <b>' in rj and '🧪 Ej testad än' in rj
     and 'kockTidValdRad' not in rj and 'kockTidRader' not in rj)
krav('2026-12-27: maskinsteg visar "🧪 Ej testad än" utan testad tid (cmEjTestad)',
     'class="cmEjTestad"' in rj and '🧪 Ej testad än (programmets tid kan behöva justeras)' in rj)

# chipet i maskinstegen
krav('maskinsteg: grön "Testad tid"-rad (cmEgenTid) med maskinens namn',
     'class="cmEgenTid"' in rj and "⏱️ <b>Testad tid: ' + egen2 + ' min</b>" in rj)
krav('▶ Starta-timer: cmTid med data-sec = min * 60',
     "data-sec=\"' + (egen2 * 60)" in rj and 'class="cmTid"' in rj)
krav('chipet bara när egen tid är sparad (kockTidForSteg(st2.maskin))',
     'var egen2 = kockTidForSteg(st2.maskin);' in rj and 'if (egen2) {' in rj)
krav('chipet före stegtexten i kortet', 'tidChip2 +\n' in rj)

# händelsehantering
# 🔄 2026-12-27: ingen onchange-längre – tiderna kan ENDAST ändras i adminpanelen
krav('2026-12-27: ingen tidinmatnings-händelse kvar i kockläget (cmKockTid-onchange borta)',
     "querySelectorAll('.cmKockTid')" not in rj)

# sw
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v311)', bool(re.search(r'maskinkok-v(311|31[2-9]|3[2-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_kock_tid_per_maskin_2026-12-26.py' % FEL)
    sys.exit(1)
print('✅ test_kock_tid_per_maskin_2026-12-26.py – egen tid per maskin i kockläget komplett')
