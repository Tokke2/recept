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
krav('hamtaKockTid: sanerad (1–1440 min)', 'function hamtaKockTid' in rj and 'v > 0 && v <= 1440' in rj)
krav('sparaKockTid: 0/min = borttagen (programmets tid gäller)',
     'function sparaKockTid' in rj and 'localStorage.removeItem(kockTidNyckel(mnamn))' in rj)
krav('receptMaskiner: ur ⚙️-rubrikerna + meta-maskinerna',
     'function receptMaskiner' in rj and 'steps.forEach' in rj and 'MK_META.prim.concat(MK_META.alt)' in rj)
krav('kockTidForSteg: matchar stegmaskinen (maskinNyckel) mot sparad tid',
     'function kockTidForSteg' in rj and 'maskinNyckel(mn) === nk' in rj)

# inmatningsraderna i STEG 1 (båda grenarna)
krav('inmatningsrad: cmKockTid input med data-m, min/max, numeriskt tangentbord',
     'class="cmKockTid" data-m=' in rj and 'inputmode="numeric"' in rj and 'max="1440"' in rj)
krav('placeholder "standard" när ingen egen tid sparad', 'placeholder="standard"' in rj)
# 🔄 2026-12-27 (ägarorder "Kockläget ska ha steg: Välj maskin - ingredienser
#    med kryssfunktion -"): EN tid-rad för DEN VALDA maskinen i steg-1-kortet
#    (förr: en hel vägg av fält per maskin i panelen – borta)
krav('EN tid-rad för vald maskin (kockTidValdRad) – väggen av fält borta',
     'function kockTidValdRad' in rj and 'kockTidRader' not in rj and 'Din tid för <b>' in rj)
krav('tid-raden följer valet (valdAlt → alt-namnet, annars prim, annars stegmaskin)',
     "var m = (valdAlt ? valdAlt.namn : (MK_META.prim[0] ? MK_META.prim[0].namn : (receptMaskiner()[0] || '')));" in rj)
krav('raderna förifyllda med sparad tid', 'var gt = hamtaKockTid(m);' in rj and "(gt ? ' value=\"' + gt + '\"' : '')" in rj)

# chipet i maskinstegen
krav('maskinsteg: grön "Din tid"-rad (cmEgenTid) med maskinens namn',
     'class="cmEgenTid"' in rj and "⏱️ <b>Din tid: ' + egen2 + ' min</b>" in rj)
krav('▶ Starta-timer: cmTid med data-sec = min * 60',
     "data-sec=\"' + (egen2 * 60)" in rj and 'class="cmTid"' in rj)
krav('chipet bara när egen tid är sparad (kockTidForSteg(st2.maskin))',
     'var egen2 = kockTidForSteg(st2.maskin);' in rj and 'if (egen2) {' in rj)
krav('chipet före stegtexten i kortet', 'tidChip2 +\n' in rj)

# händelsehantering
krav('onchange: spara + toast + omrendering',
     "querySelectorAll('.cmKockTid').forEach" in rj and 'sparaKockTid(m, v)' in rj and '__MK_TOAST' in rj and 'render();' in rj)
krav('tomt/ogiltigt fält → borttagning + "programmets tid gäller"',
     "sparaKockTid(m, 0)" in rj and 'programmets tid gäller' in rj)

# sw
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v311)', bool(re.search(r'maskinkok-v(311|31[2-9]|3[2-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_kock_tid_per_maskin_2026-12-26.py' % FEL)
    sys.exit(1)
print('✅ test_kock_tid_per_maskin_2026-12-26.py – egen tid per maskin i kockläget komplett')
