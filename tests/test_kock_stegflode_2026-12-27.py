#!/usr/bin/env python3
# ============================================================
# tests/test_kock_stegflode_2026-12-27.py
# ÄGARENS ORDER 2026-12-27 (skärmdump IMG_1097):
#   "Kockläget ska ha steg: Välj maskin - ingredienser med
#    kryssfunktion -"
# · STEG 1 = Välj maskin (.cmMsk-knappar) som RIKTIGT steg i listan
# · STEG 2 = Ingredienser med kryssfunktion (.cmMatt-rutorna)
# · STEG 3+ = receptets steg
# · EN tid-rad för den valda maskinen (förr: en vägg av fält per
#   maskin som pressade stegen ur sikte)
# · 🐛 FIX "🔧 30 h" + KLAIF-dublett i skärmdumpen: receptMaskiner()
#   strippar ·-svansen FÖRE kolon-prefixet ("1:30 h" klyvs inte
#   längre), inledande ⚙️ strippas, dubletter per maskinNyckel,
#   meta-namnen först
# · jsdom-beteendetest: STEG 1/2-korten + ENDAST EN .cmKockTid
# Kör: python3 tests/test_kock_stegflode_2026-12-27.py
# ============================================================
import re
import subprocess
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_kock_stegflode_2026-12-27.py')

rj = open('assets/recept.js', encoding='utf-8').read()

# ---------- receptMaskiner: 30 h-buggen + dubbletten ----------
# 🔄 2026-12-27 (kväll): städningen bor nu i stegRubrikMaskin (delad med kockTidForSteg)
krav('receptMaskiner: ·-svansen strippas FÖRE kolon-prefixet (stegRubrikMaskin: "1:30 h" klyvs aldrig)',
     'function stegRubrikMaskin' in rj
     and ".replace(/\\s*·[\\s\\S]*$/, '').replace(/^[^:]+:\\s*/, '')" in rj
     and 'var m = stegRubrikMaskin(st.maskin);' in rj)
krav('receptMaskiner: inledande emoji (⚙️) strippas',
     "replace(/^[^a-zA-ZåäöÅÄÖ0-9]+/, '')" in rj)
krav('receptMaskiner: dubletter per maskinNyckel (⚙️ KLAIF = KLAIF)',
     'var ut = [], nycklar = {};' in rj and 'var k = maskinNyckel(namn);' in rj and 'if (!namn || !k || nycklar[k]) return;' in rj)
krav('receptMaskiner: meta-namnen först (de renaste vinner)',
     "MK_META.prim.concat(MK_META.alt).forEach(function (p) {" in rj
     and rj.index("MK_META.prim.concat(MK_META.alt).forEach") < rj.index("steps.forEach(function (st) {\n      var m = stegRubrikMaskin(st.maskin);"))

# ---------- stegflödet ----------
krav('STEG 1 = Välj maskin: isMaskinval-steget läggs först (uppdateraMaskinValSteg)',
     'function uppdateraMaskinValSteg' in rj and 'isMaskinval: true' in rj
     and 'uppdateraMaskinValSteg();' in rj)
krav('ordningen i open(): ingredienser FÖRE maskinsteget (unshift-ordning = [maskin, ing, …])',
     rj.index('uppdateraIngSteg();') < rj.index('uppdateraMaskinValSteg();') < rj.index('steps = steps.filter'))
krav('maskinsteget byggs färskt i render() (markering + tid-rad följer valet)',
     'if (steps[0] && steps[0].isMaskinval) steps[0].text = maskinValHtml();' in rj)
krav('panelen är städad: ingen väljarrad/tidfältswäll kvar ovanför listan',
     'kockTidRader' not in rj and 'Din tid per maskin' not in rj)
krav('maskinsteg utan maskiner hoppas över (recept helt utan maskiner)',
     "if (!receptMaskiner().length) return;" in rj)
krav('variant-steget landar EFTER maskin + ingredienser',
     'var pos = (steps[0] && steps[0].isMaskinval) ? 1 : 0;' in rj
     and 'if (steps[pos] && steps[pos].isIngredients) pos++;' in rj)
krav('väljarraden sitter kvar: "🔧 STEG 1: Vilken maskin använder du?" + .cmMsk-knappar',
     '<b>🔧 STEG 1:</b> Vilken maskin eller vilka maskiner använder du?' in rj and 'class="cmMsk"' in rj)

# ---------- jsdom-beteende ----------
rn = subprocess.run(['node', '.jsdomtest/test_kock_beteende.js'],
                    capture_output=True, text=True, timeout=180)
print(rn.stdout.strip())
krav('jsdom: stegflödet + pizzadeg-fixarna gröna', rn.returncode == 0,
     (rn.stderr or rn.stdout)[-300:])

# ---------- sw ----------
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v317)', bool(re.search(r'maskinkok-v(31[7-9]|3[2-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_kock_stegflode_2026-12-27.py' % FEL)
    sys.exit(1)
print('✅ kocklägets stegflöde: [1] Välj maskin → [2] Ingredienser (kryss) → [3+] steg')
