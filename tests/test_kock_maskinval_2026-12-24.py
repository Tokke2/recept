#!/usr/bin/env python3
# ============================================================
# tests/test_kock_maskinval_2026-12-24.py
# – 🔧 MASKINVAL I KOCKLÄGET (ägarens order 2026-12-24: kockläget
#   ska anpassas efter vilken maskin man använder – bakmaskinerna
#   har olika program och tider, tex jam på Clatronic, porridge på
#   Tefal som har olika tider – man ska välja vilken maskin)
# · recept.js: MK_META-parser (primär + "Alternativ:" ur recept:maskiner)
#   · väljarrad "🔧 Vilken maskin använder du?" (.cmMsk-knappar,
#     val sparat i mk-maskin-valj, toast-bekräftelse)
#   · anpassningskort i maskinstegen ("⚙️ Du använder TEFAL: … i stället
#     för CLATRONIC …") + kortets tid blir klickbar timer (findTimes(visPlain))
#   · stegens .maskin = närmast föregående machine-step-rubrik
# · sw → v308
# Kör: python3 tests/test_kock_maskinval_2026-12-24.py
# ============================================================
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_kock_maskinval_2026-12-24.py')

rj = open('assets/recept.js', encoding='utf-8').read()

# ---------- parsern ----------
krav('MK_META-parser: läser recept:maskiner + primär/alt',
     "meta[name=\"recept:maskiner\"]" in rj and "/^Alternativ:" in rj)
krav('primärnamn: "Steg N:"/rubrik-prefix strippas', "/^(?:Steg \\d+|[^·:]+):\\s*/" in rj)
krav('maskinNyckel (Clatronic BBA 3774 → clatronic)', 'function maskinNyckel' in rj)

# ---------- steg ↔ maskin ----------
krav('stegen får .maskin = närmast föregående machine-step-rubrik',
     "querySelectorAll('.machine-step, .card ol li, .machine-step ol li')" in rj and 'steps[i].maskin = senaste' in rj)

# ---------- flerval och explicita stegkopplingar ----------
krav('väljarraden stöder flera maskiner', 'Vilken maskin eller vilka maskiner använder du?' in rj and 'var valdaMaskiner = [];' in rj)
krav('knappar .cmMsk för primär + alternativ', 'class="cmMsk"' in rj and "' ✓'" in rj)
krav('äldre recept utan metadata får manuellt maskinval', 'function reservMaskiner()' in rj)
krav('val och stegkopplingar återställs vid nytt pass', 'valdaMaskiner = [];' in rj and 'delete st.maskinKoppling' in rj)
krav('maskiner kopplas oberoende per steg', 'class="cmStegMaskin"' in rj and 'koppladeMaskiner(st)' in rj)
krav('automatiska förslag kräver entydiga stegnummer', 'allaPrimNumrerade' in rj and 'kopplingar = []' in rj)
krav('programbyte visas bara i kockläget och osäkra uppgifter varnas', 'function stegVisning(st)' in rj and 'Originalstegets program eller tider är inte säkert anpassade' in rj)
krav('testad tid hämtas för exakt kopplad maskin', 'hamtaKockTid(namn)' in rj)
krav('MK_META returnerar kopplingar', 'return { prim: prim, alt: alt, kopplingar: kopplingar };' in rj)

# 🔄 2026-12-27 (ägarorder "Kockläget ska ha steg: Välj maskin - ingredienser
#    med kryssfunktion -"): väljarraden är nu STEG 1 I LISTAN (isMaskinval),
#    inte panelen ovanför listan
krav('2026-12-27: maskinvalet = riktigt steg i listan (isMaskinval + uppdateraMaskinValSteg)',
     'isMaskinval' in rj and 'function uppdateraMaskinValSteg' in rj and 'maskinValHtml' in rj)
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v308)', bool(re.search(r'maskinkok-v(30[8-9]|3[1-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_kock_maskinval_2026-12-24.py' % FEL)
    sys.exit(1)
print('✅ test_kock_maskinval_2026-12-24.py – maskinval i kockläget komplett')
