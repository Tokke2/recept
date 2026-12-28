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

# ---------- väljarraden ----------
krav('väljarrad: "🔧 STEG 1: Vilken maskin använder du?"', '<b>🔧 STEG 1:</b> Vilken maskin använder du?' in rj)
krav('knappar .cmMsk för primär + alternativ, ✓ på valt', "class=\"cmMsk\"" in rj and "' ✓'" in rj)
krav('utan alternativ: passiv "🔧 Maskin: …"-etikett', '🔧 Maskin: <b>' in rj)
krav('valet sparas (mk-maskin-valj) + förväljs vid nästa öppning',
     "VALJ_LS = 'mk-maskin-valj'" in rj and 'sparaMaskinValj' in rj and
     'MK_META.alt.find(function (a) { return a.namn === lasMaskinValj(); })' in rj)
krav('klick → anpassar omgående + toast "Kockläget anpassat till …"',
     "querySelectorAll('.cmMsk').forEach" in rj and 'Kockläget anpassat till' in rj)
krav('tillbaka till receptets maskin (data-m="") + toast', 'Receptets maskin (som filen är skriven)' in rj)

# ---------- anpassningskortet ----------
krav('kort: "⚙️ Du använder …" i stället för receptets maskin',
     '<b>⚙️ Du använder ' in rj and '(i stället för ' in rj)
krav('kortet matchar steg via s.maskin ELLER stegtext', "String(s.maskin || '').toLowerCase().indexOf(mkNyckel)" in rj)
krav('kortets tid blir klickbar timer: findTimes(visPlain)', 'times = findTimes(visPlain)' in rj)
krav('TTS läser anpassningen: visPlain = "Du använder …"', "visPlain = 'Du använder ' + valdAlt.namn" in rj)
krav('anpassningen gäller korten i scroll-listan (vt2/vp2 + STEG 1-maskinval)',
     'klickTider(vt2, vp2)' in rj and "vs2 = '⚙️ ' + valdAlt.namn" in rj)
krav('blå anpassningskort-stil (#2980b9)', '#2980b9' in rj)

# ---------- js-syntax + sw ----------
krav('recept.js: MK_META-blocket avslutas korrekt', 'return { prim: prim, alt: alt };' in rj)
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
